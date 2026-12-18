#!/usr/bin/env python3
"""
Promozia - PÁGINAS DE BÚSQUEDA PARA EE. UU. (inglés y español) Y PARA ESPAÑA.

Crea páginas pensadas para lo que la gente busca en Google y Bing en EE. UU.
("amazon deals today", "coupon codes", "free samples by mail", "ofertas de Walmart"...),
con las ofertas, cupones y muestras REALES del día (data/offers.json, coupons.json, free.json).

- Cada página trae una foto fija de las ofertas (para Google) y además se refresca sola
  en el navegador con los datos del día, así nunca se queda vieja.
- Las páginas cuyo slug empieza por "es/" son de España (region "es", euros, es-ES); el resto, de EE. UU.
- Escribe sitemap-us.xml (apuntado en robots.txt; lleva también las páginas de España de esta lista).
- Solo librería estándar. No inventa nada: si no hay ofertas de una tienda, lo dice.
"""

import json
import os
import re
from datetime import datetime, timezone
from html import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
SITE = os.environ.get("SITE_URL", "https://promozia.com/").rstrip("/") + "/"
MAX = 30


def aviso_afiliacion(lang):
    """Aviso de afiliación visible (FTC y programas de afiliados). La frase de Amazon
    solo aparece cuando hay una etiqueta real de Amazon en data/affiliate.json."""
    try:
        with open(os.path.join(DATA, "affiliate.json"), encoding="utf-8") as fh:
            tags = json.load(fh)
    except Exception:
        tags = {}
    amazon = any(str(tags.get(k) or "").strip() for k in ("amazon_es", "amazon_us"))
    if lang == "es":
        txt = ("Aviso de afiliación: Promozia no vende productos; compras en cada tienda. Algunos enlaces a tiendas "
               "pueden ser de afiliación, así que Promozia puede recibir una comisión sin coste extra para ti. "
               "No cambia el precio que pagas.")
        if amazon:
            txt += " Como afiliado de Amazon, Promozia obtiene ingresos por las compras adscritas que cumplen los requisitos aplicables."
    else:
        txt = ("Affiliate disclosure: Promozia does not sell products; you buy from each store. Some store links "
               "may be affiliate links, so Promozia may earn a commission at no extra cost to you. "
               "It does not change the price you pay.")
        if amazon:
            txt += " As an Amazon Associate, Promozia earns from qualifying purchases."
    return '<p class="afil">%s</p>' % escape(txt)

