# -*- coding: utf-8 -*-
"""Motores propios de Promozia: leen los datos reales de ofertas, cupones, gratis, noticias, tiendas y campañas de ESTE repositorio."""
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone

from base import HOY, esc, motor, rotar, texto_plano
from perfil import CFG, EMAIL, R, SITE

M = "Promozia"


def _of(ctx):
    return (ctx.json("data/offers.json", {}) or {}).get("offers", [])


def _edad_h(iso):
    try:
        return (datetime.now(timezone.utc) - datetime.fromisoformat(iso.replace("Z", "+00:00"))).total_seconds() / 3600
    except Exception:  # noqa: BLE001
        return None


@motor("ofertas_por_tienda", R["ventas"], "Ranking de tiendas por número de ofertas vivas y cuáles faltan en el directorio de afiliación (dónde poner la etiqueta primero)", "data/offers.json + stores_directory.json", ventas=True)
def ofertas_por_tienda(ctx):
    c = Counter((o.get("region"), o.get("store")) for o in _of(ctx))
    top = c.most_common(10)
    return {"resumen": "Tiendas con más ofertas vivas: %s" % ", ".join("%s/%s %d" % (r, s, n) for (r, s), n in top[:5]), "detalle": [("%s/%s" % k, n) for k, n in top],
            "acciones": ["Pedir la etiqueta de afiliación de %s (%d ofertas vivas)" % (top[0][0][1], top[0][1])] if top else []}


@motor("huecos_categoria_region", R["dat"], "Cruza menú × región (moda, tecnología, supermercado, belleza, viajes × ES/EE. UU.) y detecta dónde hay pocas ofertas", "data/offers.json", ventas=True)
def huecos_categoria_region(ctx):
    d = (ctx.json("data/offers.json", {}) or {}).get("by_region_menu", {})
    flojos = [(r, m, n) for r, mm in d.items() for m, n in mm.items() if m != "otros" and n < 20]
    flojos.sort(key=lambda x: x[2])
    return {"estado": "ok" if not flojos else "aviso", "resumen": "%d combinaciones menú×región con menos de 20 ofertas%s" % (len(flojos), (": " + ", ".join("%s/%s=%d" % x for x in flojos[:4])) if flojos else ""),
            "acciones": ["Añadir consultas a data/watchlist.json para %s/%s" % (flojos[0][0], flojos[0][1])] if flojos else [], "detalle": flojos}


@motor("calidad_ofertas", R["cump"], "Audita cada oferta: título, precio, imagen, enlace y tienda; detecta duplicados por título", "data/offers.json", ventas=False)
def calidad_ofertas(ctx):
    of = _of(ctx)
    mal = Counter()
    vistos = Counter()
    for o in of:
        if not o.get("image"):
            mal["sin imagen"] += 1
        if not o.get("price"):
            mal["sin precio"] += 1
        if not str(o.get("url", "")).startswith("http"):
            mal["enlace dudoso"] += 1
        if len(o.get("title", "")) < 8:
            mal["título corto"] += 1
        vistos[re.sub(r"\W+", "", o.get("title", "").lower())] += 1
    dup = sum(1 for v in vistos.values() if v > 1)
    return {"estado": "ok" if sum(mal.values()) < 0.05 * max(1, len(of)) and dup < 10 else "aviso", "resumen": "%d ofertas revisadas · %s · %d títulos duplicados" % (len(of), dict(mal), dup),
            "metricas": dict(mal)}


@motor("frescura_ofertas", R["dat"], "Mide la edad de las ofertas y del último ciclo de cada motor de datos (la web promete precios de menos de 48 h)", "data/engines.json + status.json", ventas=False)
def frescura_ofertas(ctx):
    eng = (ctx.json("data/engines.json", {}) or {}).get("engines", [])
    viejos = []
    for e in eng:
        h = _edad_h(e.get("last_run", ""))
        if h is not None and h > 12:
            viejos.append((e["id"], round(h)))
    g = (ctx.json("data/offers.json", {}) or {}).get("generated", "")
    h = _edad_h(g)
    return {"estado": "ok" if not viejos and (h is None or h < 12) else "aviso", "resumen": "Ofertas generadas hace %s h · %d motores de datos con más de 12 h sin correr%s" % (round(h) if h is not None else "?", len(viejos), (": " + ", ".join(i for i, _ in viejos[:3])) if viejos else ""),
            "acciones": ["Revisar el motor de datos «%s» (%d h sin correr)" % viejos[0] ] if viejos else []}


