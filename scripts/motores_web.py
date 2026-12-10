#!/usr/bin/env python3
"""
Promozia - 5 motores de salud de la web.

Solo MIDEN y avisan: no cambian ninguna página.
  1. enlaces_internos     -> enlaces o imágenes internas que apuntan a archivos que no existen.
  2. seo_paginas          -> título, descripción, canonical, idioma, un solo H1 y sitemaps.
  3. datos_estructurados  -> bloques JSON-LD (datos para Google) válidos.
  4. peso_web             -> lo que pesa la portada y cada JSON (con historial de 30 días).
  5. certificado_dominio  -> días que faltan para que caduque el certificado HTTPS.
Guarda el resultado en data/motores_web.json. Un motor que falle nunca para a los demás.
Solo librería estándar. PZ_ROOT cambia la carpeta raíz (para pruebas).
"""

import json
import os
import re
import socket
import ssl
import sys
from datetime import datetime, timezone
from html.parser import HTMLParser
from urllib.parse import unquote, urlparse

DOMINIO = "promozia.com"
# Carpetas que no son páginas publicadas
IGNORAR_DIRS = {".git", ".github", "node_modules", "tests", "scripts", "cloudflare", "yarvis", "assets"}
# Archivos .html que son de verificación, no páginas
IGNORAR_ARCHIVOS_SEO = re.compile(r"^google[0-9a-f]+\.html$")


def raiz():
    """Carpeta raíz del repo (PZ_ROOT para pruebas)."""
    return os.environ.get("PZ_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def resultado(id_, nombre, ok, metrica, valor, detalle):
    return {"id": id_, "nombre": nombre, "ok": bool(ok), "metrica": metrica, "valor": valor, "detalle": detalle}


def leer(ruta):
    with open(ruta, "r", encoding="utf-8", errors="replace") as fh:
        return fh.read()


def listar_html(root):
    """Todos los .html del repo, con ruta relativa a la raíz."""
    salida = []
    for base, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in IGNORAR_DIRS)
        for f in sorted(files):
            if f.endswith(".html"):
                salida.append(os.path.relpath(os.path.join(base, f), root).replace(os.sep, "/"))
    return salida


class Lector(HTMLParser):
    """Saca de un HTML lo que necesitan los motores."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.enlaces = []      # valores de href/src
        self.ld = []           # bloques JSON-LD (texto)
        self.titulo = ""
        self.descripcion = None
        self.canonical = None
        self.lang = None
        self.h1 = 0
        self._en_titulo = False
        self._en_ld = False
        self._ld_actual = []

    def handle_starttag(self, tag, attrs):
        a = dict((k, v if v is not None else "") for k, v in attrs)
        if tag == "html":
            self.lang = a.get("lang")
        elif tag == "title":
            self._en_titulo = True
        elif tag == "h1":
            self.h1 += 1
        elif tag == "meta" and (a.get("name") or "").lower() == "description":
            self.descripcion = a.get("content", "")
        elif tag == "link" and "canonical" in (a.get("rel") or "").lower().split():
            self.canonical = a.get("href", "")
        elif tag == "script" and (a.get("type") or "").lower() == "application/ld+json":
            self._en_ld = True
            self._ld_actual = []
        for clave in ("href", "src"):
            if clave in a:
                self.enlaces.append(a[clave])

    def handle_endtag(self, tag):
        if tag == "title":
            self._en_titulo = False
        elif tag == "script" and self._en_ld:
            self._en_ld = False
            self.ld.append("".join(self._ld_actual))

    def handle_data(self, data):
        if self._en_titulo:
            self.titulo += data
        if self._en_ld:
            self._ld_actual.append(data)


def analizar(ruta):
    lector = Lector()
    try:
        lector.feed(leer(ruta))
        lector.close()
    except Exception:  # noqa: BLE001  (HTML muy roto: usamos lo que se haya leído)
        pass
    return lector


# ---------------------------------------------------------------- 1. enlaces
def es_externo_o_ignorable(valor):
    v = valor.strip()
    if not v or v.startswith("#"):
        return True
    if "${" in v or "'+" in v or "' +" in v or '"+' in v or '" +' in v:
        return True  # plantilla de JavaScript
    bajo = v.lower()
    for pref in ("http://", "https://", "//", "mailto:", "tel:", "data:", "javascript:", "sms:", "whatsapp:"):
        if bajo.startswith(pref):
            return True
    return False


def destino_existe(root, archivo_rel, valor):
    v = valor.strip().split("#", 1)[0].split("?", 1)[0]
    if not v:
        return True
    v = unquote(v)
    if v.startswith("/"):
        ruta = os.path.join(root, v.lstrip("/"))
    else:
        ruta = os.path.join(root, os.path.dirname(archivo_rel), v)
    ruta = os.path.normpath(ruta)
    if os.path.isdir(ruta):
        return os.path.isfile(os.path.join(ruta, "index.html"))
    return os.path.isfile(ruta)


def motor_enlaces_internos():
    root = raiz()
    rotos = []
    total = 0
    paginas = listar_html(root)
    for rel in paginas:
        for valor in analizar(os.path.join(root, rel)).enlaces:
            if es_externo_o_ignorable(valor):
                continue
            total += 1
            if not destino_existe(root, rel, valor):
                rotos.append("%s -> %s" % (rel, valor))
    if rotos:
        detalle = "%d enlaces rotos de %d revisados en %d páginas. Ejemplos: %s" % (
            len(rotos), total, len(paginas), "; ".join(rotos[:10]))
    else:
        detalle = "Todos los %d enlaces internos de %d páginas funcionan." % (total, len(paginas))
    return resultado("enlaces_internos", "Enlaces internos", not rotos, "enlaces rotos", len(rotos), detalle)


# ---------------------------------------------------------------- 2. SEO
def urls_sitemap(texto):
    return re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", texto)


def url_a_archivo(url):
    """https://promozia.com/es/moda/ -> es/moda/index.html (None si es de otro dominio)."""
    p = urlparse(url)
    if p.netloc and p.netloc.lower().replace("www.", "") != DOMINIO:
        return None
    ruta = unquote(p.path).lstrip("/")
    if ruta == "" or ruta.endswith("/"):
        ruta += "index.html"
    return ruta