# slug, idioma, tipo, filtro (tienda), título, h1, descripción, slug del par en el otro idioma
PAGES = [
    ("us/amazon-deals-today", "en", "offers", "amazon", "Amazon Deals Today: Real Discounts, Updated Daily",
     "Amazon deals today", "The best real Amazon deals today, checked every day and voted by deal communities. Only real prices, no fake discounts.", "us/es/ofertas-amazon-hoy"),
    ("us/walmart-deals-today", "en", "offers", "walmart", "Walmart Deals Today: Real Discounts Updated Daily",
     "Walmart deals today", "Today's best real Walmart deals and rollbacks, checked every day. Only real prices from a trusted store.", "us/es/ofertas-walmart-hoy"),
    ("us/target-deals-today", "en", "offers", "target", "Target Deals Today: Real Discounts Updated Daily",
     "Target deals today", "Today's best real Target deals, checked every day. Only real prices from a trusted store.", "us/es/ofertas-target-hoy"),
    ("us/macys-deals-today", "en", "offers", "macys", "Macy's Deals Today: Real Discounts Updated Daily",
     "Macy's deals today", "Today's best real Macy's deals on clothing, shoes and home, checked every day.", "us/es/ofertas-macys-hoy"),
    ("us/kohls-deals-today", "en", "offers", "kohls", "Kohl's Deals Today: Real Discounts Updated Daily",
     "Kohl's deals today", "Today's best real Kohl's deals, checked every day.", None),
    ("us/best-buy-deals-today", "en", "offers", "bestbuy", "Best Buy Deals Today: Real Tech Discounts Updated Daily",
     "Best Buy deals today", "Today's best real Best Buy tech deals, checked every day.", None),
    ("us/coupon-codes-today", "en", "coupons", None, "Coupon Codes Today: Working Promo Codes From Trusted Stores",
     "Coupon codes today", "Today's coupon and promo codes from trusted US stores like Amazon, Macy's, Target and Nike, shared by deal communities and checked every day.", "us/es/cupones-de-descuento"),
    ("us/free-samples-by-mail", "en", "free", None, "Free Samples by Mail: Real Freebies Updated Every Day",
     "Free samples by mail", "Real free samples and freebies brands give away in the US, with the link to request each one. Updated every day.", "us/es/muestras-gratis-por-correo"),
    ("us/holiday-deals", "en", "hot", None, "Best Holiday Deals Today in the USA: Real Prices From Trusted Stores",
     "Best holiday deals today", "The hottest real holiday deals in the US today from Amazon, Walmart, Target and more, ranked by deal communities.", "us/es/ofertas-navidad"),
    ("us/es/ofertas-amazon-hoy", "es", "offers", "amazon", "Ofertas de Amazon hoy en EE. UU.: descuentos reales cada día",
     "Ofertas de Amazon hoy en EE. UU.", "Las mejores ofertas reales de Amazon en Estados Unidos hoy, revisadas cada día. Solo precios reales, sin rebajas falsas.", "us/amazon-deals-today"),
    ("us/es/ofertas-walmart-hoy", "es", "offers", "walmart", "Ofertas de Walmart hoy: descuentos reales en EE. UU.",
     "Ofertas de Walmart hoy", "Las mejores ofertas reales de Walmart hoy en Estados Unidos, revisadas cada día.", "us/walmart-deals-today"),
    ("us/es/cupones-de-descuento", "es", "coupons", None, "Cupones de descuento en EE. UU. hoy: códigos de tiendas fiables",
     "Cupones de descuento en EE. UU.", "Cupones y códigos de descuento de hoy en tiendas fiables de Estados Unidos como Amazon, Macy's, Target o Nike, revisados cada día.", "us/coupon-codes-today"),
    ("us/es/muestras-gratis-por-correo", "es", "free", None, "Muestras gratis por correo en EE. UU.: regalos reales de marcas",
     "Muestras gratis por correo en EE. UU.", "Muestras gratis reales que regalan las marcas en Estados Unidos, con el enlace para pedir cada una. Se actualiza cada día.", "us/free-samples-by-mail"),
    ("us/es/ofertas-navidad", "es", "hot", None, "Mejores ofertas de Navidad en EE. UU. hoy: precios reales",
     "Mejores ofertas de Navidad en EE. UU.", "Las ofertas reales más votadas hoy en Estados Unidos en Amazon, Walmart, Target y más tiendas fiables.", "us/holiday-deals"),
    ("us/lowes-deals-today", "en", "offers", "lowes", "Lowe's Deals Today: Real Home Discounts Updated Daily",
     "Lowe's deals today", "Today's best real Lowe's deals on tools, home and garden, checked every day.", None),
    ("us/walgreens-deals-today", "en", "offers", "walgreens", "Walgreens Deals Today: Real Discounts Updated Daily",
     "Walgreens deals today", "Today's best real Walgreens deals on beauty, health and household, checked every day.", None),
    ("us/ulta-deals-today", "en", "offers", "ulta", "Ulta Beauty Deals Today: Real Discounts Updated Daily",
     "Ulta Beauty deals today", "Today's best real Ulta Beauty deals, checked every day.", None),
    ("us/nike-deals-today", "en", "offers", "nike", "Nike Deals Today: Real Discounts Updated Daily",
     "Nike deals today", "Today's best real Nike deals on sneakers and apparel, checked every day.", None),
    ("us/es/ofertas-target-hoy", "es", "offers", "target", "Ofertas de Target hoy en EE. UU.: descuentos reales",
     "Ofertas de Target hoy", "Las mejores ofertas reales de Target hoy en Estados Unidos, revisadas cada día.", "us/target-deals-today"),
    ("us/es/ofertas-macys-hoy", "es", "offers", "macys", "Ofertas de Macy's hoy en EE. UU.: descuentos reales",
     "Ofertas de Macy's hoy", "Las mejores ofertas reales de Macy's hoy en ropa, calzado y hogar, revisadas cada día.", "us/macys-deals-today"),
    ("us/after-christmas-deals", "en", "hot", None, "After-Christmas Deals in the USA: Today's Real Prices From Trusted Stores",
     "After-Christmas deals in the USA", "The hottest real deals in the US right now from Amazon, Walmart, Target and more, ready for the after-Christmas sales. Updated every day.", "us/es/ofertas-despues-de-navidad"),
    ("us/es/ofertas-despues-de-navidad", "es", "hot", None, "Ofertas después de Navidad en EE. UU.: precios reales de hoy",
     "Ofertas después de Navidad en EE. UU.", "Las ofertas reales más votadas hoy en Estados Unidos en Amazon, Walmart, Target y más tiendas fiables, listas para las rebajas de después de Navidad.", "us/after-christmas-deals"),
    # España (region "es"): ofertas reales del día de tiendas españolas, en euros
    ("es/rebajas-de-enero", "es", "hot", None, "Rebajas de enero 2027: ofertas reales de hoy en España",
     "Rebajas de enero 2027 en España", "Las ofertas reales más votadas hoy en España en Amazon, El Corte Inglés, MediaMarkt, PcComponentes, Zalando y más tiendas fiables. Precios reales, sin rebajas falsas. Se actualiza cada día.", None),
    ("es/regalos-de-reyes", "es", "hot", None, "Ofertas para regalos de Reyes 2027: precios reales de hoy en España",
     "Ofertas para regalos de Reyes 2027", "Las ofertas reales más votadas hoy en España para tus regalos de Reyes, en Amazon, El Corte Inglés, MediaMarkt, PcComponentes y más tiendas fiables. Precios reales, sin rebajas falsas. Se actualiza cada día.", None),
    # España: páginas por tienda (las 10 con más ofertas reales hoy), cupones y muestras gratis
    ("es/tiendas/ofertas-amazon-espana-hoy", "es", "offers", "amazon", "Ofertas de Amazon hoy en España: precios reales",
     "Ofertas de Amazon hoy", "Descubre las mejores ofertas reales de Amazon España hoy, de tecnología, hogar, belleza y más, revisadas cada 3 horas en Promozia. Compras directamente en la tienda.", None),
    ("es/tiendas/ofertas-mediamarkt-hoy", "es", "offers", "mediamarkt", "Ofertas de MediaMarkt hoy en España: precios reales",
     "Ofertas de MediaMarkt hoy", "Descubre las mejores ofertas reales de MediaMarkt hoy en tecnología, electrodomésticos y gaming, revisadas cada 3 horas en Promozia. Compras directamente en la tienda.", None),
    ("es/tiendas/ofertas-pccomponentes-hoy", "es", "offers", "pccomponentes", "Ofertas de PcComponentes hoy: precios reales",
     "Ofertas de PcComponentes hoy", "Descubre las mejores ofertas reales de PcComponentes hoy en ordenadores, componentes y móviles, revisadas cada 3 horas en Promozia. Compras directamente en la tienda.", None),
    ("es/tiendas/ofertas-carrefour-hoy", "es", "offers", "carrefour", "Ofertas de Carrefour hoy en España: precios reales",
     "Ofertas de Carrefour hoy", "Descubre las mejores ofertas reales de Carrefour hoy en supermercado, hogar y tecnología, revisadas cada 3 horas en Promozia. Compras directamente en la tienda.", None),
    ("es/tiendas/ofertas-fnac-hoy", "es", "offers", "fnac", "Ofertas de Fnac hoy en España: precios reales",
     "Ofertas de Fnac hoy", "Descubre las mejores ofertas reales de Fnac hoy en tecnología, libros, música y videojuegos, revisadas cada 3 horas en Promozia. Compras directamente en la tienda.", None),
    ("es/tiendas/ofertas-el-corte-ingles-hoy", "es", "offers", "elcorteingles", "Ofertas de El Corte Inglés hoy: precios reales",
     "Ofertas de El Corte Inglés hoy", "Descubre las mejores ofertas reales de El Corte Inglés hoy en moda, tecnología, hogar y belleza, revisadas cada 3 horas en Promozia. Compras directamente en la tienda.", None),
    ("es/tiendas/ofertas-zalando-hoy", "es", "offers", "zalando", "Ofertas de Zalando hoy en España: precios reales",
     "Ofertas de Zalando hoy", "Descubre las mejores ofertas reales de Zalando hoy en ropa, zapatillas y accesorios, revisadas cada 3 horas en Promozia. Compras directamente en la tienda.", None),
    ("es/tiendas/ofertas-miravia-hoy", "es", "offers", "miravia", "Ofertas de Miravia hoy en España: precios reales",
     "Ofertas de Miravia hoy", "Descubre las mejores ofertas reales de Miravia hoy en belleza, hogar y tecnología, revisadas cada 3 horas en Promozia. Compras directamente en la tienda.", None),
    ("es/tiendas/ofertas-game-hoy", "es", "offers", "game", "Ofertas de GAME hoy en España: precios reales",
     "Ofertas de GAME hoy", "Descubre las mejores ofertas reales de GAME hoy en videojuegos, consolas y accesorios, revisadas cada 3 horas en Promozia. Compras directamente en la tienda.", None),
    ("es/tiendas/ofertas-steam-hoy", "es", "offers", "steam", "Ofertas de Steam hoy: juegos de PC a precio real",
     "Ofertas de Steam hoy", "Descubre las mejores ofertas reales de juegos de Steam hoy para jugadores en España, revisadas cada 3 horas en Promozia. Compras directamente en la tienda.", None),
    ("es/tiendas/cupones-descuento-hoy", "es", "coupons", None, "Cupones de descuento hoy en España: códigos fiables",
     "Cupones de descuento hoy en España", "Cupones y códigos de descuento vivos de tiendas fiables de España, revisados cada 3 horas en Promozia. Compras directamente en la tienda.", None),
    ("es/tiendas/muestras-gratis-espana", "es", "free", None, "Muestras gratis en España: regalos reales de marcas",
     "Muestras gratis en España hoy", "Muestras gratis y regalos reales de marcas en España, revisados cada 3 horas en Promozia. Sin trucos: cada una enlaza a su fuente.", None),
]


