#!/usr/bin/env python3
"""
Promozia - 5 MOTORES NUEVOS DE CALIDAD DE DATOS.

Cada motor es una función aparte que devuelve:
  {"id", "nombre", "ok", "metrica", "valor", "detalle"}
Si un motor falla, se apunta ok=false y siguen los demás (nunca rompe la web).
Los cambios sobre los datos son SEGUROS y conservadores.

  1) enlaces_vivos      -> comprueba hasta 60 enlaces por vuelta; quita los que dan 404/410 dos veces seguidas
  2) duplicados         -> quita ofertas repetidas (se queda la más reciente)
  3) cupones_caducados  -> quita cupones con más de 7 días o marcados como caducados
  4) imagenes           -> mide ofertas/cupones/gratis sin imagen; pone el logo de la tienda si existe
  5) temporada          -> etiqueta ofertas con la campaña activa (campo "campaign")

Guarda el informe en data/motores_datos.json.
Variables: PZ_DATA (carpeta de datos), SECO=1 (no quita ni cambia nada).
Solo librería estándar.
"""

import json
import os
import re
import unicodedata
import urllib.error
import urllib.request
from datetime import date, datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = "PromoziaBot/1.0 (+https://promozia.com)"
MAX_ENLACES = 60
DIAS_CUPON = 7
ARCHIVOS = [("offers.json", "offers"), ("coupons.json", "items"), ("free.json", "items")]


# ---------------------------------------------------------------- utilidades
def carpeta():
    return os.environ.get("PZ_DATA") or os.path.join(ROOT, "data")


def seco():
    return os.environ.get("SECO") == "1"


def cargar(nombre, defecto):
    try:
        with open(os.path.join(carpeta(), nombre), "r", encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:  # noqa: BLE001
        return defecto


def guardar(nombre, datos):
    with open(os.path.join(carpeta(), nombre), "w", encoding="utf-8") as fh:
        json.dump(datos, fh, ensure_ascii=False, indent=1)
        fh.write("\n")


def ahora():
    return datetime.now(timezone.utc)


def normalizar(texto):
    """Minúsculas, sin tildes ni signos."""
    t = unicodedata.normalize("NFKD", str(texto or "")).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9 ]+", " ", t.lower()).split()


def fecha(valor):
    """Convierte un texto ISO en fecha con zona horaria (o None)."""
    try:
        f = datetime.fromisoformat(str(valor).replace("Z", "+00:00"))
        return f if f.tzinfo else f.replace(tzinfo=timezone.utc)
    except Exception:  # noqa: BLE001
        return None


def resultado(id_, nombre, ok, metrica, valor, detalle):
    return {"id": id_, "nombre": nombre, "ok": ok, "metrica": metrica, "valor": valor, "detalle": detalle}


def guardar_lista(nombre, clave, datos):
    """Guarda manteniendo la estructura y actualiza 'count' si existe."""
    if "count" in datos:
        datos["count"] = len(datos[clave])
    guardar(nombre, datos)


# ---------------------------------------------------------------- 1) enlaces vivos
def peticion(url, metodo="HEAD", extra=None):
    """Devuelve el código HTTP (0 si no hay respuesta). Se sustituye en las pruebas."""
    cab = {"User-Agent": UA}
    cab.update(extra or {})
    req = urllib.request.Request(url, method=metodo, headers=cab)
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception:  # noqa: BLE001
        return 0


def comprobar(url):
    codigo = peticion(url, "HEAD")
    if codigo == 405:
        codigo = peticion(url, "GET", {"Range": "bytes=0-0"})
    return codigo