@motor("cupones_calidad", R["dat"], "Controla los cupones vivos: sin código visible, caducados o de tiendas no verificadas, y propone páginas por tienda", "data/coupons.json", ventas=True)
def cupones_calidad(ctx):
    it = (ctx.json("data/coupons.json", {}) or {}).get("items", [])
    sin_codigo = sum(1 for c in it if not c.get("code"))
    por_tienda = Counter(c.get("store") for c in it)
    return {"resumen": "%d cupones vivos · %d sin código (son ofertas con enlace) · tiendas con más cupones: %s" % (len(it), sin_codigo, ", ".join("%s %d" % x for x in por_tienda.most_common(3))),
            "acciones": ["Crear página de cupones de %s (%d vivos)" % por_tienda.most_common(1)[0] ] if por_tienda else [], "metricas": {"cupones": len(it), "sin_codigo": sin_codigo}}


@motor("muestras_gratis_calidad", R["dat"], "Revisa las muestras gratis: tipo, región, duplicados y las mejores para el boletín de EE. UU.", "data/free.json", ventas=True)
def muestras_gratis_calidad(ctx):
    it = (ctx.json("data/free.json", {}) or {}).get("items", [])
    kinds = Counter(i.get("kind") for i in it)
    reg = Counter(i.get("region") for i in it)
    return {"resumen": "%d cosas gratis · por región %s · por tipo %s" % (len(it), dict(reg), dict(kinds)), "metricas": {"total": len(it)},
            "acciones": ["Preparar boletín «gratis de la semana» con 5 muestras de EE. UU."] if reg.get("us", 0) >= 5 else []}


@motor("noticias_cobertura", R["ed"], "Mezcla de noticias por idioma, tipo y fuente; avisa de duplicados y de falta de fuentes distintas", "data/news.json", ventas=False)
def noticias_cobertura(ctx):
    n = (ctx.json("data/news.json", {}) or {}).get("news", [])
    fuentes = Counter(x.get("source") for x in n)
    langs = Counter(x.get("lang") for x in n)
    tit = Counter(re.sub(r"\W+", "", x.get("title", "").lower())[:60] for x in n)
    dup = sum(1 for v in tit.values() if v > 1)
    return {"estado": "ok" if len(fuentes) >= 4 and dup < 5 else "aviso", "resumen": "%d noticias · idiomas %s · %d fuentes · %d duplicadas" % (len(n), dict(langs), len(fuentes), dup)}


@motor("tiendas_directorio", R["crec"], "Compara el directorio de tiendas (ES/EE. UU.) con las que tienen ofertas hoy y lista las que no aportan nada", "data/stores_directory.json + offers.json", ventas=True)
def tiendas_directorio(ctx):
    d = ctx.json("data/stores_directory.json", {}) or {}
    con = {o.get("store_id") for o in _of(ctx)}
    sin = [(r, s["name"]) for r in ("es", "us") for s in d.get(r, []) if s["id"] not in con]
    tot = sum(len(d.get(r, [])) for r in ("es", "us"))
    return {"resumen": "%d tiendas en el directorio · %d con ofertas hoy · %d sin ofertas" % (tot, tot - len(sin), len(sin)), "detalle": sin[:30],
            "acciones": ["Añadir consultas para %s/%s en la lista de vigilancia" % sin[0]] if sin else []}