def region_of(slug):
    """Región de una página: "es" (España) si el slug empieza por "es/"; si no, "us"."""
    return "es" if slug.startswith("es/") else "us"

# Texto de temporada por página: aviso que cambia solo según la fecha del visitante (sin inventar datos)
# y una pregunta propia. Navidad = 25/12; el aviso «ya están» se muestra del 26/12 al 10/01.
SEASON = {
    # Rebajas de enero en España: aviso de diciembre, «ya es temporada» en enero y febrero (modo "rebajas")
    "es/rebajas-de-enero": {
        "mode": "rebajas",
        "txt": {"before": "Las rebajas de enero están cerca: guarda esta página y activa una alerta gratis. Aquí verás cada día las ofertas reales de tiendas fiables de España.",
                "on": "Ya es temporada de rebajas de enero. Estas son las ofertas reales de hoy en España, tomadas de tiendas fiables y comunidades de chollos.",
                "off": "Ofertas reales de hoy en tiendas fiables de España, listas para cualquier temporada de rebajas."},
        "faq": ("¿Cuándo empiezan las rebajas de enero?", "Cada tienda fija sus fechas y algunas adelantan ofertas por internet. Promozia no promete ninguna rebaja: la lista solo muestra ofertas reales de hoy, y el precio válido es el de la tienda al pagar."),
    },
    # Reyes en España (6 de enero): cuenta atrás del 1/12 al 5/01; el 6/01 «hoy es el día»; después, texto neutro (modo "reyes")
    "es/regalos-de-reyes": {
        "mode": "reyes",
        "txt": {"before": "Faltan %d días para Reyes (6 de enero). Mira el plazo de entrega de cada tienda antes de comprar: aquí tienes las ofertas reales de hoy en tiendas fiables de España.",
                "on": "Hoy es el día de Reyes. Si buscas un regalo para más tarde, estas son las ofertas reales de hoy en España.",
                "off": "Ofertas reales de hoy en tiendas fiables de España, para cualquier regalo."},
        "faq": ("¿Llegará mi regalo antes de Reyes?", "Depende de cada tienda y de cada producto. Promozia no vende ni envía nada: comprueba siempre la fecha de entrega que muestra la tienda antes de pagar. El precio válido es el de la tienda al pagar."),
    },
    "us/after-christmas-deals": {
        "txt": {"before": "Christmas is in %d days. Stores often cut prices right after Dec. 25: bookmark this page and get a free alert, and the real deals below will already be here.",
                "on": "After-Christmas season is on. These are today's real deals, taken from trusted stores and deal communities.",
                "off": "Today's real deals from trusted US stores, ready for any sale season."},
        "faq": ("When do the after-Christmas sales start?", "Each store sets its own dates and many start right after Christmas Day. Promozia does not promise any sale: the list shows only real deals found today, and the valid price is the store's at checkout."),
    },
    "us/es/ofertas-despues-de-navidad": {
        "txt": {"before": "Faltan %d días para Navidad. Las tiendas suelen bajar precios justo después del 25 de diciembre: guarda esta página y activa una alerta gratis, y las ofertas reales de abajo ya estarán aquí.",
                "on": "Ya están aquí las ofertas de después de Navidad. Estas son las ofertas reales de hoy, tomadas de tiendas fiables y comunidades de chollos.",
                "off": "Ofertas reales de hoy de tiendas fiables de EE. UU., listas para cualquier temporada de rebajas."},
        "faq": ("¿Cuándo empiezan las rebajas de después de Navidad?", "Cada tienda fija sus fechas y muchas empiezan justo después del día de Navidad. Promozia no promete ninguna rebaja: la lista solo muestra ofertas reales de hoy, y el precio válido es el de la tienda al pagar."),
    },
}

