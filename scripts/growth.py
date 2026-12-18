#!/usr/bin/env python3
"""
Promozia - MOTOR DE MEJORA DIARIA (aparte del motor de mantenimiento).

El mantenimiento revisa y arregla errores. Este motor hace CRECER la web cada día,
siempre con datos reales (nunca inventa precios ni ofertas):

  1) Más productos: añade cada día nuevas búsquedas reales (España y EE. UU.),
     empezando por las secciones con menos productos. El rastreador trae sus precios.
  2) Limpieza de la lista: quita búsquedas repetidas o mal escritas.
  3) Páginas para Google y Bing: crea y refresca una página propia por menú,
     en español (/es/...) y en inglés (/en/...), con las ofertas reales del día
     o con los productos que se están vigilando.
  4) Mapa de la web (sitemap.xml) con todas las páginas y la fecha de hoy.
  5) Revisión de calidad de la web (textos para Google, imagen para redes, logo...).
  6) Novedades: guarda lo mejorado cada día en data/changelog.json y el informe
     con próximos pasos en data/growth.json (se ve en el Panel del dueño).

Solo librería estándar.
"""

import json
import os
from datetime import datetime, timezone
from html import escape

from seo_pages import aviso_afiliacion  # aviso de afiliación compartido

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
SITE = os.environ.get("SITE_URL", "https://promozia.com/").rstrip("/") + "/"
BRAND = os.environ.get("BRAND_NAME", "Promozia")
NEW_PER_DAY = 3
MAX_DEALS_PER_PAGE = 24
TITLE_MAX = 65  # largo máximo del <title> antes de pasar a la versión corta

MENUS = ["moda", "tecnologia", "supermercado", "belleza", "viajes", "cupones", "gratis"]
SLUG_EN = {"moda": "fashion", "tecnologia": "tech", "supermercado": "grocery",
           "belleza": "beauty", "viajes": "travel", "cupones": "coupons", "gratis": "free"}
TXT = {
    "es": {
        "region": "es", "locale": "es_ES", "home": "Inicio",
        "names": {"moda": "Moda", "tecnologia": "Tecnología", "supermercado": "Supermercado",
                  "belleza": "Belleza", "viajes": "Viajes", "cupones": "Cupones y códigos descuento", "gratis": "Muestras y cosas gratis"},
        "title": "Ofertas reales de {m} en España: mejor precio hoy | {b}",
        "title_short": "{m}: ofertas reales en España | {b}",
        "desc": "Ofertas reales de {m} comparadas con la media de los últimos 90 días. "
                "Solo tiendas fiables con envío verificado. Actualizado cada día.",
        "h1": "Ofertas reales de {m}",
        "lead": "Comparamos el precio de hoy con la media real de los últimos 90 días. "
                "Si una rebaja es falsa, no sale aquí.",
        "deals": "Mejores precios de hoy",
        "none": "Estamos reuniendo el historial de precios. Las ofertas aparecen cuando "
                "hay datos reales suficientes (mínimo 30 días).",
        "watching": "Productos que ya estamos vigilando",
        "open": "Abrir la web completa",
        "save": "ahorro", "avg": "media 90 días", "go": "Ver en la tienda",
        "updated": "Actualizado", "other": "English version",
        "home_title": "{b}: ofertas reales y mejor precio en España",
        "home_h1": "Ofertas reales, sin rebajas falsas",
        "home_lead": "Moda, tecnología, supermercado, belleza y viajes. "
                     "Cada precio se compara con su media real de 90 días.",
        "lead_live": "Las mejores ofertas de hoy en tiendas fiables, encontradas por comunidades de "
                     "ofertas y revisadas cada día. Mientras reunimos 90 días de historial de "
                     "precios, compra siempre en la tienda y comprueba allí el precio final.",
        "desc_live": "Ofertas de {m} de hoy en tiendas fiables, revisadas cada día. Cupones y "
                     "muestras gratis en España y EE. UU.",
        "home_lead_live": "Moda, tecnología, supermercado, belleza y viajes: las mejores ofertas de hoy "
                          "en tiendas fiables, revisadas cada día.",
        "alerts": "🔔 Únete gratis: avisos de ofertas muy pronto",
    },
    "en": {
        "region": "us", "locale": "en_US", "home": "Home",
        "names": {"moda": "Fashion", "tecnologia": "Tech", "supermercado": "Grocery",
                  "belleza": "Beauty", "viajes": "Travel", "cupones": "Coupons and promo codes", "gratis": "Freebies and free samples"},
        "title": "Real {m} deals in the USA: best price today | {b}",
        "title_short": "{m}: real deals in the USA | {b}",
        "desc": "Real {m} deals compared with the 90-day average price. "
                "Only trusted stores with verified shipping. Updated every day.",
        "h1": "Real {m} deals",
        "lead": "We compare today's price with the real average of the last 90 days. "
                "Fake sales never show up here.",
        "deals": "Best prices today",
        "none": "We are building the price history. Deals appear once there is enough "
                "real data (at least 30 days).",
        "watching": "Products we are already tracking",
        "open": "Open the full site",
        "save": "off", "avg": "90-day avg", "go": "See in store",
        "updated": "Updated", "other": "Versión en español",
        "home_title": "{b}: real deals and best prices in the USA",
        "home_h1": "Real deals, no fake sales",
        "home_lead": "Fashion, tech, grocery, beauty and travel. "
                     "Every price is checked against its real 90-day average.",
        "lead_live": "Today's best deals from trusted stores, found by deal communities and "
                     "checked every day. While we build 90 days of price history, always "
                     "check the final price at the store.",
        "desc_live": "Today's {m} deals from trusted US stores, checked every day. "
                     "Coupons and free samples too.",
        "home_lead_live": "Fashion, tech, grocery, beauty and travel: today's best deals from "
                          "trusted stores, checked every day.",
        "alerts": "🔔 Join free: deal alerts coming soon",
    },
}