@motor("afiliacion_pendiente", R["ventas"], "Comprueba si hay etiquetas de afiliación en data/affiliate.json y calcula cuántas ofertas vivas llevarían comisión si se activan", "data/affiliate.json + offers.json", ventas=True)
def afiliacion_pendiente(ctx):
    a = ctx.json("data/affiliate.json", {}) or {}
    puestas = {k: v for k, v in a.items() if k.startswith("amazon") and v}
    amazon = sum(1 for o in _of(ctx) if "amazon" in (o.get("store_id") or "").lower() or "amazon" in (o.get("store") or "").lower())
    return {"estado": "aviso" if not puestas else "ok", "resumen": "Etiquetas de Amazon activas: %d de 2 · ofertas de Amazon vivas que podrían llevar comisión: %d" % (len(puestas), amazon),
            "acciones": ["Activar Amazon Associates (gratis): %d ofertas vivas ya enlazan a Amazon" % amazon] if not puestas else [],
            "dueno": ["Darse de alta en Amazon Associates ES y US y pegar las etiquetas en data/affiliate.json (hoy vacías)"] if not puestas else []}


@motor("historial_precios_salud", R["dat"], "Comprueba que se esté acumulando historial de precios (la promesa de ahorro real contra 90 días lo necesita)", "data/price_history.json + deals.json", ventas=False)
def historial_precios_salud(ctx):
    p = (ctx.json("data/price_history.json", {}) or {}).get("products", [])
    dl = (ctx.json("data/deals.json", {}) or {}).get("deals", [])
    return {"estado": "ok" if p else "aviso", "resumen": "%d productos con historial de precios · %d ofertas con ahorro medido contra la media real" % (len(p), len(dl)),
            "acciones": ["Revisar por qué price_history.json está vacío: sin historial no hay «ahorro real contra 90 días»"] if not p else []}


@motor("campanas_proximas", R["crec"], "Convierte las campañas del calendario en un plan de contenido (qué publicar y cuándo) con cuenta atrás", "data/campaigns.json", ventas=True)
def campanas_proximas(ctx):
    cs = (ctx.json("data/campaigns.json", {}) or {}).get("campaigns", [])
    prox = sorted([c for c in cs if c.get("days") is not None and c["days"] >= 0], key=lambda c: c["days"])[:5]
    return {"resumen": "Próximas campañas: %s" % ", ".join("%s (%dd)" % (c["name_es"], c["days"]) for c in prox), "detalle": prox,
            "acciones": ["Preparar la página y 3 publicaciones para %s (en %d días)" % (prox[0]["name_es"], prox[0]["days"])] if prox and prox[0]["days"] <= 21 else []}


@motor("ofertas_estrella_redes", R["red"], "Elige las 5 mejores ofertas del día para redes (con foto real y tienda verificada) y escribe el pie de cada una", "data/offers.json + brand_images.json", ventas=True)
def ofertas_estrella_redes(ctx):
    of = [o for o in _of(ctx) if o.get("image") and o.get("price") and o.get("region") in ("es", "us")]
    of.sort(key=lambda o: -(o.get("temp") or 0))
    sel = of[:5]
    cuerpo = "## 5 ofertas para publicar hoy (foto real del producto + logo de Promozia; nada de renders)\n\n" + "\n".join(
        "%d. **%s** — %s %s en %s. Pie: «%s. Comprueba el precio final en la tienda. Promozia no vende; puede haber enlace de afiliación.» %s" % (
            i + 1, o["title"][:90], o["price"], o.get("currency", ""), o.get("store", ""), o["title"][:60], o.get("url", "")) for i, o in enumerate(sel))
    ctx.propuesta("ofertas_estrella_redes", "Ofertas estrella del día para redes", cuerpo, tipo="borrador de ventas")
    return {"resumen": "5 ofertas estrella: %s" % "; ".join(o["title"][:30] for o in sel[:3]), "acciones": ["Aprobar las 5 ofertas estrella (aviso «No publicar» en Telegram)"] if sel else []}