def problemas_pagina(lector):
    fallos = []
    t = lector.titulo.strip()
    if not 10 <= len(t) <= 70:
        fallos.append("título de %d caracteres (debe tener 10-70)" % len(t))
    if lector.descripcion is None:
        fallos.append("falta meta description")
    elif not 50 <= len(lector.descripcion.strip()) <= 170:
        fallos.append("description de %d caracteres (debe tener 50-170)" % len(lector.descripcion.strip()))
    if not lector.canonical:
        fallos.append("falta canonical")
    if not (lector.lang or "").strip():
        fallos.append("falta lang en <html>")
    if lector.h1 != 1:
        fallos.append("%d etiquetas h1 (debe haber 1)" % lector.h1)
    return fallos


def motor_seo_paginas():
    root = raiz()
    paginas = [p for p in listar_html(root) if not IGNORAR_ARCHIVOS_SEO.match(os.path.basename(p))]
    fallan = []
    for rel in paginas:
        f = problemas_pagina(analizar(os.path.join(root, rel)))
        if f:
            fallan.append("%s: %s" % (rel, ", ".join(f)))
    sitemap_rotos = []
    for nombre in ("sitemap.xml", "sitemap-us.xml"):
        ruta = os.path.join(root, nombre)
        if not os.path.isfile(ruta):
            sitemap_rotos.append("%s no existe" % nombre)
            continue
        for url in urls_sitemap(leer(ruta)):
            archivo = url_a_archivo(url)
            if archivo and not os.path.isfile(os.path.join(root, archivo)):
                sitemap_rotos.append("%s: %s sin archivo" % (nombre, url))
    buenas = len(paginas) - len(fallan)
    pct = round(100.0 * buenas / len(paginas), 1) if paginas else 0.0
    partes = ["%d de %d páginas correctas" % (buenas, len(paginas))]
    if fallan:
        partes.append("Fallan: " + " | ".join(fallan[:10]) + (" ..." if len(fallan) > 10 else ""))
    if sitemap_rotos:
        partes.append("Sitemap: " + "; ".join(sitemap_rotos[:10]))
    ok = bool(paginas) and not fallan and not sitemap_rotos
    return resultado("seo_paginas", "SEO de las páginas", ok, "% páginas correctas", pct, ". ".join(partes))


# ---------------------------------------------------------------- 3. JSON-LD
def motor_datos_estructurados():
    root = raiz()
    total, validos, malos = 0, 0, []
    for rel in listar_html(root):
        for bloque in analizar(os.path.join(root, rel)).ld:
            total += 1
            try:
                dato = json.loads(bloque)
            except ValueError:
                malos.append("%s: JSON no válido" % rel)
                continue
            elementos = dato if isinstance(dato, list) else [dato]
            if elementos and all(isinstance(e, dict) and "@context" in e and "@type" in e
                                 for e in elementos if "@graph" not in e):
                validos += 1
            else:
                malos.append("%s: falta @context o @type" % rel)
    ok = total > 0 and not malos
    detalle = "%d de %d bloques válidos." % (validos, total)
    if malos:
        detalle += " Fallan: " + "; ".join(malos[:10])
    if total == 0:
        detalle = "No hay ningún bloque de datos estructurados."
    return resultado("datos_estructurados", "Datos estructurados (JSON-LD)", ok,
                     "bloques válidos/total", "%d/%d" % (validos, total), detalle)


# ---------------------------------------------------------------- 4. peso
UMBRAL_PORTADA_KB = 1536   # 1,5 MB
UMBRAL_JSON_KB = 800
DIAS_HISTORIAL = 30


def tam_kb(ruta):
    return round(os.path.getsize(ruta) / 1024.0, 1) if os.path.isfile(ruta) else 0.0


def jsons_de_portada(root):
    """Los data/*.json que pide la portada (index.html y extra.js)."""
    nombres = set()
    for f in ("index.html", "extra.js"):
        ruta = os.path.join(root, f)
        if os.path.isfile(ruta):
            nombres.update(re.findall(r"data/([A-Za-z0-9_\-]+\.json)", leer(ruta)))
    return sorted(nombres)