T = {
    "en": {"home": "Home", "coupons": "Coupons", "free": "Free samples", "alerts": "🔔 Get free alerts", "see": "See deal",
           "get": "How to get it", "use": "Use coupon", "copy": "Copy code", "none": "There are no live deals from this store right now. Here are today's best deals from other trusted stores:",
           "updated": "Updated", "via": "via", "at": "at", "faq": "Questions",
           "faqs": [("Are these deals real?", "Yes. Every deal comes from a public deal community with its source link, and we only keep deals from big trusted stores. Prices can change at any time: the valid price is the store's at checkout."),
                    ("How often is this page updated?", "Every day, automatically, and the list refreshes when you open the page."),
                    ("Does Promozia sell products?", "No. Promozia finds the best real price and takes you to the store. You buy directly from the store, with its payment, shipping and returns."),
                    ("Is Promozia free?", "Yes. Deals, coupons and free samples are free. Premium (coming soon) adds unlimited instant alerts in Telegram.")],
           "brand": "Promozia · The best real price, coupons and free samples", "lang_other": "Ver en español"},
    "es": {"home": "Inicio", "coupons": "Cupones", "free": "Muestras gratis", "alerts": "🔔 Alertas gratis", "see": "Ver oferta",
           "get": "Cómo conseguirla", "use": "Usar cupón", "copy": "Copiar código", "none": "Ahora mismo no hay ofertas vivas de esta tienda. Estas son las mejores de hoy en otras tiendas fiables:",
           "updated": "Actualizado", "via": "vía", "at": "en", "faq": "Preguntas",
           "faqs": [("¿Son ofertas reales?", "Sí. Cada oferta sale de una comunidad pública de chollos con su enlace, y solo dejamos las de grandes tiendas fiables. Los precios pueden cambiar: el válido es el de la tienda al pagar."),
                    ("¿Cada cuánto se actualiza?", "Cada día, de forma automática, y la lista se refresca al abrir la página."),
                    ("¿Promozia vende productos?", "No. Promozia encuentra el mejor precio real y te lleva a la tienda. Compras directamente en la tienda, con su pago, envío y devolución."),
                    ("¿Promozia es gratis?", "Sí. Ofertas, cupones y muestras gratis son gratis. Premium (muy pronto) añade alertas ilimitadas y al instante en Telegram.")],
           "brand": "Promozia · El mejor precio real, cupones y muestras gratis", "lang_other": "See in English"},
}