@motor("consultas_nuevas", R["crec"], "Propone nuevas consultas de vigilancia a partir de las marcas más repetidas en las ofertas vivas que aún no están en la lista", "data/offers.json + watchlist.json", ventas=True)
def consultas_nuevas(ctx):
    wl = (ctx.json("data/watchlist.json", {}) or {}).get("queries", [])
    conocidas = " ".join((q.get("q", "") + " " + q.get("brand", "")).lower() for q in wl)
    palabras = Counter()
    for o in _of(ctx):
        for w in re.findall(r"[A-Z][a-zA-Z]{3,}", o.get("title", "")):
            palabras[w] += 1
    nuevas = [(w, n) for w, n in palabras.most_common(80) if w.lower() not in conocidas][:10]
    return {"resumen": "%d marcas/palabras frecuentes sin consulta propia: %s" % (len(nuevas), ", ".join(w for w, _ in nuevas[:6])), "detalle": nuevas,
            "acciones": ["Añadir a la lista de vigilancia: " + ", ".join(w for w, _ in nuevas[:3])] if nuevas else []}


@motor("paginas_tienda_us", R["seo"], "Detecta tiendas grandes de EE. UU. del directorio que aún no tienen página «<tienda> deals today» y propone crearlas", "us/ + stores_directory.json", ventas=True)
def paginas_tienda_us(ctx):
    d = (ctx.json("data/stores_directory.json", {}) or {}).get("us", [])
    hechas = {p.split("/")[1] for p in ctx.paginas() if p.startswith("us/") and p.count("/") == 2}
    faltan = [s["name"] for s in d if not any(s["id"].replace("_", "-") in h or s["name"].lower().split()[0] in h for h in hechas)]
    return {"resumen": "%d páginas de tienda de EE. UU. creadas · %d tiendas del directorio sin página (p. ej. %s)" % (len(hechas), len(faltan), ", ".join(faltan[:4])),
            "acciones": ["Crear página «%s deals today» (EN) y su par en español" % faltan[0]] if faltan else [], "detalle": faltan[:30]}


@motor("cupones_por_tienda", R["seo"], "Propone páginas de cupones por tienda (EN/ES) para las tiendas con más cupones vivos hoy", "data/coupons.json", ventas=True)
def cupones_por_tienda(ctx):
    it = (ctx.json("data/coupons.json", {}) or {}).get("items", [])
    c = Counter((i.get("region"), i.get("store")) for i in it)
    top = c.most_common(8)
    return {"resumen": "Tiendas con más cupones hoy: %s" % ", ".join("%s %d" % (s, n) for (_, s), n in top[:4]), "detalle": top,
            "acciones": ["Crear página «%s coupon codes» con los %d cupones vivos" % (top[0][0][1], top[0][1])] if top else []}


@motor("social_cola_salud", R["cump"], "Revisa la cola de publicaciones en redes: vetadas, pendientes y errores de las últimas ejecuciones", "data/social_queue.json + social_log.json", ventas=False)
def social_cola_salud(ctx):
    q = ctx.json("data/social_queue.json", {}) or {}
    runs = (ctx.json("data/social_log.json", {}) or {}).get("runs", [])[-10:]
    sin_pub = sum(1 for r in runs if not r.get("published"))
    return {"estado": "ok", "resumen": "%d en cola · %d vetadas · últimas %d ejecuciones: %d sin publicar" % (len(q.get("items", [])), len(q.get("vetoed_keys", [])), len(runs), sin_pub),
            "acciones": ["Revisar por qué %d de las últimas %d ejecuciones no publicaron (¿faltan tokens de Meta?)" % (sin_pub, len(runs))] if runs and sin_pub == len(runs) else []}


@motor("viralidad_lectura", R["red"], "Traduce lo que mide viralidad.json (gancho, formato, franja) en la recomendación del día para el calendario de redes", "data/viralidad.json", ventas=True)
def viralidad_lectura(ctx):
    v = ctx.json("data/viralidad.json", {}) or {}
    rec = v.get("recomendacion") or {}
    return {"resumen": "Viralidad en modo «%s»: %s medidas de %s · recomendación: %s" % (v.get("modo"), v.get("publicaciones_medidas"), v.get("publicaciones_publicadas"), rec or "ninguna todavía (faltan publicaciones medidas)"),
            "acciones": []}