def guardar_historial(root, kb, ahora):
    ruta = os.path.join(root, "data", "peso_historial.json")
    historial = []
    try:
        historial = json.loads(leer(ruta))
        if not isinstance(historial, list):
            historial = []
    except Exception:  # noqa: BLE001
        historial = []
    hoy = ahora.date().isoformat()
    historial = [h for h in historial if isinstance(h, dict) and h.get("dia") != hoy]
    historial.append({"dia": hoy, "portada_kb": kb})
    historial = historial[-DIAS_HISTORIAL:]
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, "w", encoding="utf-8") as fh:
        json.dump(historial, fh, ensure_ascii=False, indent=1)
    return historial


def motor_peso_web():
    root = raiz()
    datos = os.path.join(root, "data")
    jsons = {}
    if os.path.isdir(datos):
        for f in sorted(os.listdir(datos)):
            if f.endswith(".json") and f != "peso_historial.json" and f != "motores_web.json":
                jsons[f] = tam_kb(os.path.join(datos, f))
    index_kb = tam_kb(os.path.join(root, "index.html"))
    extra_kb = tam_kb(os.path.join(root, "extra.js"))
    cargados = jsons_de_portada(root)
    portada = round(index_kb + extra_kb + sum(jsons.get(n, 0.0) for n in cargados), 1)
    grandes = ["%s %d KB" % (n, k) for n, k in jsons.items() if k > UMBRAL_JSON_KB]
    historial = guardar_historial(root, portada, datetime.now(timezone.utc))
    top = sorted(jsons.items(), key=lambda x: -x[1])[:3]
    detalle = "Portada %.0f KB (index %.0f + extra.js %.0f + %d JSON). Mayores JSON: %s. Historial: %d días." % (
        portada, index_kb, extra_kb, len(cargados), ", ".join("%s %.0f KB" % t for t in top) or "ninguno",
        len(historial))
    avisos = []
    if portada > UMBRAL_PORTADA_KB:
        avisos.append("la portada pesa más de %d KB" % UMBRAL_PORTADA_KB)
    if grandes:
        avisos.append("JSON demasiado grandes (> %d KB): %s" % (UMBRAL_JSON_KB, ", ".join(grandes)))
    if avisos:
        detalle += " AVISO: " + "; ".join(avisos) + "."
    return resultado("peso_web", "Peso de la web", not avisos, "KB de la portada", portada, detalle)


# ---------------------------------------------------------------- 5. certificado
DIAS_AVISO_CERT = 20


def pedir_certificado(host):
    """Devuelve el certificado del servidor (diccionario de ssl). Aparte para poder simularlo en pruebas."""
    ctx = ssl.create_default_context()
    with socket.create_connection((host, 443), timeout=10) as sock:
        with ctx.wrap_socket(sock, server_hostname=host) as tls:
            return tls.getpeercert()


def motor_certificado_dominio():
    ahora = datetime.now(timezone.utc)
    try:
        cert = pedir_certificado(DOMINIO)
        caduca = datetime.fromtimestamp(ssl.cert_time_to_seconds(cert["notAfter"]), timezone.utc)
        dias = (caduca - ahora).days
        detalle = "El certificado de %s caduca el %s (faltan %d días)." % (DOMINIO, caduca.date().isoformat(), dias)
        ok = dias >= DIAS_AVISO_CERT
        if not ok:
            detalle += " AVISO: quedan menos de %d días." % DIAS_AVISO_CERT
        return resultado("certificado_dominio", "Certificado HTTPS", ok, "días hasta caducar", dias, detalle)
    except Exception as e:  # noqa: BLE001  (sin red, DNS, etc.)
        return resultado("certificado_dominio", "Certificado HTTPS", False, "días hasta caducar", None,
                         "No se pudo comprobar el certificado de %s: %s" % (DOMINIO, str(e)[:120]))


# ---------------------------------------------------------------- principal
# Solo el certificado: enlaces, SEO, JSON-LD y peso ya los vigilan los motores 24, 25, 28, 30 y 40
# del equipo Radar (motores/). Las demás funciones se quedan para pruebas y uso a mano.
MOTORES = [motor_certificado_dominio]


def main():
    resultados = []
    for fn in MOTORES:
        try:
            r = fn()
        except Exception as e:  # noqa: BLE001  (un motor nunca para a los demás)
            r = resultado(fn.__name__.replace("motor_", ""), fn.__name__.replace("motor_", ""), False,
                          "error", None, "El motor falló: %s" % str(e)[:150])
        resultados.append(r)
        print("%s %s: %s -> %s" % ("OK " if r["ok"] else "AVISO", r["id"], r["valor"], r["detalle"][:200]))
    salida = {"generado": datetime.now(timezone.utc).isoformat(timespec="seconds"), "motores": resultados}
    ruta = os.path.join(raiz(), "data", "motores_web.json")
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, "w", encoding="utf-8") as fh:
        json.dump(salida, fh, ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