# Búsquedas de productos reales y populares: (menú, sección, España, EE. UU., marca)
POOL = [
    ("moda", "hombre", "Tommy Hilfiger polo hombre", "Tommy Hilfiger polo men", "Tommy Hilfiger"),
    ("moda", "mujer", "Michael Kors bolso", "Michael Kors handbag", "Michael Kors"),
    ("moda", "calzado-complementos", "Adidas Samba", "Adidas Samba sneakers", "Adidas"),
    ("moda", "hombre", "Levi's 501 vaqueros", "Levi's 501 jeans", "Levi's"),
    ("moda", "calzado-complementos", "reloj Casio G-Shock", "Casio G-Shock watch", "Casio"),
    ("moda", "mujer", "Calvin Klein bolso mujer", "Calvin Klein women bag", "Calvin Klein"),
    ("moda", "calzado-complementos", "New Balance 530", "New Balance 530 sneakers", "New Balance"),
    ("moda", "hombre", "Hugo Boss camisa hombre", "Hugo Boss shirt men", "Hugo Boss"),
    ("moda", "mujer", "Guess bolso mujer", "Guess women handbag", "Guess"),
    ("moda", "calzado-complementos", "Ray-Ban Wayfarer", "Ray-Ban Wayfarer sunglasses", "Ray-Ban"),
    ("moda", "calzado-complementos", "Nike Air Force 1", "Nike Air Force 1 sneakers", "Nike"),
    ("moda", "hombre", "Ralph Lauren polo hombre", "Ralph Lauren polo men", "Ralph Lauren"),
    ("moda", "mujer", "Pandora pulsera", "Pandora bracelet", "Pandora"),
    ("moda", "calzado-complementos", "Converse Chuck Taylor", "Converse Chuck Taylor", "Converse"),
    ("tecnologia", "moviles-tablets", "Samsung Galaxy S25 nuevo", "Samsung Galaxy S25 unlocked new", "Samsung"),
    ("tecnologia", "moviles-tablets", "iPad Air M2 nuevo", "iPad Air M2 new", "Apple"),
    ("tecnologia", "perifericos", "AirPods Pro 2", "AirPods Pro 2", "Apple"),
    ("tecnologia", "gaming-consolas", "Nintendo Switch OLED", "Nintendo Switch OLED console", "Nintendo"),
    ("tecnologia", "gaming-consolas", "Xbox Series X consola", "Xbox Series X console", "Microsoft"),
    ("tecnologia", "ordenadores-componentes", "SSD Samsung 990 Pro 2TB", "Samsung 990 Pro 2TB SSD", "Samsung"),
    ("tecnologia", "ordenadores-componentes", "MacBook Air M3 nuevo", "MacBook Air M3 new", "Apple"),
    ("tecnologia", "tv-audio", "Sonos Era 100", "Sonos Era 100 speaker", "Sonos"),
    ("tecnologia", "tv-audio", "barra de sonido Samsung", "Samsung soundbar", "Samsung"),
    ("tecnologia", "perifericos", "Logitech MX Master 3S", "Logitech MX Master 3S mouse", "Logitech"),
    ("tecnologia", "moviles-tablets", "Apple Watch Series 10", "Apple Watch Series 10", "Apple"),
    ("tecnologia", "tv-audio", "Sony WH-1000XM5", "Sony WH-1000XM5 headphones", "Sony"),
    ("tecnologia", "gaming-consolas", "mando DualSense PS5", "PS5 DualSense controller", "Sony"),
    ("tecnologia", "perifericos", "Kindle Paperwhite", "Kindle Paperwhite", "Amazon"),
    ("tecnologia", "tv-audio", "JBL Charge 5", "JBL Charge 5 speaker", "JBL"),
    ("tecnologia", "ordenadores-componentes", "monitor LG UltraGear 27", "LG UltraGear 27 monitor", "LG"),
    ("tecnologia", "perifericos", "GoPro Hero 12", "GoPro Hero 12", "GoPro"),
    ("belleza", "cremas-serums", "La Roche-Posay Effaclar Duo", "La Roche-Posay Effaclar Duo", "La Roche-Posay"),
    ("belleza", "cremas-serums", "The Ordinary Niacinamide 10%", "The Ordinary Niacinamide 10%", "The Ordinary"),
    ("belleza", "cremas-serums", "CeraVe crema hidratante", "CeraVe moisturizing cream", "CeraVe"),
    ("belleza", "alternativas", "serum retinol 0.5%", "retinol serum 0.5%", ""),
    ("belleza", "cremas-serums", "ISDIN Fusion Water SPF 50", "ISDIN Eryfotona SPF 50", "ISDIN"),
    ("belleza", "cremas-serums", "Clinique Moisture Surge", "Clinique Moisture Surge", "Clinique"),
    ("belleza", "alternativas", "perfume Carolina Herrera Good Girl", "Carolina Herrera Good Girl perfume", "Carolina Herrera"),
    ("belleza", "alternativas", "Dyson Airwrap", "Dyson Airwrap", "Dyson"),
    ("belleza", "cremas-serums", "Estée Lauder Advanced Night Repair", "Estee Lauder Advanced Night Repair", "Estée Lauder"),
    ("supermercado", "proteinas-saludable", "proteína whey 1kg", "whey protein 2lb", ""),
    ("supermercado", "bebidas", "café en grano 1kg", "whole bean coffee 2lb", ""),
    ("supermercado", "despensa", "aceite de oliva virgen extra 5 litros", "extra virgin olive oil 3 liter", ""),
    ("supermercado", "bebidas", "cápsulas Nespresso", "Nespresso capsules", "Nespresso"),
    ("supermercado", "proteinas-saludable", "creatina monohidrato 500g", "creatine monohydrate 500g", ""),
    ("supermercado", "despensa", "detergente Ariel cápsulas", "Tide pods", ""),
    ("supermercado", "packs-ahorro", "pack pañales Dodot", "Pampers diapers pack", ""),
    ("supermercado", "bebidas", "té matcha en polvo", "matcha green tea powder", ""),
]


