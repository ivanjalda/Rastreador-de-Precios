#!/usr/bin/env python3
"""Promozia · «Last day to ship for Christmas» (EE. UU., inglés y español).

Página de temporada con las fechas OFICIALES de USPS y UPS para que un regalo llegue a tiempo,
más un recuadro que la anuncia en /us/, /us/es/ y en las páginas de ofertas de Navidad.
Las fechas salen solo de las fuentes oficiales enlazadas (no se inventa nada); FedEx no publica
aún sus fechas para 2026 en un documento comprobable, así que solo se enlaza su calendario.
El recuadro se esconde solo después del 25 de diciembre del año de los datos.
Uso: python3 scripts/envios_navidad_us.py   (idempotente)
"""
import json
import os
import re
import sys
from html import escape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seo_pages as sp  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ANIO = 2026
COMPROBADO = "2026-12-16"
SLUG = {"en": "us/christmas-shipping-deadlines", "es": "us/es/fechas-limite-envio-navidad"}
USPS_URL = "https://www.usps.com/holiday/holiday-shipping-dates.htm"
UPS_URL = "https://www.ups.com/us/en/support/shipping-support/shipping-services/holiday-shipping-schedule"
FEDEX_URL = "https://www.fedex.com/content/dam/fedex/us-united-states/services/2026_Holiday_Operations_Schedule.pdf"

# (empresa, servicio, fecha ISO o None, llega para, fuente)
FILAS = [
    ("USPS", "Ground Advantage", "2026-12-17", "25", USPS_URL),
    ("USPS", "First-Class Mail", "2026-12-17", "25", USPS_URL),
    ("USPS", "Priority Mail", "2026-12-18", "25", USPS_URL),
    ("USPS", "Priority Mail Express", "2026-12-19", "25", USPS_URL),
    ("UPS", "UPS Ground", None, "24", UPS_URL),
    ("UPS", "UPS 3 Day Select", "2026-12-21", "24", UPS_URL),
    ("UPS", "UPS 2nd Day Air", "2026-12-22", "24", UPS_URL),
    ("UPS", "UPS Next Day Air", "2026-12-23", "24", UPS_URL),
]
MESES_ES = ["", "enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
DIAS_EN = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
DIAS_ES = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]

