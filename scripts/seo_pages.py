#!/usr/bin/env python3
"""
Promozia - PÁGINAS DE BÚSQUEDA PARA EE. UU. (inglés y español).

Crea páginas pensadas para lo que la gente busca en Google y Bing en EE. UU.
("amazon deals today", "coupon codes", "free samples by mail", "ofertas de Walmart"...),
con las ofertas, cupones y muestras REALES del día (data/offers.json, coupons.json, free.json).

- Cada página trae una foto fija de las ofertas (para Google) y además se refresca sola
  en el navegador con los datos del día, así nunca se queda vieja.
- Escribe sitemap-us.xml (apuntado en robots.txt).
- Solo librería estándar. No inventa nada: si no hay ofertas de una tienda, lo dice.
"""

import json
import os
import re
from urllib.parse import quote
from datetime import datetime, timezone
from html import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
SITE = os.environ.get("SITE_URL", "https://promozia.com/").rstrip("/") + "/"
MAX = 30
AMZ = ""  # etiqueta de afiliado de Amazon EE. UU. (data/affiliate.json); vacía = enlace normal

# slug, idioma, tipo, filtro (tienda), título, h1, descripción, slug del par en el otro idioma
PAGES = [
    ("us/amazon-deals-today", "en", "offers", "amazon", "Amazon Deals Today: Real Discounts, Updated Every 3 Hours",
     "Amazon deals today", "The best real Amazon deals today, checked every 3 hours and voted by deal communities. Only real prices, no fake discounts.", "us/es/ofertas-amazon-hoy"),
    ("us/walmart-deals-today", "en", "offers", "walmart", "Walmart Deals Today: Real Discounts Updated Every 3 Hours",
     "Walmart deals today", "Today's best real Walmart deals and rollbacks, checked every 3 hours. Only real prices from a trusted store.", "us/es/ofertas-walmart-hoy"),
    ("us/target-deals-today", "en", "offers", "target", "Target Deals Today: Real Discounts Updated Every 3 Hours",
     "Target deals today", "Today's best real Target deals, checked every 3 hours. Only real prices from a trusted store.", "us/es/ofertas-target-hoy"),
    ("us/macys-deals-today", "en", "offers", "macys", "Macy's Deals Today: Real Discounts Updated Every 3 Hours",
     "Macy's deals today", "Today's best real Macy's deals on clothing, shoes and home, checked every 3 hours.", "us/es/ofertas-macys-hoy"),
    ("us/kohls-deals-today", "en", "offers", "kohls", "Kohl's Deals Today: Real Discounts Updated Every 3 Hours",
     "Kohl's deals today", "Today's best real Kohl's deals, checked every 3 hours.", None),
    ("us/best-buy-deals-today", "en", "offers", "bestbuy", "Best Buy Deals Today: Real Tech Discounts Updated Every 3 Hours",
     "Best Buy deals today", "Today's best real Best Buy tech deals, checked every 3 hours.", None),
    ("us/coupon-codes-today", "en", "coupons", None, "Coupon Codes Today: Working Promo Codes From Trusted Stores",
     "Coupon codes today", "Today's coupon and promo codes from trusted US stores like Amazon, Macy's, Target and Nike, shared by deal communities and checked every 3 hours.", "us/es/cupones-de-descuento"),
    ("us/free-samples-by-mail", "en", "free", None, "Free Samples by Mail: Real Freebies Updated Every Day",
     "Free samples by mail", "Real free samples and freebies brands give away in the US, with the link to request each one. Updated every day.", "us/es/muestras-gratis-por-correo"),
    ("us/holiday-deals", "en", "hot", None, "Best Holiday Deals Today in the USA: Real Prices From Trusted Stores",
     "Best holiday deals today", "The hottest real holiday deals in the US today from Amazon, Walmart, Target and more, ranked by deal communities.", "us/es/ofertas-navidad"),
    ("us/es/ofertas-amazon-hoy", "es", "offers", "amazon", "Ofertas de Amazon hoy en EE. UU.: descuentos reales cada 3 horas",
     "Ofertas de Amazon hoy en EE. UU.", "Las mejores ofertas reales de Amazon en Estados Unidos hoy, revisadas cada 3 horas. Solo precios reales, sin rebajas falsas.", "us/amazon-deals-today"),
    ("us/es/ofertas-walmart-hoy", "es", "offers", "walmart", "Ofertas de Walmart hoy: descuentos reales en EE. UU.",
     "Ofertas de Walmart hoy", "Las mejores ofertas reales de Walmart hoy en Estados Unidos, revisadas cada 3 horas.", "us/walmart-deals-today"),
    ("us/es/cupones-de-descuento", "es", "coupons", None, "Cupones de descuento en EE. UU. hoy: códigos de tiendas fiables",
     "Cupones de descuento en EE. UU.", "Cupones y códigos de descuento de hoy en tiendas fiables de Estados Unidos como Amazon, Macy's, Target o Nike, revisados cada 3 horas.", "us/coupon-codes-today"),
    ("us/es/muestras-gratis-por-correo", "es", "free", None, "Muestras gratis por correo en EE. UU.: regalos reales de marcas",
     "Muestras gratis por correo en EE. UU.", "Muestras gratis reales que regalan las marcas en Estados Unidos, con el enlace para pedir cada una. Se actualiza cada día.", "us/free-samples-by-mail"),
    ("us/es/ofertas-navidad", "es", "hot", None, "Mejores ofertas de Navidad en EE. UU. hoy: precios reales",
     "Mejores ofertas de Navidad en EE. UU.", "Las ofertas reales más votadas hoy en Estados Unidos en Amazon, Walmart, Target y más tiendas fiables.", "us/holiday-deals"),
    ("us/lowes-deals-today", "en", "offers", "lowes", "Lowe's Deals Today: Real Home Discounts Updated Every 3 Hours",
     "Lowe's deals today", "Today's best real Lowe's deals on tools, home and garden, checked every 3 hours.", None),
    ("us/walgreens-deals-today", "en", "offers", "walgreens", "Walgreens Deals Today: Real Discounts Updated Every 3 Hours",
     "Walgreens deals today", "Today's best real Walgreens deals on beauty, health and household, checked every 3 hours.", None),
    ("us/ulta-deals-today", "en", "offers", "ulta", "Ulta Beauty Deals Today: Real Discounts Updated Every 3 Hours",
     "Ulta Beauty deals today", "Today's best real Ulta Beauty deals, checked every 3 hours.", None),
    ("us/nike-deals-today", "en", "offers", "nike", "Nike Deals Today: Real Discounts Updated Every 3 Hours",
     "Nike deals today", "Today's best real Nike deals on sneakers and apparel, checked every 3 hours.", None),
    ("us/es/ofertas-target-hoy", "es", "offers", "target", "Ofertas de Target hoy en EE. UU.: descuentos reales",
     "Ofertas de Target hoy", "Las mejores ofertas reales de Target hoy en Estados Unidos, revisadas cada 3 horas.", "us/target-deals-today"),
    ("us/es/ofertas-macys-hoy", "es", "offers", "macys", "Ofertas de Macy's hoy en EE. UU.: descuentos reales",
     "Ofertas de Macy's hoy", "Las mejores ofertas reales de Macy's hoy en ropa, calzado y hogar, revisadas cada 3 horas.", "us/macys-deals-today"),
]