def load(name, default):
    try:
        with open(os.path.join(DATA, name), "r", encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:  # noqa: BLE001
        return default


def save(path, payload):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=1)
        fh.write("\n")


def write_text(rel, text):
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    old = None
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as fh:
            old = fh.read()
    if old != text:
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        return True
    return False


# ---------- 1 y 2: lista de productos ----------
def grow_watchlist(improvements):
    watch = load("watchlist.json", {"queries": []})
    raw = watch.get("queries", [])
    clean, seen = [], set()
    for q in raw:
        if not isinstance(q, dict) or not str(q.get("q", "")).strip():
            continue
        if q.get("region") not in ("es", "us") or q.get("menu") not in MENUS:
            continue
        key = (q["region"], q["q"].strip().lower())
        if key in seen:
            continue
        seen.add(key)
        clean.append(q)
    removed = len(raw) - len(clean)
    if removed:
        improvements.append("Lista de productos limpiada: %d búsquedas repetidas o mal escritas quitadas" % removed)

    count = {}
    for q in clean:
        count[(q["menu"], q.get("section"))] = count.get((q["menu"], q.get("section")), 0) + 1
    pool = sorted(POOL, key=lambda p: count.get((p[0], p[1]), 0))
    added = []
    for menu, section, q_es, q_us, brand in pool:
        if len(added) >= NEW_PER_DAY:
            break
        if ("es", q_es.lower()) in seen:
            continue
        clean.append({"region": "es", "menu": menu, "section": section, "q": q_es, "brand": brand})
        clean.append({"region": "us", "menu": menu, "section": section, "q": q_us, "brand": brand})
        seen.add(("es", q_es.lower()))
        added.append(q_es)
    if added:
        improvements.append("Nuevos productos vigilados en España y EE. UU.: " + ", ".join(added))
    if added or removed:
        watch["queries"] = clean
        save(os.path.join(DATA, "watchlist.json"), watch)
    return added, clean