CSS = """*{box-sizing:border-box}body{margin:0;background:#fbfaf6;color:#1d1a14;font:16px/1.55 system-ui,-apple-system,Segoe UI,Roboto,sans-serif}
a{color:#b8901a}.wrap{width:100%;padding:0 clamp(14px,3vw,48px)}
header{display:flex;align-items:center;gap:12px;padding:12px 0;border-bottom:1px solid #ebe3cf;flex-wrap:wrap}
header img{width:40px;height:40px;border-radius:10px}.brand{font-size:21px;font-weight:800;color:#1d1a14;text-decoration:none}.brand i{font-style:normal;color:#b8901a}
nav{display:flex;gap:8px;flex-wrap:wrap;margin-left:auto}nav a{padding:7px 13px;border:1px solid #ebe3cf;border-radius:999px;text-decoration:none;color:#6f6758;font-size:14px;background:#fff}
nav a.cta{background:linear-gradient(135deg,#e6c55a,#c9a227);color:#1d1a14;border-color:#c9a227;font-weight:800}
h1{font-size:clamp(28px,4vw,46px);margin:26px 0 8px;line-height:1.1}.lead{color:#6f6758;max-width:900px;font-size:17px}
.meta{color:#6f6758;font-size:13px}h2{margin:30px 0 12px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:14px;margin-top:16px}
.card{background:#fff;border:1px solid #ebe3cf;border-radius:16px;padding:14px;display:flex;flex-direction:column;gap:7px;box-shadow:0 6px 22px rgba(60,45,10,.06)}
.card img{width:100%;aspect-ratio:16/11;object-fit:contain;background:#fff;border-radius:10px}
.card h3{margin:0;font-size:15px;line-height:1.3}.price{font-size:22px;font-weight:800}.tag{align-self:flex-start;font-size:12px;font-weight:700;padding:2px 9px;border-radius:999px;background:#f4ecd2;color:#8a6a10}
.btn{margin-top:auto;display:block;text-align:center;padding:10px;border-radius:10px;background:linear-gradient(135deg,#e6c55a,#c9a227);color:#1d1a14;font-weight:800;text-decoration:none}
.code{font-family:monospace;border:1px dashed #c9a227;border-radius:8px;padding:6px 10px;background:#fffaf0;cursor:pointer;align-self:flex-start}
.note{background:#fff;border:1px solid #ebe3cf;border-radius:14px;padding:14px;margin-top:16px}
details{background:#fff;border:1px solid #ebe3cf;border-radius:12px;padding:12px 14px;margin:8px 0}summary{font-weight:700;cursor:pointer}
.related{display:flex;flex-wrap:wrap;gap:8px}.related a{padding:7px 12px;border:1px solid #ebe3cf;border-radius:999px;background:#fff;text-decoration:none;font-size:14px}
footer{margin:40px 0 24px;padding-top:16px;border-top:1px solid #ebe3cf;color:#6f6758;font-size:13px}footer .afil{margin:0 0 8px}"""


