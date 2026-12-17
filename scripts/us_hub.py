#!/usr/bin/env python3
"""Portadas de EE. UU. (/us/ en inglés y /us/es/ en español): reúnen todas las páginas de
búsqueda de EE. UU. con su descripción y llevan al alta gratis. Usa la lista PAGES de
seo_pages.py, así que una página nueva aparece aquí sola. Solo lee; no inventa nada."""
import json
import os
import sys
from html import escape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seo_pages as sp  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TXT = {
    "en": {"title": "Promozia USA: Real Deals, Coupons and Free Samples Today", "h1": "Best real deals in the USA today",
           "lead": "Real prices from 64 trusted US stores, checked every day. Promozia doesn't sell anything: you buy directly from the store.",
           "cta": "Open Promozia (free)", "alerts": "Get free price alerts", "other": "En español", "home": "Home",
           "desc": "Real deals, coupon codes and free samples from trusted US stores, checked every day.",
           "sec_s": "Deals by store", "sec_t": "Coupons, freebies and seasons", "privacy": "Privacy",
           "hot": "Today's deals", "all_hot": "See all holiday deals →", "hot_slug": "us/holiday-deals"},
    "es": {"title": "Promozia EE. UU.: ofertas reales, cupones y muestras gratis hoy", "h1": "Las mejores ofertas reales de EE. UU. hoy",
           "lead": "Precios reales de 64 tiendas fiables de EE. UU., revisados cada día. Promozia no vende nada: compras directamente en la tienda.",
           "cta": "Abrir Promozia (gratis)", "alerts": "Alertas de precio gratis", "other": "In English", "home": "Inicio",
           "desc": "Ofertas reales, cupones y muestras gratis de tiendas fiables de EE. UU., revisadas cada día.",
           "sec_s": "Ofertas por tienda", "sec_t": "Cupones, gratis y temporadas", "privacy": "Privacidad",
           "hot": "Ofertas de hoy", "all_hot": "Ver todas las ofertas de Navidad →", "hot_slug": "us/es/ofertas-navidad"},
}


def build(lang):
    t = TXT[lang]
    slug = "us/" if lang == "en" else "us/es/"
    pair = "us/es/" if lang == "en" else "us/"
    depth = "../" if lang == "en" else "../../"
    pages = [p for p in sp.PAGES if p[1] == lang and sp.region_of(p[0]) == "us"]  # solo EE. UU.
    stores = [p for p in pages if p[3]]
    other = [p for p in pages if not p[3]]

    def li(p):
        href = depth + p[0] + "/"
        return f'<li><a href="{escape(href)}"><b>{escape(p[5])}</b></a><br><span class="meta">{escape(p[6])}</span></li>'
    st = sp.T[lang]
    offers = sp.load("offers.json", "offers")
    hot, _ = sp.select("hot", None, offers, [], [])
    hot = hot[:6]
    hot_html = ""
    if hot:  # solo ofertas reales del día; si no hay, no se enseña el bloque
        today = sp.datetime.now(sp.timezone.utc).date().isoformat()
        hot_html = (f'<h2>{escape(t["hot"])}</h2><p class="meta" id="upd">{st["updated"]}: {today} · Promozia</p>'
                    f'<div class="grid" id="live" data-kind="hot" data-store="" data-lang="{lang}" data-max="6">'
                    + "".join(sp.card("offers", x, st) for x in hot)
                    + f'</div><p><a href="{depth}{t["hot_slug"]}/">{escape(t["all_hot"])}</a></p>')
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": t["title"], "url": sp.SITE + slug,
          "inLanguage": lang, "hasPart": [{"@type": "WebPage", "name": p[5], "url": sp.SITE + p[0] + "/"} for p in pages]}
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(t["title"])}</title>
<meta name="description" content="{escape(t["desc"])}">
<link rel="canonical" href="{sp.SITE}{slug}">
<link rel="alternate" hreflang="{lang}" href="{sp.SITE}{slug}">
<link rel="alternate" hreflang="{'es' if lang == 'en' else 'en'}" href="{sp.SITE}{pair}">
<meta property="og:title" content="{escape(t["title"])}">
<meta property="og:description" content="{escape(t["desc"])}">
<meta property="og:image" content="{sp.SITE}assets/og.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#ffffff">
<link rel="icon" href="{depth}assets/logo.png">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>{sp.CSS}
ul.hub{{list-style:none;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:14px}}
ul.hub li{{background:#fff;border:1px solid #eadfbf;border-radius:14px;padding:14px 16px}}
.cta{{display:inline-block;margin:6px 10px 6px 0;padding:12px 18px;border-radius:12px;background:linear-gradient(135deg,#e8c25a,#c99a2e);color:#1d1a14;font-weight:700;text-decoration:none}}
.cta.ghost{{background:#fff;border:1px solid #c99a2e}}</style>
</head>
<body>
<div class="wrap">
<header><a href="{depth}"><img src="{depth}assets/logo.png" alt="Promozia"></a><a class="brand" href="{depth}">Promo<i>zia</i></a>
<nav><a href="{depth}">{t["home"]}</a><a href="{depth}{pair}">{t["other"]}</a></nav></header>
<main>
<h1>{escape(t["h1"])}</h1>
<p>{escape(t["lead"])}</p>
<p><a class="cta" href="{depth}?region=us&amp;lang={lang}">{escape(t["cta"])}</a><a class="cta ghost" href="{depth}?alerts=1&amp;region=us&amp;lang={lang}">🔔 {escape(t["alerts"])}</a></p>
{hot_html}
<h2>{escape(t["sec_s"])}</h2>
<ul class="hub">{"".join(li(p) for p in stores)}</ul>
<h2>{escape(t["sec_t"])}</h2>
<ul class="hub">{"".join(li(p) for p in other)}</ul>
</main>
<footer>{sp.aviso_afiliacion(lang)}Promozia · Community16 LLC · Albuquerque, New Mexico, USA · info@promozia.com · <a href="{depth}{'privacy' if lang == 'en' else 'privacidad'}/">{t["privacy"]}</a></footer>
</div>
{sp.LIVE_JS if hot else ""}
<script src="/asistente/asistente.js" defer></script>
</body>
</html>
"""


def main():
    for lang, slug in (("en", "us"), ("es", "us/es")):
        os.makedirs(os.path.join(ROOT, slug), exist_ok=True)
        with open(os.path.join(ROOT, slug, "index.html"), "w", encoding="utf-8") as f:
            f.write(build(lang))
    print("Portadas de EE. UU. listas: /us/ y /us/es/")
    try:  # temporada: «Last day to ship for Christmas» (se esconde sola pasado el 25/12)
        import envios_navidad_us
        envios_navidad_us.main()
    except Exception as ex:  # noqa: BLE001
        print("envios_navidad_us:", ex)


if __name__ == "__main__":
    main()