# ---------- 3: páginas para Google ----------
CSS = """*{box-sizing:border-box}body{margin:0;background:#fbfaf6;color:#1d1a14;font:16px/1.55 system-ui,-apple-system,Segoe UI,Roboto,sans-serif}
a{color:#b8901a}.wrap{width:100%;padding:0 clamp(14px,3vw,48px)}
header{display:flex;align-items:center;gap:12px;padding:14px 0;border-bottom:1px solid #ebe3cf;flex-wrap:wrap}
header img{width:40px;height:40px;border-radius:10px}header b{font-size:20px;color:#1d1a14}
nav{display:flex;gap:8px;flex-wrap:wrap;margin-left:auto}nav a{padding:7px 12px;border:1px solid #ebe3cf;border-radius:999px;text-decoration:none;color:#6f6758;font-size:14px}
nav a.on{background:#c9a227;color:#1d1a14;border-color:#c9a227}
h1{font-size:clamp(26px,4vw,44px);margin:28px 0 8px;color:#1d1a14}.lead{color:#6f6758;max-width:900px}
h2{margin:30px 0 14px;font-size:22px}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:14px}
.card{background:#fff;border:1px solid #ebe3cf;border-radius:14px;padding:16px;display:flex;flex-direction:column;gap:6px}
.card h3{margin:0;font-size:16px;color:#1d1a14}.price{font-size:24px;font-weight:700;color:#b8901a}
.save{display:inline-block;background:#f5c542;color:#1a1300;border-radius:999px;padding:2px 10px;font-weight:700;font-size:13px}
.muted{color:#6f6758;font-size:13px}.badge{font-size:12px;border:1px solid #ebe3cf;border-radius:999px;padding:2px 8px;margin-right:4px}
.btn{display:inline-block;margin-top:auto;padding:10px 14px;border-radius:10px;background:#c9a227;color:#1d1a14;font-weight:700;text-decoration:none;text-align:center}
.cta{display:inline-block;margin:26px 0;padding:14px 22px;border-radius:12px;background:#f5c542;color:#1a1300;font-weight:800;text-decoration:none}
ul.watch{columns:3 220px;padding-left:18px;color:#3a352b}footer{margin:40px 0 24px;padding-top:16px;border-top:1px solid #ebe3cf;color:#6f6758;font-size:13px}footer .afil{margin:0 0 8px}
.rel{display:flex;flex-wrap:wrap;gap:8px}.rel a{padding:7px 12px;border:1px solid #ebe3cf;border-radius:999px;background:#fff;text-decoration:none;font-size:14px;color:#1d1a14}
details{background:#fff;border:1px solid #ebe3cf;border-radius:12px;padding:12px 14px;margin:8px 0}summary{font-weight:700;cursor:pointer}"""


# ---------- enlaces a las páginas de EE. UU. y preguntas (16/12) ----------
# Las páginas /en/ y /es/ no enlazaban con /us/ (Amazon, Walmart, Target, cupones, muestras,
# fechas de envío de Navidad), que solo se alcanzaban desde el mapa del sitio.
US_LINKS = {
    "en": ("🇺🇸 Today's deals in the USA", [
        ("us/", "All US deals"), ("us/amazon-deals-today/", "Amazon deals today"),
        ("us/walmart-deals-today/", "Walmart deals today"), ("us/target-deals-today/", "Target deals today"),
        ("us/best-buy-deals-today/", "Best Buy deals today"), ("us/coupon-codes-today/", "Coupon codes today"),
        ("us/free-samples-by-mail/", "Free samples by mail"), ("us/holiday-deals/", "Holiday deals")],
        ("us/christmas-shipping-deadlines/", "🎄 Last day to ship for Christmas")),
    "es": ("🇺🇸 ¿Compras en EE. UU.? Ofertas de hoy en español", [
        ("us/es/", "Todas las ofertas de EE. UU."), ("us/es/ofertas-amazon-hoy/", "Ofertas de Amazon hoy"),
        ("us/es/ofertas-walmart-hoy/", "Ofertas de Walmart hoy"), ("us/es/ofertas-target-hoy/", "Ofertas de Target hoy"),
        ("us/es/cupones-de-descuento/", "Cupones de descuento"), ("us/es/muestras-gratis-por-correo/", "Muestras gratis por correo"),
        ("us/es/ofertas-navidad/", "Ofertas de Navidad")],
        ("us/es/fechas-limite-envio-navidad/", "🎄 Último día para enviar por Navidad")),
}
# Temporada de después de Navidad (1/12 al 10/01): enlace a la página propia con ofertas reales del día
US_AFTER_XMAS = {"en": ("us/after-christmas-deals/", "🎁 After-Christmas deals"),
                 "es": ("us/es/ofertas-despues-de-navidad/", "🎁 Ofertas después de Navidad")}