def motor_enlaces_vivos():
    nombre = "Enlaces vivos"
    estado = cargar("enlaces_estado.json", {})
    if not isinstance(estado, dict):
        estado = {}
    datos = {a: cargar(a, {}) for a, _ in ARCHIVOS}
    urls = []
    for a, clave in ARCHIVOS:
        for it in datos[a].get(clave, []):
            u = it.get("url", "")
            if isinstance(u, str) and u.startswith("http") and u not in urls:
                urls.append(u)
    # rotación: primero las que nunca se comprobaron o llevan más tiempo
    urls.sort(key=lambda u: estado.get(u, {}).get("fecha", ""))
    lote = urls[:MAX_ENLACES]
    vivos = muertos_ahora = sin_respuesta = 0
    por_quitar = set()
    for u in lote:
        codigo = comprobar(u)
        previo = estado.get(u, {})
        if codigo == 0:
            sin_respuesta += 1
            estado[u] = {"fecha": ahora().isoformat(), "codigo": 0, "muertos": previo.get("muertos", 0)}
            continue
        if codigo in (404, 410):
            muertos_ahora += 1
            n = previo.get("muertos", 0) + 1
            if n >= 2:
                por_quitar.add(u)
        else:
            n = 0
            if codigo < 400 or codigo in (401, 403, 429):
                vivos += 1
        estado[u] = {"fecha": ahora().isoformat(), "codigo": codigo, "muertos": n}
    # limpiar el estado de enlaces que ya no existen
    estado = {u: v for u, v in estado.items() if u in set(urls)}
    guardar("enlaces_estado.json", estado)
    quitados = 0
    if por_quitar and not seco():
        for a, clave in ARCHIVOS:
            d = datos[a]
            antes = len(d.get(clave, []))
            d[clave] = [it for it in d.get(clave, []) if it.get("url") not in por_quitar]
            if len(d[clave]) != antes:
                quitados += antes - len(d[clave])
                guardar_lista(a, clave, d)
    con_resp = len(lote) - sin_respuesta
    if lote and con_resp == 0:
        return resultado("enlaces_vivos", nombre, False, "% enlaces vivos", None,
                         "Sin respuesta de red en %d enlaces; no se cambia nada." % len(lote))
    pct = round(100.0 * vivos / con_resp, 1) if con_resp else 100.0
    return resultado("enlaces_vivos", nombre, True, "% enlaces vivos", pct,
                     "Comprobados %d, vivos %d, caídos ahora %d, sin respuesta %d, quitados %d%s." % (
                         len(lote), vivos, muertos_ahora, sin_respuesta, quitados, " (modo seco)" if seco() else ""))


# ---------------------------------------------------------------- 2) duplicados
def motor_duplicados():
    nombre = "Ofertas duplicadas"
    d = cargar("offers.json", None)
    if not d or "offers" not in d:
        return resultado("duplicados", nombre, False, "duplicados quitados", 0, "No hay offers.json")

    def reciente(o):
        return max(o.get("last_seen", ""), o.get("published", ""), o.get("first_seen", ""))

    mejor = {}
    for o in d["offers"]:
        pal = normalizar(o.get("title"))[:6]
        if len(pal) < 3:
            continue
        clave = (o.get("region"), o.get("store_id") or o.get("store"), " ".join(pal))
        if clave not in mejor or reciente(o) > reciente(mejor[clave]):
            mejor[clave] = o
    quitar = []
    for o in d["offers"]:
        pal = normalizar(o.get("title"))[:6]
        if len(pal) < 3:
            continue
        clave = (o.get("region"), o.get("store_id") or o.get("store"), " ".join(pal))
        if mejor[clave] is not o:
            quitar.append(o)
    if quitar and not seco():
        ids = {id(o) for o in quitar}
        d["offers"] = [o for o in d["offers"] if id(o) not in ids]
        guardar_lista("offers.json", "offers", d)
    return resultado("duplicados", nombre, True, "duplicados quitados", len(quitar),
                     "%d repetidas%s." % (len(quitar), " (modo seco, no se quitó nada)" if seco() else " quitadas"))


# ---------------------------------------------------------------- 3) cupones caducados
RX_CADUCADO = re.compile(r"\b(expirad[oa]s?|caducad[oa]s?|expired)\b", re.I)


def motor_cupones_caducados():
    nombre = "Cupones caducados"
    d = cargar("coupons.json", None)
    if not d or "items" not in d:
        return resultado("cupones_caducados", nombre, False, "cupones quitados", 0, "No hay coupons.json")
    limite = ahora() - timedelta(days=DIAS_CUPON)
    vigentes, quitar = [], 0
    for c in d["items"]:
        f = fecha(c.get("date")) or fecha(c.get("last_seen"))
        viejo = f is not None and f < limite
        if viejo or RX_CADUCADO.search(c.get("title", "")):
            quitar += 1
        else:
            vigentes.append(c)
    total = len(d["items"])
    if quitar and not seco():
        d["items"] = vigentes
        guardar_lista("coupons.json", "items", d)
    pct = round(100.0 * (total - quitar) / total, 1) if total else 100.0
    return resultado("cupones_caducados", nombre, True, "cupones quitados", quitar,
                     "%d de %d caducados; %s%% vigentes%s." % (quitar, total, pct, " (modo seco)" if seco() else ""))