TX = {
    "en": {
        "title": "Last Day to Ship for Christmas 2026: USPS & UPS Deadlines",
        "h1": "Last day to ship for Christmas 2026",
        "desc": "Official 2026 holiday shipping deadlines from USPS and UPS so your gifts arrive by Christmas, with a live countdown and today's real deals.",
        "lead": "Official dates from USPS and UPS for packages within the lower 48 states. Ship by the date shown and your gift should arrive in time.",
        "th": ("Carrier", "Service", "Ship by", "Arrives by", "Time left"),
        "check": "Check by ZIP code", "dec": "Dec. %s", "left": "%d days left", "today": "Last day: today", "tomorrow": "1 day left", "gone": "Passed",
        "notes": ["USPS dates are for delivery by December 25 within the contiguous U.S.; Alaska, Hawaii and military addresses have earlier dates on the USPS page.",
                  "UPS dates are for delivery on Thursday, December 24. UPS Ground depends on the route: use the UPS time calculator. There is no UPS service on December 25.",
                  "FedEx publishes its holiday schedule here: check the last day for your service before you ship.",
                  "Ordering online? The store's own delivery date at checkout is the one that counts."],
        "src": "Official sources", "checked": "Checked on", "late": "Running late? Today's real holiday deals",
        "late_p": "Some stores offer in-store pickup, so check the store before you buy. Here are today's deals from trusted US stores:",
        "deals": "See today's holiday deals →", "alerts": "🔔 Get free price alerts", "home": "Home", "other": "Ver en español",
        "box": "🎄 Last day to ship for Christmas: USPS Ground Advantage, Thursday Dec. 17 · UPS Next Day Air, Wednesday Dec. 23",
        "box_a": "See all dates →", "privacy": "Privacy",
        "faq": [("What is the last day to ship for Christmas 2026 with USPS?",
                 "USPS recommends Thursday, December 17 for Ground Advantage and First-Class Mail, Friday, December 18 for Priority Mail and Saturday, December 19 for Priority Mail Express (contiguous U.S.)."),
                ("What is the last day to ship with UPS for Christmas Eve?",
                 "For delivery on Thursday, December 24: UPS 3 Day Select by Monday, December 21; UPS 2nd Day Air by Tuesday, December 22; UPS Next Day Air by Wednesday, December 23. UPS Ground depends on the route."),
                ("Does Promozia ship packages?", "No. Promozia only gathers the official dates and real deals; you ship with the carrier and buy from the store.")],
    },
    "es": {
        "title": "Último día para enviar por Navidad 2026 en EE. UU.: USPS y UPS",
        "h1": "Último día para enviar por Navidad 2026 en EE. UU.",
        "desc": "Fechas oficiales de USPS y UPS para que tus regalos lleguen por Navidad en Estados Unidos, con cuenta atrás y las ofertas reales de hoy.",
        "lead": "Fechas oficiales de USPS y UPS para paquetes dentro de los 48 estados contiguos. Si envías antes de la fecha, tu regalo debería llegar a tiempo.",
        "th": ("Empresa", "Servicio", "Envía antes del", "Llega el", "Queda"),
        "check": "Consulta por código postal", "dec": "%s dic.", "left": "quedan %d días", "today": "Último día: hoy", "tomorrow": "queda 1 día", "gone": "Ya pasó",
        "notes": ["Las fechas de USPS son para entregar antes del 25 de diciembre dentro de los 48 estados contiguos; Alaska, Hawái y las direcciones militares tienen fechas anteriores en la página de USPS.",
                  "Las fechas de UPS son para entregar el jueves 24 de diciembre. UPS Ground depende de la ruta: usa la calculadora de UPS. UPS no trabaja el 25 de diciembre.",
                  "FedEx publica aquí su calendario de fiestas: confirma el último día de tu servicio antes de enviar.",
                  "¿Compras por internet? Manda la fecha de entrega que te da la tienda al pagar."],
        "src": "Fuentes oficiales", "checked": "Comprobado el", "late": "¿Vas tarde? Ofertas reales de Navidad de hoy",
        "late_p": "Algunas tiendas permiten recoger en tienda; confírmalo en la tienda antes de comprar. Estas son las ofertas de hoy de tiendas fiables de EE. UU.:",
        "deals": "Ver las ofertas de Navidad de hoy →", "alerts": "🔔 Alertas de precio gratis", "home": "Inicio", "other": "See in English",
        "box": "🎄 Último día para enviar por Navidad en EE. UU.: USPS Ground Advantage, jueves 17 de dic. · UPS Next Day Air, miércoles 23 de dic.",
        "box_a": "Ver todas las fechas →", "privacy": "Privacidad",
        "faq": [("¿Cuál es el último día para enviar por Navidad 2026 con USPS?",
                 "USPS recomienda el jueves 17 de diciembre para Ground Advantage y First-Class Mail, el viernes 18 para Priority Mail y el sábado 19 para Priority Mail Express (48 estados contiguos)."),
                ("¿Cuál es el último día para enviar con UPS para Nochebuena?",
                 "Para entregar el jueves 24 de diciembre: UPS 3 Day Select antes del lunes 21; UPS 2nd Day Air antes del martes 22; UPS Next Day Air antes del miércoles 23. UPS Ground depende de la ruta."),
                ("¿Promozia envía paquetes?", "No. Promozia solo reúne las fechas oficiales y ofertas reales; envías con la empresa de paquetería y compras en la tienda.")],
    },
}
INI, FIN = "<!--navidad-envios-->", "<!--/navidad-envios-->"


def fecha(iso, lang):
    if not iso:
        return ""
    y, m, d = map(int, iso.split("-"))
    from datetime import date
    wd = date(y, m, d).weekday()
    return ("%s, Dec. %d" % (DIAS_EN[wd], d)) if lang == "en" else ("%s %d de %s" % (DIAS_ES[wd], d, MESES_ES[m]))


def depth_de(slug):
    return "../" * slug.count("/") + "../"