FAQ = {
    "en": ("Questions", [
        ("Are these deals real?", "Yes. Every deal comes from a trusted store or a public deal community, with its link. Prices can change at any time: the valid price is the store's at checkout."),
        ("Does Promozia sell products?", "No. Promozia finds the best real price and takes you to the store. You buy directly from the store, with its own payment, shipping and returns."),
        ("Is Promozia free?", "Yes. Deals, coupons and free samples are free."),
        ("How can I contact Promozia?", "Write to info@promozia.com. Promozia is a brand of Community16 LLC (Albuquerque, New Mexico, USA).")]),
    "es": ("Preguntas", [
        ("¿Son ofertas reales?", "Sí. Cada oferta sale de una tienda fiable o de una comunidad pública de chollos, con su enlace. Los precios pueden cambiar: el válido es el de la tienda al pagar."),
        ("¿Promozia vende productos?", "No. Promozia encuentra el mejor precio real y te lleva a la tienda. Compras directamente en la tienda, con su pago, envío y devolución."),
        ("¿Promozia es gratis?", "Sí. Las ofertas, los cupones y las muestras gratis son gratis."),
        ("¿Cómo contacto con Promozia?", "Escribe a info@promozia.com. Promozia es una marca de Community16 LLC (Albuquerque, Nuevo México, EE. UU.).")]),
}


def us_block(lang, depth, today):
    title, links, xmas = US_LINKS[lang]
    if today[5:7] == "12" or (today[5:7] == "01" and today[8:10] <= "10"):  # temporada de después de Navidad
        links = [US_AFTER_XMAS[lang]] + links
    if today[5:7] == "12" and today[8:10] <= "25":  # solo hasta Navidad
        links = [xmas] + links
    a = "".join('<a href="%s%s">%s</a>' % (depth, href, escape(txt)) for href, txt in links)
    return '<section class="us"><h2>%s</h2><div class="rel">%s</div></section>' % (escape(title), a)


# Rebajas de enero en España (1/12 al 28/02): enlace a la página propia con ofertas reales del día
# (la escribe scripts/seo_pages.py en es/rebajas-de-enero/; si no existe, no se enlaza)
ES_REBAJAS = ("es/rebajas-de-enero/", "🏷️ Rebajas de enero 2027: ofertas reales de hoy en España")


# Regalos de Reyes (1/12 al 6/01): va delante de las rebajas mientras dura la temporada (seo_pages.py, es/regalos-de-reyes/)
ES_REYES = ("es/regalos-de-reyes/", "👑 Ofertas para regalos de Reyes 2027")


def es_rebajas_block(lang, depth, today):
    if lang != "es" or today[5:7] not in ("12", "01", "02"):
        return ""
    links = []
    if (today[5:7] == "12" or (today[5:7] == "01" and today[8:10] <= "06")) and os.path.exists(os.path.join(ROOT, ES_REYES[0], "index.html")):
        links.append(ES_REYES)
    if os.path.exists(os.path.join(ROOT, ES_REBAJAS[0], "index.html")):
        links.append(ES_REBAJAS)
    if not links:
        return ""
    return ('<section class="us"><h2>🇪🇸 Temporada de rebajas</h2><div class="rel">%s</div></section>'
            % "".join('<a href="%s%s">%s</a>' % (depth, h, escape(t)) for h, t in links))


def faq_block(lang):
    title, qs = FAQ[lang]
    return "<h2>%s</h2>%s" % (escape(title), "".join(
        "<details><summary>%s</summary><p>%s</p></details>" % (escape(q), escape(r)) for q, r in qs))