def load(name, key):
    try:
        with open(os.path.join(DATA, name), encoding="utf-8") as fh:
            return json.load(fh).get(key, [])
    except Exception:  # noqa: BLE001
        return []


def money(v, cur):
    if v is None:
        return ""
    return ("$%.2f" % v) if cur == "USD" else ("%.2f €" % v).replace(".", ",")


def select(kind, store, offers, coupons, free, region="us"):
    us = lambda L: [x for x in L if x.get("region") == region]  # noqa: E731
    if kind == "offers":
        own = [o for o in us(offers) if o.get("store_id") == store]
        if own:
            return own[:MAX], False
        return sorted(us(offers), key=lambda o: -(o.get("temp") or 0))[:12], True
    if kind == "hot":
        return sorted(us(offers), key=lambda o: -(o.get("temp") or 0))[:MAX], False
    if kind == "coupons":
        return us(coupons)[:MAX], False
    return [x for x in us(free) if x.get("kind") == "muestras"][:MAX], False


def card(kind, x, t):
    if kind == "coupons":
        code = ('<span class="code" title="%s">%s</span>' % (t["copy"], escape(x["code"]))) if x.get("code") else ""
        return ('<article class="card"><span class="tag">%s</span><h3>%s</h3>%s<span class="meta">%s</span>'
                '<a class="btn" href="%s" target="_blank" rel="nofollow sponsored noopener">%s →</a></article>'
                % (escape(x.get("store", "")), escape(x.get("title", "")), code, escape(x.get("source", "")), escape(x.get("url", "#")), t["use"]))
    if kind == "free":
        return ('<article class="card"><span class="tag">🎁</span><h3>%s</h3><span class="meta">%s</span>'
                '<a class="btn" href="%s" target="_blank" rel="nofollow noopener">%s →</a></article>'
                % (escape(x.get("title", "")), escape(x.get("source", "")), escape(x.get("url", "#")), t["get"]))
    img = ('<img src="%s" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.remove()">' % escape(x["image"])) if x.get("image") else ""
    return ('<article class="card">%s<span class="tag">%s</span><h3>%s</h3><div class="price">%s</div>'
            '<span class="meta">%s %s · %s %s</span><a class="btn" href="%s" target="_blank" rel="nofollow sponsored noopener">%s →</a></article>'
            % (img, escape(x.get("store", "")), escape(x.get("title", "")), money(x.get("price"), x.get("currency")),
               t["at"], escape(x.get("store", "")), t["via"], escape(x.get("source", "")), escape(x.get("url", "#")), t["see"]))


# Refresco en el navegador con los datos del día (misma lógica que la foto fija)
LIVE_JS = r"""<script>
(function(){var g=document.getElementById('live');if(!g)return;var K=g.dataset.kind,S=g.dataset.store,L=g.dataset.lang;
var T=L==='es'?{see:'Ver oferta',get:'Cómo conseguirla',use:'Usar cupón',at:'en',via:'vía'}:{see:'See deal',get:'How to get it',use:'Use coupon',at:'at',via:'via'};
function e(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function m(v,c){return v==null?'':(c==='USD'?'$'+v.toFixed(2):v.toFixed(2).replace('.',',')+' €')}
var f=K==='coupons'?'coupons.json':K==='free'?'free.json':'offers.json';
fetch('/data/'+f+'?v='+Date.now()).then(function(r){return r.json()}).then(function(d){var R=g.dataset.region||'us';var a=(d.offers||d.items||[]).filter(function(x){return x.region===R});
if(K==='offers'){var o=a.filter(function(x){return x.store_id===S});if(!o.length)return;a=o}
if(K==='hot')a.sort(function(x,y){return(y.temp||0)-(x.temp||0)});if(K==='free')a=a.filter(function(x){return x.kind==='muestras'});
a=a.slice(0,+g.dataset.max||30);if(!a.length)return;var u=document.getElementById('upd'),dt=String(d.generated||'').slice(0,10);if(u&&dt)u.textContent=(L==='es'?'Actualizado':'Updated')+': '+dt+' · Promozia';g.innerHTML=a.map(function(x){
if(K==='coupons')return '<article class="card"><span class="tag">'+e(x.store)+'</span><h3>'+e(x.title)+'</h3>'+(x.code?'<span class="code">'+e(x.code)+'</span>':'')+'<span class="meta">'+e(x.source)+'</span><a class="btn" href="'+e(x.url)+'" target="_blank" rel="nofollow sponsored noopener">'+T.use+' →</a></article>';
if(K==='free')return '<article class="card"><span class="tag">🎁</span><h3>'+e(x.title)+'</h3><span class="meta">'+e(x.source)+'</span><a class="btn" href="'+e(x.url)+'" target="_blank" rel="nofollow noopener">'+T.get+' →</a></article>';
return '<article class="card">'+(x.image?'<img src="'+e(x.image)+'" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.remove()">':'')+'<span class="tag">'+e(x.store)+'</span><h3>'+e(x.title)+'</h3><div class="price">'+m(x.price,x.currency)+'</div><span class="meta">'+T.at+' '+e(x.store)+' · '+T.via+' '+e(x.source)+'</span><a class="btn" href="'+e(x.url)+'" target="_blank" rel="nofollow sponsored noopener">'+T.see+' →</a></article>'}).join('')}).catch(function(){});
document.addEventListener('click',function(ev){var c=ev.target.closest('.code');if(c&&navigator.clipboard){navigator.clipboard.writeText(c.textContent);c.textContent='✓ '+c.textContent}});
})();
</script>"""