def caja(lang, depth):
    """Recuadro que anuncia la página; se esconde solo pasado el 25 de diciembre."""
    t = TX[lang]
    return (INI + '<p class="note" id="xmas-ship" style="border-color:#c9a227"><b>%s</b> <a href="%s%s/">%s</a></p>'
            '<script>(function(){if(new Date()>new Date("%d-12-26T00:00:00")){var b=document.getElementById("xmas-ship");if(b)b.remove()}})();</script>'
            % (escape(t["box"]), depth, SLUG[lang], escape(t["box_a"]), ANIO) + FIN)


def pagina(lang):
    t = TX[lang]
    slug, pair = SLUG[lang], SLUG["es" if lang == "en" else "en"]
    depth = depth_de(slug)
    url = sp.SITE + slug + "/"
    filas = ""
    for emp, serv, iso, llega, fuente in FILAS:
        cuando = escape(fecha(iso, lang)) if iso else '<a href="https://www.ups.com/ctc" rel="noopener">%s</a>' % t["check"]
        filas += ('<tr><td><b>%s</b></td><td>%s</td><td>%s</td><td>%s</td><td class="left" data-d="%s">%s</td></tr>'
                  % (emp, escape(serv), cuando, t["dec"] % llega, iso or "", "" if iso else "—"))
    notas = "".join("<li>%s</li>" % escape(n) for n in t["notes"])
    notas = notas.replace(escape(t["notes"][2]), '<a href="%s" rel="noopener">%s</a>' % (FEDEX_URL, escape(t["notes"][2])))
    faq = "".join("<details><summary>%s</summary><p>%s</p></details>" % (escape(q), escape(a)) for q, a in t["faq"])
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "name": t["title"], "url": url, "inLanguage": lang + "-US", "description": t["desc"], "dateModified": COMPROBADO,
         "isPartOf": {"@type": "WebSite", "name": "Promozia", "url": sp.SITE}},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in t["faq"]]}]}
    hot = "us/holiday-deals" if lang == "en" else "us/es/ofertas-navidad"
    js = """<script>(function(){var T=%s,h=new Date();h.setHours(0,0,0,0);
document.querySelectorAll('td.left[data-d]').forEach(function(c){var v=c.dataset.d;if(!v)return;var p=v.split('-'),d=new Date(+p[0],+p[1]-1,+p[2]),n=Math.round((d-h)/864e5);
c.textContent=n<0?T.gone:n===0?T.today:n===1?T.tomorrow:T.left.replace('%%d',n);c.style.fontWeight=n>=0&&n<=2?'800':'400';if(n<0)c.style.color='#9a917f'});})();</script>""" % json.dumps(
        {"gone": t["gone"], "today": t["today"], "tomorrow": t["tomorrow"], "left": t["left"]}, ensure_ascii=False)
    return f"""<!DOCTYPE html>
<html lang="{lang}-US">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(t["title"])}</title>
<meta name="description" content="{escape(t["desc"])}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="{lang}-US" href="{url}">
<link rel="alternate" hreflang="{'es' if lang == 'en' else 'en'}-US" href="{sp.SITE}{pair}/">
<meta property="og:type" content="article">
<meta property="og:title" content="{escape(t["title"])}">
<meta property="og:description" content="{escape(t["desc"])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{sp.SITE}assets/og.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#ffffff">
<link rel="icon" href="{depth}assets/logo.png">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")}</script>
<style>{sp.CSS}
.tw{{overflow-x:auto;background:#fff;border:1px solid #ebe3cf;border-radius:14px;margin-top:14px}}
table{{border-collapse:collapse;width:100%}}th,td{{text-align:left;padding:10px 12px;border-bottom:1px solid #f1ead6;font-size:15px}}
th{{background:#fbf5e3;font-size:13px;text-transform:uppercase;letter-spacing:.03em;color:#6f6758}}
.cta{{display:inline-block;margin:6px 10px 6px 0;padding:12px 18px;border-radius:12px;background:linear-gradient(135deg,#e8c25a,#c99a2e);color:#1d1a14;font-weight:700;text-decoration:none}}
.cta.ghost{{background:#fff;border:1px solid #c99a2e}}
@media(max-width:640px){{th:nth-child(4),td:nth-child(4){{display:none}}th,td{{padding:9px 8px;font-size:14px}}}}</style>
</head>
<body>
<div class="wrap">
<header><a href="{depth}"><img src="{depth}assets/logo.png" alt="Promozia"></a><a class="brand" href="{depth}">Promo<i>zia</i></a>
<nav><a href="{depth}?region=us&amp;lang={lang}">{t["home"]}</a><a href="{depth}{pair}/">{t["other"]}</a><a class="cta" href="{depth}?alerts=1&amp;region=us&amp;lang={lang}">{t["alerts"]}</a></nav></header>
<main>
<h1>{escape(t["h1"])}</h1>
<p class="lead">{escape(t["lead"])}</p>
<div class="tw"><table><tr>{"".join("<th>%s</th>" % escape(x) for x in t["th"])}</tr>{filas}</table></div>
<ul class="meta" style="margin-top:12px">{notas}</ul>
<p class="meta">{t["src"]}: <a href="{USPS_URL}" rel="noopener">USPS</a> · <a href="{UPS_URL}" rel="noopener">UPS</a> · <a href="{FEDEX_URL}" rel="noopener">FedEx</a> · {t["checked"]} {COMPROBADO}</p>
<h2>{escape(t["late"])}</h2>
<p>{escape(t["late_p"])}</p>
<p><a class="cta" href="{depth}{hot}/">{escape(t["deals"])}</a><a class="cta ghost" href="{depth}?alerts=1&amp;region=us&amp;lang={lang}">{t["alerts"]}</a></p>
<h2>{"Questions" if lang == "en" else "Preguntas"}</h2>{faq}
</main>
<footer>{sp.aviso_afiliacion(lang)}Promozia · Community16 LLC · Albuquerque, New Mexico, USA · info@promozia.com · <a href="{depth}{'privacy' if lang == 'en' else 'privacidad'}/">{t["privacy"]}</a></footer>
</div>
{js}
<script src="/asistente/asistente.js" defer></script>
</body>
</html>
"""