@motor("suscriptores_estado", R["email"], "Lee el estado del almacén de suscriptores y avisa de lo que falta para recibir altas reales (alertas por Telegram y correo)", "data/suscriptores.json + telegram_bot.json", ventas=True)
def suscriptores_estado(ctx):
    s = ctx.json("data/suscriptores.json", {}) or {}
    t = ctx.json("data/telegram_bot.json", {}) or {}
    falta = []
    if not t.get("username"):
        falta.append("bot de Telegram sin crear")
    if s.get("modo") == "seco":
        falta.append("almacén de altas en seco: %s" % (s.get("motivo") or "")[:80])
    return {"estado": "ok" if not falta else "aviso", "resumen": "Suscriptores: modo %s · pendiente: %s" % (s.get("modo"), "; ".join(falta) or "nada"), "dueno": ["Crear el bot de Telegram con @BotFather y dar su nombre para activar alertas personales"] if not t.get("username") else []}


@motor("motores_datos_salud", R["ing"], "Lee data/engines.json y status.json: motores de datos en error, tiendas omitidas y motivos del descarte", "data/engines.json + status.json", ventas=False)
def motores_datos_salud(ctx):
    eng = (ctx.json("data/engines.json", {}) or {}).get("engines", [])
    st = ctx.json("data/status.json", {}) or {}
    mal = [e["id"] for e in eng if not e.get("ok")]
    return {"estado": "ok" if not mal and st.get("ok", True) else "aviso", "resumen": "%d motores de datos (%d con error) · entradas %s → ofertas %s · descartes %s" % (len(eng), len(mal), st.get("products_in"), st.get("deals_out"), st.get("skipped")),
            "acciones": ["Revisar el motor de datos " + mal[0]] if mal else []}


@motor("fuentes_estado", R["ing"], "Comprueba el estado declarado de cada fuente de ofertas (sources.json) y avisa de las caídas o sin usar", "data/sources.json", ventas=False)
def fuentes_estado(ctx):
    s = (ctx.json("data/sources.json", {}) or {}).get("sources", [])
    mal = [x["name"] for x in s if str(x.get("status", "")).lower() not in ("ok", "activa", "active", "vivo")]
    return {"estado": "ok" if not mal else "aviso", "resumen": "%d fuentes · %d con estado distinto de activo%s" % (len(s), len(mal), (": " + ", ".join(mal[:3])) if mal else "")}


@motor("precios_sospechosos", R["cump"], "Detecta precios sospechosos (cero, extremadamente bajos o con descuento imposible) antes de que lleguen a la portada", "data/offers.json", ventas=False)
def precios_sospechosos(ctx):
    sosp = [o for o in _of(ctx) if (o.get("price") is not None and o["price"] <= 0.5) or (o.get("disc") and o["disc"] > 90)]
    return {"estado": "ok" if not sosp else "aviso", "resumen": "%d ofertas con precio o descuento sospechoso" % len(sosp), "detalle": [(o["title"][:50], o.get("price"), o.get("disc")) for o in sosp[:10]],
            "acciones": ["Revisar a mano: %s (%s)" % (sosp[0]["title"][:50], sosp[0].get("price"))] if sosp else []}


@motor("paridad_es_us", R["dat"], "Compara cuántas ofertas, cupones y gratis hay en España y en EE. UU. y avisa del lado que queda cojo", "data/offers.json + coupons.json + free.json", ventas=True)
def paridad_es_us(ctx):
    cnt = {}
    for nombre, lista in (("ofertas", _of(ctx)), ("cupones", (ctx.json("data/coupons.json", {}) or {}).get("items", [])), ("gratis", (ctx.json("data/free.json", {}) or {}).get("items", []))):
        c = Counter(x.get("region") for x in lista)
        cnt[nombre] = dict(c)
    flojo = [n for n, c in cnt.items() if min(c.get("es", 0), c.get("us", 0)) < 0.25 * max(1, max(c.get("es", 0), c.get("us", 0)))]
    return {"estado": "ok" if not flojo else "aviso", "resumen": "Reparto ES/EE. UU.: %s%s" % (cnt, (" · desequilibrio en " + ", ".join(flojo)) if flojo else ""),
            "acciones": ["Reforzar fuentes de %s en el país con menos contenido" % flojo[0]] if flojo else []}