def page(p, offers, coupons, free, today):
    slug, lang, kind, store, title, h1, desc, pair = p
    t = T[lang]
    region = region_of(slug)
    loc = "es-ES" if region == "es" else lang + "-US"
    items, fallback = select(kind, store, offers, coupons, free, region)
    url = SITE + slug + "/"
    depth = "../" * slug.count("/") + "../"
    cards = "".join(card("offers" if kind in ("offers", "hot") else kind, x, t) for x in items)
    note = '<p class="note">%s</p>' % t["none"] if fallback else ""
    related = [q for q in PAGES if q[1] == lang and q[0] != slug and region_of(q[0]) == region]
    rel = "".join('<a href="%s%s/">%s</a>' % (depth, escape(q[0]), escape(q[5])) for q in related)
    alt = ('<link rel="alternate" hreflang="%s" href="%s">\n<link rel="alternate" hreflang="%s" href="%s%s/">\n'
           % (lang + "-US", url, ("es" if lang == "en" else "en") + "-US", SITE, pair)) if pair else ""
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "name": title, "url": url, "inLanguage": loc, "description": desc,
         "isPartOf": {"@type": "WebSite", "name": "Promozia", "url": SITE}, "dateModified": today},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Promozia", "item": SITE},
            {"@type": "ListItem", "position": 2, "name": h1, "item": url}]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in (list(t["faqs"]) + ([SEASON[slug]["faq"]] if slug in SEASON else []))]},
    ]}
    if items:
        ld["@graph"].append({"@type": "ItemList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": x.get("title", ""), "url": x.get("url", "")} for i, x in enumerate(items[:20])]})
    season = SEASON.get(slug)
    faqs = list(t["faqs"]) + ([season["faq"]] if season else [])
    faq = "".join("<details><summary>%s</summary><p>%s</p></details>" % (escape(q), escape(a)) for q, a in faqs)
    if season:
        s_t = season["txt"]
        if season.get("mode") == "rebajas":  # diciembre: «están cerca»; enero y febrero: «ya es temporada»
            regla = 'if(m===12){e.textContent=T.before}else if(m===1||m===2){e.textContent=T.on}else{e.textContent=T.off}'
        elif season.get("mode") == "reyes":  # Reyes = 6/01: cuenta atrás en diciembre y del 1 al 5 de enero
            regla = ('if(m===12){e.textContent=T.before.replace("%d",37-d)}else if(m===1&&d<=5){e.textContent=T.before.replace("%d",6-d)}'
                     'else if(m===1&&d===6){e.textContent=T.on}else{e.textContent=T.off}')
        else:  # Navidad = 25/12; «ya están» del 26/12 al 10/01
            regla = ('if(m===12&&d<=24){e.textContent=T.before.replace("%d",25-d)}else if((m===12&&d>=26)||(m===1&&d<=10)){e.textContent=T.on}'
                     'else{e.textContent=T.off}')
        note = ('<p class="note" id="season" style="border-color:#c9a227">%s</p>'
                '<script>(function(){var T=%s,n=new Date(),m=n.getMonth()+1,d=n.getDate(),e=document.getElementById("season");if(!e)return;'
                '%s})();</script>' % (escape(s_t["off"]), json.dumps(s_t, ensure_ascii=False), regla)) + note
    other = ('<a href="%s%s/">%s</a>' % (depth, pair, t["lang_other"])) if pair else ""
    return """<!DOCTYPE html>
<html lang="{loc}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title_tag}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
{alt}<meta property="og:type" content="website">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{site}assets/og.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#ffffff">
<link rel="icon" href="{depth}assets/logo.png">
<link rel="manifest" href="{depth}manifest.webmanifest">
<script type="application/ld+json">{ld}</script>
<style>{css}</style>
</head>
<body>
<div class="wrap">
<header><a href="{depth}"><img src="{depth}assets/logo.png" alt="Promozia"></a><a class="brand" href="{depth}">Promo<i>zia</i></a>
<nav><a href="{depth}?region={region}&amp;lang={lang}">{home}</a><a href="{depth}?region={region}&amp;lang={lang}#cupones">{coupons}</a><a href="{depth}?region={region}&amp;lang={lang}#gratis">{free}</a>{other}<a class="cta" href="{depth}?alerts=1&amp;region={region}&amp;lang={lang}">{alerts}</a></nav></header>
<main>
<h1>{h1}</h1>
<p class="lead">{desc}</p>
<p class="meta" id="upd">{updated}: {today} · Promozia</p>
{note}<div class="grid" id="live" data-kind="{kind}" data-store="{store}" data-lang="{lang}" data-region="{region}">{cards}</div>
<h2>{faqt}</h2>{faq}
<h2>Promozia</h2><div class="related">{rel}</div>
</main>
<footer>{aviso}{brand} · Community16 LLC · Albuquerque, New Mexico, USA · info@promozia.com · <a href="{depth}{privacy}/">{privlabel}</a></footer>
</div>
{js}
<script src="/asistente/asistente.js" defer></script>
</body>
</html>
""".format(aviso=aviso_afiliacion(lang), lang=lang, loc=loc, region=region, title_tag=escape(title + " | Promozia" if len(title) <= 59 else title), title=escape(title), desc=escape(desc), url=url, alt=alt, site=SITE, depth=depth,
           ld=json.dumps(ld, ensure_ascii=False).replace("</", "<\\/"), css=CSS, home=t["home"], coupons=t["coupons"],
           free=t["free"], other=other, alerts=t["alerts"], h1=escape(h1), updated=t["updated"], today=today, note=note,
           kind="offers" if kind == "offers" else kind, store=store or "", cards=cards, faqt=t["faq"], faq=faq, rel=rel,
           brand=t["brand"], js=LIVE_JS, privacy="privacidad" if lang == "es" else "privacy", privlabel="Privacidad" if lang == "es" else "Privacy")