def page_url(lang, menu=None):
    if menu is None:
        return "%s%s/" % (SITE, lang)
    return "%s%s/%s/" % (SITE, lang, menu if lang == "es" else SLUG_EN[menu])


def money(v, cur, lang):
    try:
        s = "{:,.2f}".format(float(v))
    except Exception:  # noqa: BLE001
        return ""
    if lang == "es":
        s = s.replace(",", "X").replace(".", ",").replace("X", ".")
        return "%s %s" % (s, "€" if cur == "EUR" else cur)
    return ("$" if cur == "USD" else cur + " ") + s


def build_page(lang, menu, deals, watch, today):
    t = TXT[lang]
    other = "en" if lang == "es" else "es"
    is_home = menu is None
    mname = "" if is_home else t["names"][menu]
    _m = mname.lower() if lang == "es" else mname
    title = (t["home_title"] if is_home else t["title"]).format(m=_m, b=BRAND)
    if not is_home and len(title) > TITLE_MAX:
        # Google corta los títulos largos: usamos la versión corta (el nombre de la sección ya es largo).
        title = t["title_short"].format(m=mname, b=BRAND)
    desc = t["desc"].format(m=mname.lower() if lang == "es" else mname) if not is_home else t["home_lead"]
    h1 = t["home_h1"] if is_home else t["h1"].format(m=mname.lower() if lang == "es" else mname)
    url = page_url(lang, menu)
    depth = "../" if is_home else "../../"
    region = t["region"]

    mine = [d for d in deals if d.get("region") == region and (is_home or d.get("menu") == menu)]
    mine.sort(key=lambda d: -(d.get("saving_pct") or 0))
    mine = mine[:MAX_DEALS_PER_PAGE]

    nav = ['<a href="%s"%s>%s</a>' % (page_url(lang), ' class="on"' if is_home else "", t["home"])]
    for m in MENUS:
        nav.append('<a href="%s"%s>%s</a>' % (page_url(lang, m), ' class="on"' if m == menu else "", t["names"][m]))
    nav.append('<a href="%s" hreflang="%s">%s</a>' % (page_url(other, menu), other, TXT[lang]["other"]))

    cards = []
    for d in mine:
        b = d.get("best") or {}
        cur = b.get("currency", "EUR" if region == "es" else "USD")
        badges = "".join('<span class="badge">%s</span>' % escape(str(x)) for x in (d.get("badges") or [])[:3])
        save_txt = ('<span class="save">-%d%% %s</span>' % (round(d["saving_pct"]), t["save"])) if d.get("saving_pct") else ""
        avg = ('<span class="muted">%s: %s</span>' % (t["avg"], money(b.get("avg90"), cur, lang))) if b.get("avg90") else ""
        cards.append(
            '<article class="card"><h3>%s</h3><div class="price">%s</div><div>%s</div>%s'
            '<div class="muted">%s</div><div>%s</div>'
            '<a class="btn" href="%s" target="_blank" rel="sponsored nofollow noopener">%s</a></article>'
            % (escape(d.get("name", "")), money(b.get("price"), cur, lang), save_txt, avg,
               escape(b.get("store_name", "")), badges, escape(b.get("url", "#")), t["go"]))

    if not cards:
        if menu in ("gratis", "cupones"):
            src = ("free.json", "items") if menu == "gratis" else ("coupons.json", "items")
            pool = [x for x in load(src[0], {"items": []}).get(src[1], []) if x.get("region") == region]
            for x in pool[:MAX_DEALS_PER_PAGE]:
                cards.append('<article class="card"><h3>%s</h3><div class="muted">%s</div><div class="muted">%s</div>'
                             '<a class="btn" href="%s" target="_blank" rel="nofollow noopener">%s</a></article>'
                             % (escape(x.get("title", "")), escape((x.get("what") or x.get("store") or "")[:160]), escape(x.get("source", "")),
                                escape(x.get("url", "#")), "Cómo conseguirlo" if lang == "es" else "How to get it"))
        else:
            pool = [o for o in load("offers.json", {"offers": []}).get("offers", [])
                    if o.get("region") == region and (is_home or o.get("menu") == menu)]
            pool.sort(key=lambda o: -(o.get("temp") or 0))
            for o in pool[:MAX_DEALS_PER_PAGE]:
                cards.append('<article class="card"><h3>%s</h3><div class="price">%s</div><div class="muted">%s · %s</div>'
                             '<a class="btn" href="%s" target="_blank" rel="nofollow noopener">%s</a></article>'
                             % (escape(o.get("title", "")), money(o.get("price"), o.get("currency"), lang) if o.get("price") else "",
                                escape(o.get("store", "")), escape(o.get("source", "")), escape(o.get("url", "#")), t["go"]))
    live = bool(cards) and not mine  # ofertas de comunidades, sin historial de 90 días
    if live:
        desc = t["home_lead_live"] if is_home else t["desc_live"].format(m=mname.lower() if lang == "es" else mname)
    if cards:
        body = '<h2>%s</h2><div class="grid">%s</div>' % (t["deals"], "".join(cards))
    else:
        tracked = sorted({q["q"] for q in watch if q.get("region") == region and (is_home or q.get("menu") == menu)})
        items = "".join("<li>%s</li>" % escape(x) for x in tracked[:60])
        body = '<p class="lead">%s</p>' % t["none"]
        if items:
            body += '<h2>%s</h2><ul class="watch">%s</ul>' % (t["watching"], items)

    app_hash = "" if is_home else "#" + menu
    set_pref = "try{localStorage.setItem('lang','%s');localStorage.setItem('region','%s')}catch(e){}" % (lang, region)
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": title, "url": url,
          "inLanguage": lang, "isPartOf": {"@type": "WebSite", "name": BRAND, "url": SITE}}
    ld = {"@context": "https://schema.org", "@graph": [dict((k, v) for k, v in ld.items() if k != "@context"),
          {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}}
                                              for q, r in FAQ[lang][1]]}]}
    if mine:
        ld["@graph"][0]["mainEntity"] = {"@type": "ItemList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": d.get("name", ""),
             "url": (d.get("best") or {}).get("url", "")} for i, d in enumerate(mine)]}

    return """<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="{lang}" href="{url}">
<link rel="alternate" hreflang="{other}" href="{other_url}">
<link rel="alternate" hreflang="x-default" href="{site}">
<meta property="og:type" content="website">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{site}assets/og.png">
<meta property="og:locale" content="{locale}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#ffffff">
<link rel="icon" href="{depth}assets/logo.png">
<link rel="apple-touch-icon" href="{depth}assets/logo.png">
<script type="application/ld+json">{ld}</script>
<style>{css}</style>
</head>
<body>
<div class="wrap">
<header><a href="{depth}"><img src="{depth}assets/logo.png" alt="{brand}"></a><b>{brand}</b><nav>{nav}</nav></header>
<main>
<h1>{h1}</h1>
<p class="lead">{lead}</p>
<p><a class="cta" href="{depth}?alerts=1&amp;region={region}&amp;lang={lang}" onclick="{set_pref}">{alerts}</a></p>
{body}
<a class="cta" href="{depth}{app_hash}" onclick="{set_pref}">{open} →</a>
{usb}
{faq}
</main>
<footer>{aviso}{updated}: {today} · Community16 LLC · Albuquerque, New Mexico, USA · <a href="mailto:info@promozia.com">info@promozia.com</a> · <a href="/privacidad/">Privacidad</a> · <a href="/privacy/">Privacy</a></footer>
</div>
</body>
</html>
""".format(aviso=aviso_afiliacion(lang), lang=lang, title=escape(title), desc=escape(desc), url=url, other=other,
           other_url=page_url(other, menu), site=SITE, locale=t["locale"], depth=depth,
           ld=json.dumps(ld, ensure_ascii=False).replace("</", "<\\/"), css=CSS, brand=escape(BRAND),
           nav="".join(nav), h1=escape(h1), lead=escape((t["lead_live"] if live else t["lead"]) if not is_home
                        else (t["home_lead_live"] if live else t["home_lead"])),
           region=region, alerts=escape(t["alerts"]),
           body=body, app_hash=app_hash, set_pref=set_pref, open=t["open"],
           updated=t["updated"], today=today, usb=es_rebajas_block(lang, depth, today) + us_block(lang, depth, today), faq=faq_block(lang))