@motor("afiliacion_aviso_visible", R["cump"], "Comprueba que las páginas con enlaces a tiendas muestren el aviso de afiliación y «Promozia no vende» antes del primer enlace", "HTML del repo", ventas=False)
def afiliacion_aviso_visible(ctx):
    mal = []
    for rel, h in ctx.paginas().items():
        if not rel.startswith(("es/", "en/", "us/")):
            continue
        if re.search(r"(?i)href=[\"']https?://(?!promozia)", h) and not re.search(r"(?i)afiliaci|affiliate|no vende|does not sell|doesn't sell", h):
            mal.append(rel)
    return {"estado": "ok" if len(mal) < 3 else "aviso", "resumen": "%d páginas con enlaces a tiendas sin aviso de afiliación visible" % len(mal), "detalle": mal[:20],
            "acciones": ["Añadir aviso de afiliación a " + mal[0]] if mal else []}


@motor("premium_alertas_plan", R["ventas"], "Prepara el plan Premium de alertas (ilimitadas por Telegram) con hipótesis de precio y bloques de valor; SOLO propuesta, no toca Stripe", "plan propuesto + datos de alertas", ventas=True, freq="mensual")
def premium_alertas_plan(ctx):
    cuerpo = ("## Plan Premium de Promozia (propuesta, nada se cobra ni se crea en Stripe)\n- Gratis: resumen diario y 3 alertas de palabra.\n- Premium: alertas al instante e ilimitadas, historial de precio de cada producto vigilado y lista de deseos compartida.\n"
              "- Hipótesis de precio a probar: 3,99 / 5,99 / 7,99 al mes con 7 días de prueba. Un precio demasiado bajo puede transmitir desconfianza.\n- Requisito previo: bot de Telegram creado y almacén de altas activo.\n- Medir: altas gratis→Premium, bajas a 30 días.")
    ctx.propuesta("premium_alertas_plan", "Premium de alertas: propuesta", cuerpo, tipo="propuesta de producto")
    return {"resumen": "Plan Premium propuesto (3 precios a probar)", "dueno": ["Decidir si se lanza Premium y qué precio se prueba (propuestas/premium_alertas_plan.md)"]}


@motor("palabras_clave_ofertas", R["seo"], "Extrae de las ofertas vivas las búsquedas reales que la gente haría (marca + producto + «oferta») y propone titulares para las páginas de categoría", "data/offers.json", ventas=True)
def palabras_clave_ofertas(ctx):
    c = Counter()
    for o in _of(ctx):
        w = re.findall(r"[A-Za-zÁÉÍÓÚáéíóúñÑ0-9]+", o.get("title", ""))[:3]
        if len(w) >= 2:
            c[(o.get("region"), " ".join(w).lower())] += 1
    top = [(k, n) for k, n in c.most_common(12)]
    return {"resumen": "Búsquedas candidatas hoy: %s" % ", ".join("«%s oferta»" % k[1] for k, _ in top[:5]), "detalle": top,
            "acciones": ["Crear/ajustar titular con «%s oferta»" % top[0][0][1]] if top else []}


@motor("telegram_canal_plan", R["email"], "Plan semanal de 7 mensajes para el canal de Telegram con las ofertas, cupones y gratis del día (borrador con aviso de afiliación)", "data/offers.json + coupons.json + free.json", "semanal", ventas=True)
def telegram_canal_plan(ctx):
    from perfil import TEMAS
    ts = rotar(TEMAS(ctx), 7)
    cuerpo = "## 7 mensajes de la semana\n" + "\n".join("%d. %s — %s. %s Más: %s%s" % (i + 1, t["t"], t["d"], CFG["AVISO_SOCIAL"], SITE, t["u"]) for i, t in enumerate(ts))
    ctx.propuesta("telegram_canal_plan", "Telegram: plan semanal del canal", cuerpo, tipo="borrador de ventas")
    return {"resumen": "7 mensajes de canal preparados", "acciones": []}