def _title_actual(path):
    try:
        with open(path, encoding="utf-8") as fh:
            m = re.search(r"<title>(.*?)</title>", fh.read(), re.S)
        return m.group(1) if m else ""
    except OSError:
        return ""


def main():
    today = datetime.now(timezone.utc).date().isoformat()
    offers, coupons, free = load("offers.json", "offers"), load("coupons.json", "items"), load("free.json", "items")
    urls = []
    for p in PAGES:
        path = os.path.join(ROOT, p[0], "index.html")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        html_new = page(p, offers, coupons, free, today)
        prev = _title_actual(path)  # respeta el título que ya tiene la página (lo ajusta el motor de SEO)
        if prev:
            html_new = re.sub(r"<title>.*?</title>", lambda _m: "<title>" + prev + "</title>", html_new, count=1)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(html_new)
        urls.append(SITE + p[0] + "/")
    urls += [SITE + "privacy/", SITE + "privacidad/", SITE + "us/", SITE + "us/es/"]  # páginas legales
    rows = "\n".join("  <url><loc>%s</loc><lastmod>%s</lastmod><changefreq>daily</changefreq><priority>0.9</priority></url>" % (u, today) for u in urls)
    with open(os.path.join(ROOT, "sitemap-us.xml"), "w", encoding="utf-8") as fh:
        fh.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + rows + "\n</urlset>\n")
    print("\n".join(urls))
    if "--ping" in os.sys.argv:
        ping_indexnow(urls, today)

    try:  # temporada: «Last day to ship for Christmas» (se esconde sola pasado el 25/12)
        import envios_navidad_us
        envios_navidad_us.main()
    except Exception as ex:  # noqa: BLE001
        print("envios_navidad_us:", ex)


def ping_indexnow(urls, today):
    """Avisa a Bing (IndexNow) de las páginas de EE. UU. una vez al día."""
    import urllib.request
    state_p = os.path.join(DATA, "indexnow_us.json")
    try:
        state = json.load(open(state_p, encoding="utf-8"))
    except Exception:  # noqa: BLE001
        state = {}
    if state.get("last") == today:
        return
    key = "758161c39ccc15bedb90c902911d5baa"
    body = json.dumps({"host": SITE.split("/")[2], "key": key, "keyLocation": SITE + key + ".txt", "urlList": urls}).encode()
    try:
        req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body, headers={"Content-Type": "application/json; charset=utf-8"})
        code = urllib.request.urlopen(req, timeout=20).status
    except Exception as exc:  # noqa: BLE001
        code = str(exc)[:80]
    state = {"last": today, "result": code, "urls": len(urls)}
    with open(state_p, "w", encoding="utf-8") as fh:
        json.dump(state, fh, indent=1)
    print("IndexNow:", code)


if __name__ == "__main__":
    main()