# ---------------------------------------------------------------- 4) imágenes
def buena(img):
    return isinstance(img, str) and img.startswith("https")


def motor_imagenes():
    nombre = "Imágenes"
    tienda_logo = {}
    sd = cargar("stores_directory.json", {})
    for lista in (sd.get("es", []), sd.get("us", [])):
        for t in lista:
            for campo in ("logo", "logo_url"):
                if buena(t.get(campo)):
                    tienda_logo[t.get("id")] = t[campo]
    total = con = arregladas = 0
    for a, clave in ARCHIVOS:
        d = cargar(a, None)
        if not d or clave not in d:
            continue
        cambio = False
        for it in d[clave]:
            total += 1
            if not buena(it.get("image")):
                logo = tienda_logo.get(it.get("store_id"))
                if logo and not seco():
                    it["image"] = logo
                    cambio = True
                    arregladas += 1
            if buena(it.get("image")):
                con += 1
        if cambio:
            guardar_lista(a, clave, d)
    pct = round(100.0 * con / total, 1) if total else 100.0
    return resultado("imagenes", nombre, True, "% con imagen", pct,
                     "%d de %d con imagen https; %d arregladas con logo de tienda%s." % (
                         con, total, arregladas, "" if tienda_logo else " (no hay campo de logo en stores_directory: solo se mide)"))


# ---------------------------------------------------------------- 5) temporada
PARASITAS = {"de", "del", "la", "el", "los", "las", "day", "sales", "dia", "rebajas", "and", "the", "spain", "mundial"}


def palabras_campana(c):
    pal = set()
    for campo in ("name_es", "name_en"):
        pal.update(p for p in normalizar(c.get(campo)) if len(p) >= 4 and p not in PARASITAS)
    return pal


def activa(c, hoy):
    if c.get("live") is True:
        return True
    try:
        ini = date.fromisoformat(c.get("date"))
        return ini <= hoy < ini + timedelta(days=int(c.get("days", 1)))
    except Exception:  # noqa: BLE001
        return False


def motor_temporada():
    nombre = "Temporada"
    d = cargar("offers.json", None)
    camp = cargar("campaigns.json", {}).get("campaigns", [])
    if not d or "offers" not in d:
        return resultado("temporada", nombre, False, "ofertas etiquetadas", 0, "No hay offers.json")
    hoy = ahora().date()
    activas = [(c, palabras_campana(c)) for c in camp if activa(c, hoy)]
    etiquetadas = 0
    for o in d["offers"]:
        pal = set(normalizar(o.get("title")))
        etiqueta = None
        for c, claves in activas:
            if c.get("region") in ("both", o.get("region")) and pal & claves:
                etiqueta = c["id"]
                break
        if etiqueta:
            etiquetadas += 1
            if not seco():
                o["campaign"] = etiqueta
        elif "campaign" in o and not seco():
            del o["campaign"]  # la campaña ya no está activa
    if not seco():
        guardar_lista("offers.json", "offers", d)
    return resultado("temporada", nombre, True, "ofertas etiquetadas", etiquetadas,
                     "%d campañas activas hoy; %d ofertas etiquetadas." % (len(activas), etiquetadas))


# ---------------------------------------------------------------- principal
MOTORES = [
    ("enlaces_vivos", "Enlaces vivos", motor_enlaces_vivos),
    ("duplicados", "Ofertas duplicadas", motor_duplicados),
    ("cupones_caducados", "Cupones caducados", motor_cupones_caducados),
    ("imagenes", "Imágenes", motor_imagenes),
    ("temporada", "Temporada", motor_temporada),
]


def main():
    salida = []
    for id_, nombre, fn in MOTORES:
        try:
            salida.append(fn())
        except Exception as e:  # noqa: BLE001
            salida.append(resultado(id_, nombre, False, "error", None, "Fallo: %s" % e))
    try:
        guardar("motores_datos.json", {"generado": ahora().isoformat(), "motores": salida})
    except Exception as e:  # noqa: BLE001
        print("No se pudo guardar el informe:", e)
    for m in salida:
        print("%s %-18s %s = %s | %s" % ("OK " if m["ok"] else "FALLO", m["id"], m["metrica"], m["valor"], m["detalle"]))
    return salida


if __name__ == "__main__":
    main()