def build_pages(watch, today, improvements):
    deals = load("deals.json", {"deals": []}).get("deals", []) or []
    pages, changed = [], 0
    for lang in ("es", "en"):
        for menu in [None] + MENUS:
            rel = "%s/index.html" % lang if menu is None else "%s/%s/index.html" % (
                lang, menu if lang == "es" else SLUG_EN[menu])
            if write_text(rel, build_page(lang, menu, deals, watch, today)):
                changed += 1
            pages.append(page_url(lang, menu))
    if changed:
        improvements.append("Páginas para Google y Bing actualizadas: %d (español e inglés)" % changed)
    return pages


# ---------- 4: mapa de la web ----------
def write_sitemap(pages, today):
    rows = ['  <url><loc>%s</loc><lastmod>%s</lastmod><changefreq>daily</changefreq><priority>1.0</priority></url>'
            % (SITE, today)]
    for p in pages:
        rows.append('  <url><loc>%s</loc><lastmod>%s</lastmod><changefreq>daily</changefreq><priority>0.8</priority></url>'
                    % (p, today))
    for p in (SITE + "privacidad/", SITE + "privacy/"):
        rows.append('  <url><loc>%s</loc><lastmod>%s</lastmod><changefreq>monthly</changefreq><priority>0.3</priority></url>'
                    % (p, today))
    write_text("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n'
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(rows) + "\n</urlset>\n")