def poner_caja(ruta, lang, despues_de):
    """Inserta (o rehace) el recuadro en una página ya publicada, tras la primera coincidencia de despues_de."""
    if not os.path.exists(ruta):
        return False
    with open(ruta, encoding="utf-8") as f:
        s = f.read()
    base = re.sub(re.escape(INI) + ".*?" + re.escape(FIN), "", s, flags=re.S)
    m = re.search(despues_de, base, re.S)
    if not m:
        return False
    slug = os.path.relpath(os.path.dirname(ruta), ROOT).replace(os.sep, "/")
    nuevo = base[:m.end()] + "\n" + caja(lang, depth_de(slug)) + base[m.end():]
    if nuevo != s:
        with open(ruta, "w", encoding="utf-8") as f:
            f.write(nuevo)
    return True


def sitemap():
    ruta = os.path.join(ROOT, "sitemap-us.xml")
    if not os.path.exists(ruta):
        return
    with open(ruta, encoding="utf-8") as f:
        s = f.read()
    for lang in ("en", "es"):
        loc = sp.SITE + SLUG[lang] + "/"
        if loc not in s:
            s = s.replace("</urlset>", "  <url><loc>%s</loc><lastmod>%s</lastmod><changefreq>daily</changefreq><priority>0.9</priority></url>\n</urlset>" % (loc, COMPROBADO))
    with open(ruta, "w", encoding="utf-8") as f:
        f.write(s)


def main():
    for lang in ("en", "es"):
        d = os.path.join(ROOT, SLUG[lang])
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as f:
            f.write(pagina(lang))
    hechos = [
        poner_caja(os.path.join(ROOT, "us", "index.html"), "en", r"Get free price alerts</a></p>"),
        poner_caja(os.path.join(ROOT, "us", "es", "index.html"), "es", r"Alertas de precio gratis</a></p>"),
        poner_caja(os.path.join(ROOT, "us", "holiday-deals", "index.html"), "en", r'<p class="meta" id="upd">.*?</p>'),
        poner_caja(os.path.join(ROOT, "us", "es", "ofertas-navidad", "index.html"), "es", r'<p class="meta" id="upd">.*?</p>'),
    ]
    sitemap()
    print("Páginas de envíos de Navidad listas; recuadros puestos:", sum(hechos), "de", len(hechos))


if __name__ == "__main__":
    main()