T = {
    "en": {"home": "Home", "coupons": "Coupons", "free": "Free samples", "alerts": "🔔 Get free alerts", "see": "See deal",
           "get": "How to get it", "use": "Use coupon", "copy": "Copy code", "none": "There are no live deals from this store right now. Here are today's best deals from other trusted stores:",
           "updated": "Updated", "via": "via", "at": "at", "faq": "Questions", "cmp": "Compare price on Amazon",
           "faqs": [("Are these deals real?", "Yes. Every deal comes from a public deal community with its source link, and we only keep deals from big trusted stores. Prices can change at any time: the valid price is the store's at checkout."),
                    ("How often is this page updated?", "Every 3 hours, automatically, and the list refreshes when you open the page."),
                    ("Does Promozia sell products?", "No. Promozia finds the best real price and takes you to the store. You buy directly from the store, with its payment, shipping and returns."),
                    ("Is Promozia free?", "Yes. Deals, coupons and free samples are free. Premium (coming soon) adds unlimited instant alerts in Telegram.")],
           "brand": "Promozia · The best real price, coupons and free samples", "lang_other": "Ver en español"},
    "es": {"home": "Inicio", "coupons": "Cupones", "free": "Muestras gratis", "alerts": "🔔 Alertas gratis", "see": "Ver oferta",
           "get": "Cómo conseguirla", "use": "Usar cupón", "copy": "Copiar código", "none": "Ahora mismo no hay ofertas vivas de esta tienda. Estas son las mejores de hoy en otras tiendas fiables:",
           "updated": "Actualizado", "via": "vía", "at": "en", "faq": "Preguntas", "cmp": "Comparar precio en Amazon",
           "faqs": [("¿Son ofertas reales?", "Sí. Cada oferta sale de una comunidad pública de chollos con su enlace, y solo dejamos las de grandes tiendas fiables. Los precios pueden cambiar: el válido es el de la tienda al pagar."),
                    ("¿Cada cuánto se actualiza?", "Cada 3 horas, de forma automática, y la lista se refresca al abrir la página."),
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
.cmp{display:block;text-align:center;margin-top:8px;color:#b8901a;font-weight:700;font-size:14px;text-decoration:none}.cmp:hover{text-decoration:underline}
.code{font-family:monospace;border:1px dashed #c9a227;border-radius:8px;padding:6px 10px;background:#fffaf0;cursor:pointer;align-self:flex-start}
.note{background:#fff;border:1px solid #ebe3cf;border-radius:14px;padding:14px;margin-top:16px}
details{background:#fff;border:1px solid #ebe3cf;border-radius:12px;padding:12px 14px;margin:8px 0}summary{font-weight:700;cursor:pointer}
.related{display:flex;flex-wrap:wrap;gap:8px}.related a{padding:7px 12px;border:1px solid #ebe3cf;border-radius:999px;background:#fff;text-decoration:none;font-size:14px}
footer{margin:40px 0 24px;padding-top:16px;border-top:1px solid #ebe3cf;color:#6f6758;font-size:13px}"""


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


def select(kind, store, offers, coupons, free):
    us = lambda L: [x for x in L if x.get("region") == "us"]  # noqa: E731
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


# palabras que no describen el producto (precio, envío, nombre de la tienda) y estropean la búsqueda
STOP = ["only", "just", "shipped", "free", "shipping", "off", "deal", "deals", "sale", "now", "today", "on", "at", "for", "from",
        "walmart", "walmart.com", "walmart’s", "walmart's", "target", "target.com", "macy's", "macys", "kohl's", "kohls", "best", "buy", "lowe's", "walgreens",
        "ulta", "amazon", "amazon.com", "+", "-", "–", "&", "w/", "reg", "reg.", "price", "up", "to", "is", "back", "in", "stock"]


def amazon_words(title):
    words = re.sub(r"[\[\]()|!,]", " ", title or "").split()
    return [w for w in words if not re.search(r"[$€%\d]", w) and w.lower().strip(".'’") not in STOP][:8]


def amazon_link(title, tag=None):
    """Búsqueda en Amazon EE. UU. con las palabras del producto (sin precio ni tienda); añade la etiqueta si existe."""
    tag = (AMZ if tag is None else tag).strip()
    words = amazon_words(title)
    q = "+".join(quote(w, safe="") for w in words)
    return "https://www.amazon.com/s?k=%s%s" % (q, ("&tag=" + quote(tag, safe="")) if tag else "")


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
    cmp = ('<a class="cmp" href="%s" target="_blank" rel="nofollow sponsored noopener">%s →</a>' % (escape(amazon_link(x.get("title", ""))), t["cmp"])
           if x.get("store_id") != "amazon" and x.get("title") else "")
    return ('<article class="card">%s<span class="tag">%s</span><h3>%s</h3><div class="price">%s</div>'
            '<span class="meta">%s %s · %s %s</span><a class="btn" href="%s" target="_blank" rel="nofollow sponsored noopener">%s →</a>%s</article>'
            % (img, escape(x.get("store", "")), escape(x.get("title", "")), money(x.get("price"), x.get("currency")),
               t["at"], escape(x.get("store", "")), t["via"], escape(x.get("source", "")), escape(x.get("url", "#")), t["see"], cmp))



# Refresco en el navegador con los datos del día (misma lógica que la foto fija)
LIVE_JS = r"""<script>
(function(){var g=document.getElementById('live');if(!g)return;var K=g.dataset.kind,S=g.dataset.store,L=g.dataset.lang,A=g.dataset.amz||'';
var T=L==='es'?{see:'Ver oferta',get:'Cómo conseguirla',use:'Usar cupón',at:'en',via:'vía',cmp:'Comparar precio en Amazon'}:{see:'See deal',get:'How to get it',use:'Use coupon',at:'at',via:'via',cmp:'Compare price on Amazon'};
var ST=__STOP__;
function z(x){if(x.store_id==='amazon'||!x.title)return '';var q=String(x.title).replace(/[\[\]()|!,]/g,' ').split(/\s+/).filter(function(w){return w&&!/[$€%\d]/.test(w)&&ST.indexOf(w.toLowerCase().replace(/^[.'’]+|[.'’]+$/g,''))<0}).slice(0,8).map(encodeURIComponent).join('+');return '<a class="cmp" href="'+e('https://www.amazon.com/s?k='+q+(A?'&tag='+encodeURIComponent(A):''))+'" target="_blank" rel="nofollow sponsored noopener">'+T.cmp+' →</a>'}
function e(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function m(v,c){return v==null?'':(c==='USD'?'$'+v.toFixed(2):v.toFixed(2).replace('.',',')+' €')}
var f=K==='coupons'?'coupons.json':K==='free'?'free.json':'offers.json';
fetch('/data/'+f+'?v='+Date.now()).then(function(r){return r.json()}).then(function(d){var a=(d.offers||d.items||[]).filter(function(x){return x.region==='us'});
if(K==='offers'){var o=a.filter(function(x){return x.store_id===S});if(!o.length)return;a=o}
if(K==='hot')a.sort(function(x,y){return(y.temp||0)-(x.temp||0)});if(K==='free')a=a.filter(function(x){return x.kind==='muestras'});
a=a.slice(0,30);if(!a.length)return;g.innerHTML=a.map(function(x){
if(K==='coupons')return '<article class="card"><span class="tag">'+e(x.store)+'</span><h3>'+e(x.title)+'</h3>'+(x.code?'<span class="code">'+e(x.code)+'</span>':'')+'<span class="meta">'+e(x.source)+'</span><a class="btn" href="'+e(x.url)+'" target="_blank" rel="nofollow sponsored noopener">'+T.use+' →</a></article>';
if(K==='free')return '<article class="card"><span class="tag">🎁</span><h3>'+e(x.title)+'</h3><span class="meta">'+e(x.source)+'</span><a class="btn" href="'+e(x.url)+'" target="_blank" rel="nofollow noopener">'+T.get+' →</a></article>';
return '<article class="card">'+(x.image?'<img src="'+e(x.image)+'" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.remove()">':'')+'<span class="tag">'+e(x.store)+'</span><h3>'+e(x.title)+'</h3><div class="price">'+m(x.price,x.currency)+'</div><span class="meta">'+T.at+' '+e(x.store)+' · '+T.via+' '+e(x.source)+'</span><a class="btn" href="'+e(x.url)+'" target="_blank" rel="nofollow sponsored noopener">'+T.see+' →</a>'+z(x)+'</article>'}).join('')}).catch(function(){});
document.addEventListener('click',function(ev){var c=ev.target.closest('.code');if(c&&navigator.clipboard){navigator.clipboard.writeText(c.textContent);c.textContent='✓ '+c.textContent}});
})();
</script>"""
LIVE_JS = LIVE_JS.replace("__STOP__", json.dumps(STOP, ensure_ascii=False))


def page(p, offers, coupons, free, today):
    slug, lang, kind, store, title, h1, desc, pair = p
    t = T[lang]
    items, fallback = select(kind, store, offers, coupons, free)
    url = SITE + slug + "/"
    depth = "../" * slug.count("/") + "../"
    cards = "".join(card("offers" if kind in ("offers", "hot") else kind, x, t) for x in items)
    note = '<p class="note">%s</p>' % t["none"] if fallback else ""
    related = [q for q in PAGES if q[1] == lang and q[0] != slug]
    rel = "".join('<a href="%s%s/">%s</a>' % (depth, escape(q[0]), escape(q[5])) for q in related)
    alt = ('<link rel="alternate" hreflang="%s" href="%s">\n<link rel="alternate" hreflang="%s" href="%s%s/">\n'
           % (lang + "-US", url, ("es" if lang == "en" else "en") + "-US", SITE, pair)) if pair else ""
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "name": title, "url": url, "inLanguage": lang + "-US", "description": desc,
         "isPartOf": {"@type": "WebSite", "name": "Promozia", "url": SITE}, "dateModified": today},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Promozia", "item": SITE},
            {"@type": "ListItem", "position": 2, "name": h1, "item": url}]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in t["faqs"]]},
    ]}
    if items:
        ld["@graph"].append({"@type": "ItemList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": x.get("title", ""), "url": x.get("url", "")} for i, x in enumerate(items[:20])]})
    faq = "".join("<details><summary>%s</summary><p>%s</p></details>" % (escape(q), escape(a)) for q, a in t["faqs"])
    other = ('<a href="%s%s/">%s</a>' % (depth, pair, t["lang_other"])) if pair else ""
    return """<!DOCTYPE html>
<html lang="{lang}-US">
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
<nav><a href="{depth}">{home}</a><a href="{depth}#cupones">{coupons}</a><a href="{depth}#gratis">{free}</a>{other}<a class="cta" href="{depth}?alerts=1">{alerts}</a></nav></header>
<main>
<h1>{h1}</h1>
<p class="lead">{desc}</p>
<p class="meta">{updated}: {today} · Promozia</p>
{note}<div class="grid" id="live" data-kind="{kind}" data-store="{store}" data-lang="{lang}" data-amz="{amz}">{cards}</div>
<h2>{faqt}</h2>{faq}
<h2>Promozia</h2><div class="related">{rel}</div>
</main>
<footer>{brand} · Community16 LLC · Albuquerque, New Mexico, USA · info@promozia.com · <a href="{depth}{privacy}/">{privlabel}</a></footer>
</div>
{js}
</body>
</html>
""".format(lang=lang, title_tag=escape(title + " | Promozia" if len(title) <= 59 else title), title=escape(title), desc=escape(desc), url=url, alt=alt, site=SITE, depth=depth,
           ld=json.dumps(ld, ensure_ascii=False).replace("</", "<\\/"), css=CSS, home=t["home"], coupons=t["coupons"],
           free=t["free"], other=other, alerts=t["alerts"], h1=escape(h1), updated=t["updated"], today=today, note=note,
           kind="offers" if kind == "offers" else kind, store=store or "", cards=cards, faqt=t["faq"], faq=faq, rel=rel,
           brand=t["brand"], js=LIVE_JS, privacy="privacidad" if lang == "es" else "privacy", privlabel="Privacidad" if lang == "es" else "Privacy", amz=escape(AMZ))


def main():
    global AMZ
    try:
        with open(os.path.join(DATA, "affiliate.json"), encoding="utf-8") as fh:
            AMZ = (json.load(fh).get("amazon_us") or "").strip()
    except Exception:  # noqa: BLE001
        AMZ = ""
    today = datetime.now(timezone.utc).date().isoformat()
    offers, coupons, free = load("offers.json", "offers"), load("coupons.json", "items"), load("free.json", "items")
    urls = []
    for p in PAGES:
        path = os.path.join(ROOT, p[0], "index.html")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(page(p, offers, coupons, free, today))
        urls.append(SITE + p[0] + "/")
    urls += [SITE + "privacy/", SITE + "privacidad/", SITE + "us/", SITE + "us/es/"]  # páginas legales
    rows = "\n".join("  <url><loc>%s</loc><lastmod>%s</lastmod><changefreq>daily</changefreq><priority>0.9</priority></url>" % (u, today) for u in urls)
    with open(os.path.join(ROOT, "sitemap-us.xml"), "w", encoding="utf-8") as fh:
        fh.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + rows + "\n</urlset>\n")
    print("\n".join(urls))


if __name__ == "__main__":
    main()