# ---------- 5: revisión de calidad ----------
def quality_audit():
    notes = []
    try:
        with open(os.path.join(ROOT, "index.html"), "r", encoding="utf-8") as fh:
            html = fh.read()
    except Exception:  # noqa: BLE001
        return ["No se pudo leer la página principal"]
    checks = {
        'name="description"': "Falta la descripción para Google en la página principal",
        'og:image': "Falta la imagen para compartir en redes",
        'rel="canonical"': "Falta la dirección principal (canonical)",
        'application/ld+json': "Faltan los datos de empresa para Google",
        'name="viewport"': "Falta el ajuste para móvil",
    }
    for needle, msg in checks.items():
        if needle not in html:
            notes.append(msg)
    for asset in ("assets/logo.png", "assets/og.png"):
        if not os.path.exists(os.path.join(ROOT, asset)):
            notes.append("Falta la imagen " + asset)
    size_kb = len(html.encode("utf-8")) / 1024
    if size_kb > 150:
        notes.append("La página principal pesa %d KB: conviene aligerarla" % size_kb)
    return notes


def main():
    today = datetime.now(timezone.utc).date().isoformat()
    growth = load("growth.json", {"history": []})
    force = os.environ.get("FORCE") == "1"
    if growth.get("last_day") == today:
        if not force:
            print("La mejora de hoy ya está hecha.")
            return
        # Ya creció hoy: solo se refrescan las páginas con las ofertas nuevas
        watch = load("watchlist.json", {"queries": []}).get("queries", [])
        write_sitemap(build_pages(watch, today, []), today)
        print("Páginas refrescadas.")
        return

    improvements = []
    added, watch = grow_watchlist(improvements)
    pages = build_pages(watch, today, improvements)
    write_sitemap(pages, today)
    audit = quality_audit()
    if not audit:
        improvements.append("Revisión de calidad superada: textos para Google, imagen para redes y logo correctos")

    status = load("status.json", {})
    health = load("health.json", {})
    sources = load("sources.json", {"sources": []}).get("sources", [])
    pending = [s["name"] for s in sources if "pendiente" in s.get("status", "") or "falta" in s.get("status", "")]
    empty_menus = [m for m, n in (status.get("deals_by_menu") or {}).items() if not n]

    next_steps = list(audit)
    if pending:
        next_steps.append("Conectar tiendas: " + ", ".join(pending[:4]))
    if empty_menus:
        next_steps.append("Menús todavía sin ofertas: " + ", ".join(empty_menus))
    if not status.get("stores_verified"):
        next_steps.append("Verificar la primera tienda para empezar a publicar ofertas")
    if health and not health.get("ok", True):
        next_steps.append("Revisar avisos del mantenimiento")

    entry = {"date": today, "added_queries": added, "improvements": improvements,
             "pages": len(pages) + 1, "products_tracked": status.get("products_in", 0),
             "deals_published": status.get("deals_out", 0), "watchlist_size": len(watch)}
    history = [h for h in growth.get("history", []) if h.get("date") != today]
    save(os.path.join(DATA, "growth.json"), {
        "engine": "motor de mejora diaria", "last_day": today, "today": entry,
        "next_steps": next_steps, "history": (history + [entry])[-90:]})

    log = load("changelog.json", {"days": []})
    days = [d for d in log.get("days", []) if d.get("date") != today]
    days.append({"date": today, "improvements": improvements})
    save(os.path.join(DATA, "changelog.json"), {"days": days[-120:]})
    print(json.dumps(entry, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
