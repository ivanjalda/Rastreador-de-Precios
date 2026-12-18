#!/usr/bin/env python3
"""
Promozia - EQUIPO DE MOTORES AUTOMÁTICOS (cada 3 horas, gratis).

Todo lo que publica es REAL: cada elemento sale de una fuente pública con su enlace.
Nada se inventa. Si una fuente falla, ese motor lo apunta y sigue con las demás.

  1) Motor de búsqueda de mejores precios -> data/offers.json
     Ofertas del día en España y EE. UU. sacadas de fuentes públicas (Chollometro,
     dealnews, Slickdeals...). SOLO se quedan las de tiendas fiables
     (data/stores_directory.json). Quita las que ya no aparecen en las fuentes.
  2) Motor de noticias de consumo            -> data/news.json
  3) Motor de cosas gratis (muestras y regalos de segunda mano) -> data/free.json
  3b) Motor de cupones y códigos descuento                    -> data/coupons.json
  4) Motor de escaparate digital (lo más destacado de cada día) -> data/showcase.json
  5) Motor de diseño (temporada, colores y aviso de cabecera)     -> data/design.json
  6) Motor de atracción del cliente (calendario de campañas con cuenta atrás
     y páginas para Google)                                       -> data/campaigns.json
  7) Motor de marketing (publicación del día para redes)          -> data/marketing.json
  Informe de todos los motores (Panel del dueño)                  -> data/engines.json

Solo librería estándar.
"""

import hashlib
import html
import json
import os
import re
import unicodedata
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta, timezone
from email.utils import parsedate_to_datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
SITE = os.environ.get("SITE_URL", "https://promozia.com/").rstrip("/") + "/"
NOW = datetime.now(timezone.utc)
UA = "Mozilla/5.0 (compatible; RastreadorDePrecios/1.0; +%s)" % SITE

REPORT = []
FREE_FROM_OFFERS = []
COUPONS_FROM_OFFERS = []
COUPON_RX = re.compile(r"promo code|coupon|cup[oó]n|c[oó]digo|\bcode\b|sitewide|toda la tienda|extra \d+% off", re.I)


# ---------------------------------------------------------------- utilidades
def load(name, default):
    try:
        with open(os.path.join(DATA, name), "r", encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:  # noqa: BLE001
        return default


def save(name, payload):
    with open(os.path.join(DATA, name), "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=1)
        fh.write("\n")


def norm(s):
    s = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9&]", "", s)


def clean(s, n=None):
    s = html.unescape(re.sub(r"<[^>]+>", " ", str(s or "")))
    s = re.sub(r"\s+", " ", s).strip()
    if n and len(s) > n:
        s = s[: n - 1].rsplit(" ", 1)[0] + "…"
    return s


def fetch(url, timeout=25):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/rss+xml, application/xml, text/xml, */*"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def local(tag):
    return tag.rsplit("}", 1)[-1].lower()


def child(el, name):
    for c in el:
        if local(c.tag) == name:
            return c
    return None


def children(el, name):
    return [c for c in el if local(c.tag) == name]


def parse_date(txt):
    if not txt:
        return None
    try:
        d = parsedate_to_datetime(txt)
        return d if d.tzinfo else d.replace(tzinfo=timezone.utc)
    except Exception:  # noqa: BLE001
        try:
            return datetime.fromisoformat(txt.replace("Z", "+00:00"))
        except Exception:  # noqa: BLE001
            return None


def parse_feed(raw):
    """Devuelve una lista de entradas de un RSS o Atom."""
    root = ET.fromstring(raw)
    items = []
    entries = root.iter()
    for it in entries:
        if local(it.tag) not in ("item", "entry"):
            continue
        e = {"title": "", "link": "", "desc": "", "date": None, "image": "", "merchant": "", "price": "",
             "source": "", "categories": [], "code": ""}
        for c in it:
            n = local(c.tag)
            txt = (c.text or "").strip()
            if n == "title":
                e["title"] = clean(txt)
            elif n == "link":
                e["link"] = txt or c.attrib.get("href", "")
            elif n in ("content", "thumbnail") and c.attrib.get("url"):
                if not e["image"]:
                    e["image"] = c.attrib["url"]
            elif n in ("description", "summary", "content", "encoded") and not e["desc"]:
                e["desc"] = txt
            elif n in ("pubdate", "published", "updated", "date") and not e["date"]:
                e["date"] = parse_date(txt)
            elif n == "enclosure" and c.attrib.get("type", "").startswith("image") and not e["image"]:
                e["image"] = c.attrib.get("url", "")
            elif n == "merchant":
                e["merchant"] = c.attrib.get("name", "") or txt
                e["price"] = c.attrib.get("price", "") or e["price"]
            elif n in ("voucher_code", "vouchercode", "code", "coupon_code") and txt:
                e["code"] = txt
            elif n == "retailer":
                e["merchant"] = txt
            elif n == "price" and txt:
                e["price"] = txt
            elif n == "source":
                e["source"] = txt
            elif n == "category" and txt:
                e["categories"].append(txt)
        if not e["image"]:
            m = re.search(r'<img[^>]+src="([^"]+)"', e["desc"] or "")
            if m:
                e["image"] = html.unescape(m.group(1))
        if e["title"] and e["link"]:
            items.append(e)
    return items


def read_feeds(feeds, engine_log):
    """feeds: lista de dicts con url y datos extra. Devuelve (feed, entrada)."""
    out = []
    for f in feeds:
        try:
            entries = parse_feed(fetch(f["url"]))
            engine_log.append({"source": f["name"], "ok": True, "items": len(entries)})
            out.extend((f, e) for e in entries)
        except Exception as exc:  # noqa: BLE001
            if not f.get("optional"):
                engine_log.append({"source": f["name"], "ok": False, "error": str(exc)[:120]})
    return out


def report(eid, es, en, ok, summary_es, summary_en, sources=None, **extra):
    REPORT.append({"id": eid, "name_es": es, "name_en": en, "ok": ok, "last_run": NOW.isoformat(),
                   "summary_es": summary_es, "summary_en": summary_en, "sources": sources or [], **extra})


def uid(*parts):
    return hashlib.sha1("|".join(parts).encode()).hexdigest()[:12]


# ---------------------------------------------------------------- clasificación
MENU_WORDS = {
    "tecnologia": ["movil", "smartphone", "iphone", "galaxy", "xiaomi", "portatil", "laptop", "tablet", "ipad",
                   "monitor", "tv", "televisor", "auricular", "headphone", "earbuds", "airpods", "ssd", "disco",
                   "router", "camara", "camera", "consola", "ps5", "smartphone", "televisor", "smart tv", "playstation", "xbox", "nintendo", "switch",
                   "juego", "game", "steam", "gaming", "teclado", "keyboard", "raton", "mouse", "smartwatch",
                   "watch", "altavoz", "speaker", "soundbar", "barra de sonido", "kindle", "echo", "alexa",
                   "cargador", "charger", "usb", "macbook", "ordenador", "gpu", "rtx", "procesador", "cpu",
                   "impresora", "printer", "pc", "proyector", "projector", "robot aspirador", "vacuum", "dyson", "drone"],
    "moda": ["camiseta", "t-shirt", "shirt", "camisa", "pantalon", "pants", "jeans", "vaquero", "chaqueta",
             "jacket", "abrigo", "coat", "zapatilla", "sneaker", "shoes", "zapato", "boots", "botas", "vestido",
             "dress", "sudadera", "hoodie", "bolso", "handbag", "bag", "mochila", "backpack", "reloj", "gafas",
             "sunglasses", "polo", "calcetines", "socks", "jersey", "sweater", "nike", "adidas", "levi", "puma",
             "new balance", "guess", "hugo boss", "tommy", "calvin klein", "ralph lauren", "zara", "mango", "ropa",
             "clothing", "apparel", "leggings", "pijama", "pajama", "bikini", "cartera", "wallet"],
    "supermercado": ["aceite", "olive oil", "cafe", "coffee", "capsula", "pods", "leche", "milk", "agua", "water",
                     "cerveza", "beer", "vino", "wine", "refresco", "soda", "galleta", "cookie", "chocolate",
                     "cereal", "pasta", "arroz", "rice", "atun", "tuna", "detergente", "detergent", "suavizante",
                     "papel higienico", "toilet paper", "pañal", "panal", "diaper", "proteina", "protein", "whey",
                     "creatina", "snack", "comida", "food", "grocery", "supermercado", "lavavajillas", "dishwasher pods",
                     "fregasuelos", "lejia", "bleach", "nespresso", "dolce gusto", "tea", "yogur", "queso",
                     "cheese", "jamon", "embutido", "fruta", "verdura", "mercadona", "lidl", "carrefour", "costco"],
    "belleza": ["crema", "cream", "serum", "sérum", "perfume", "colonia", "fragrance", "eau de", "maquillaje",
                "makeup", "champu", "shampoo", "acondicionador", "conditioner", "mascarilla", "rimel", "mascara",
                "labial", "lipstick", "base de maquillaje", "foundation", "protector solar", "sunscreen", "spf",
                "cosmetic", "cosmetico", "skincare", "piel", "cabello", "hair", "afeitadora", "razor", "secador",
                "plancha de pelo", "cepillo de dientes", "toothbrush", "desodorante", "deodorant", "gel de ducha",
                "body wash", "cerave", "la roche", "isdin", "loreal", "l'oreal", "nivea", "olay", "the ordinary",
                "sephora", "ulta", "primor", "druni", "notino", "clinique", "estee lauder", "lancome"],
    "viajes": ["vuelo", "vuelos", "flight", "flights", "hotel", "hoteles", "airbnb", "apartamento", "viaje",
               "travel", "trip", "crucero", "cruise", "billete", "tren", "train", "renfe", "iryo", "ouigo", "avion",
               "airline", "aerolinea", "ryanair", "vueling", "iberia", "booking", "expedia", "escapada", "parque",
               "park tickets", "entradas", "tickets", "disney", "portaventura", "maleta", "luggage", "suitcase"],
}
CAT_HINT = {"electr": "tecnologia", "informat": "tecnologia", "videojuego": "tecnologia", "gaming": "tecnologia",
            "telefon": "tecnologia", "moda": "moda", "ropa": "moda", "calzado": "moda", "supermercado": "supermercado",
            "aliment": "supermercado", "bebida": "supermercado", "salud": "belleza", "cosmet": "belleza",
            "belleza": "belleza", "perfum": "belleza", "viaje": "viajes", "vuelo": "viajes", "hotel": "viajes",
            "electronics": "tecnologia", "computer": "tecnologia", "clothing": "moda", "apparel": "moda",
            "grocery": "supermercado", "beauty": "belleza", "health": "belleza", "travel": "viajes"}


def _plain(s):
    return unicodedata.normalize("NFKD", s.lower()).encode("ascii", "ignore").decode()


MENU_RX = {m: re.compile(r"\b(" + "|".join(re.escape(_plain(w).strip()) for w in ws) + r")\b") for m, ws in MENU_WORDS.items()}
TECH_RX = re.compile(r"\b\d+\s?(gb|tb)\b|\b(honor|oneplus|realme|oppo|motorola|pixel|huawei|lenovo|asus|acer|msi|hp|lg|sony|philips|xiaomi|redmi|poco|garmin|fitbit|ecovacs|roborock|cecotec)\b")


def classify(title, categories, hint=None):
    if hint:
        return hint
    for c in categories:
        nc = norm(c)
        for k, v in CAT_HINT.items():
            if k in nc:
                return v
    t = _plain(title)
    best, score = "otros", 0
    for menu, rx in MENU_RX.items():
        sc = len(rx.findall(t))
        if menu == "tecnologia" and TECH_RX.search(t):
            sc += 1
        if sc > score:
            best, score = menu, sc
    return best


def store_index(region):
    stores = load("stores_directory.json", {}).get(region, [])
    idx = []
    for s in stores:
        keys = {norm(s["name"])} | {norm(a) for a in s.get("aliases", [])}
        idx.append((s, {k for k in keys if k}))
    return idx


def match_store(merchant, idx):
    m = norm(merchant)
    if not m:
        return None
    best, blen = None, 0
    for s, keys in idx:
        for k in keys:
            if (m == k or (len(k) >= 4 and k in m)) and len(k) > blen:
                best, blen = s, len(k)
    return best


def money_num(txt):
    if txt is None or txt == "":
        return None
    m = re.search(r"\d[\d.,]*", str(txt))
    if not m:
        return None
    n = m.group(0).rstrip(".,")
    if "," in n and "." in n:
        dec = "," if n.rfind(",") > n.rfind(".") else "."
        n = n.replace("." if dec == "," else ",", "").replace(dec, ".")
    elif "," in n:
        n = n.replace(",", ".") if re.search(r",\d{1,2}$", n) else n.replace(",", "")
    elif "." in n and re.search(r"\.\d{3}$", n):
        n = n.replace(".", "")
    try:
        return round(float(n), 2)
    except ValueError:
        return None


# ---------------------------------------------------------------- 1) mejores precios
OFFER_FEEDS = [
    {"name": "Chollometro · Lo más votado", "url": "https://www.chollometro.com/rss/hot", "region": "es", "kind": "pepper"},
    {"name": "Chollometro · Nuevos", "url": "https://www.chollometro.com/rss/nuevos", "region": "es", "kind": "pepper"},
    {"name": "Chollometro · Electrónica", "url": "https://www.chollometro.com/rss/categorias/electronica", "region": "es", "kind": "pepper", "menu": "tecnologia", "optional": True},
    {"name": "Chollometro · Videojuegos", "url": "https://www.chollometro.com/rss/categorias/consolas-y-videojuegos", "region": "es", "kind": "pepper", "menu": "tecnologia", "optional": True},
    {"name": "Chollometro · Moda", "url": "https://www.chollometro.com/rss/categorias/moda-y-accesorios", "region": "es", "kind": "pepper", "menu": "moda", "optional": True},
    {"name": "Chollometro · Supermercado", "url": "https://www.chollometro.com/rss/categorias/alimentacion-y-supermercados", "region": "es", "kind": "pepper", "menu": "supermercado", "optional": True},
    {"name": "Chollometro · Salud y belleza", "url": "https://www.chollometro.com/rss/categorias/salud-y-cosmeticos", "region": "es", "kind": "pepper", "menu": "belleza", "optional": True},
    {"name": "Chollometro · Viajes", "url": "https://www.chollometro.com/rss/categorias/viajes-y-ocio", "region": "es", "kind": "pepper", "menu": "viajes", "optional": True},
    {"name": "Chollometro · Vuelos", "url": "https://www.chollometro.com/rss/categorias/billetes-de-avion", "region": "es", "kind": "pepper", "menu": "viajes", "optional": True},
    {"name": "Chollometro · Hoteles", "url": "https://www.chollometro.com/rss/categorias/hoteles", "region": "es", "kind": "pepper", "menu": "viajes", "optional": True},
    {"name": "Chollometro · Deporte", "url": "https://www.chollometro.com/rss/categorias/deportes-y-ejercicio", "region": "es", "kind": "pepper", "menu": "moda", "optional": True},
    {"name": "dealnews", "url": "https://www.dealnews.com/?rss=1", "region": "us", "kind": "dealnews"},
    {"name": "Slickdeals · Frontpage", "url": "https://slickdeals.net/newsearch.php?mode=frontpage&searcharea=deals&searchin=first&rss=1", "region": "us", "kind": "slick"},
    {"name": "Free Stuff Finder", "url": "https://www.freestufffinder.com/feed/", "region": "us", "kind": "blog"},
    {"name": "Hip2Save", "url": "https://hip2save.com/feed/", "region": "us", "kind": "blog", "optional": True},
]
SOURCE_HOME = {"pepper": ("Chollometro", "https://www.chollometro.com"), "dealnews": ("dealnews", "https://www.dealnews.com"),
               "slick": ("Slickdeals", "https://slickdeals.net"), "blog": ("", "")}

# Precio a partir del título de un blog («Just $58.80», «Only $1 Shipped»…). Se descartan las cifras que
# no son el precio a pagar: «$30 Off», «Over $200 Worth», «Under $10», «Reg. $160», «Save $20». Si no queda
# ninguna cifra clara, no se enseña precio (mejor nada que un precio falso).
_P_NUM = r"\$\s?(\d[\d,]*(?:\.\d{2})?)"


def price_from_title(title):
    t = title or ""
    m = re.search(r"\b(?:just|only|now|for|from|starting at|as low as)\s+" + _P_NUM, t, re.I)
    if m:
        return money_num(m.group(1))
    for m in re.finditer(_P_NUM, t):
        antes = t[max(0, m.start() - 12):m.start()].lower()
        despues = t[m.end():m.end() + 10].lower()
        if re.search(r"(over|under|reg\.?|save|extra|up to|w/|with)\s*$", antes):
            continue
        if re.match(r"\s*(off|worth|or more|\+ off|gift card|credit|back)", despues):
            continue
        return money_num(m.group(1))
    return None



def engine_offers():
    log = []
    old = {o["id"]: o for o in load("offers.json", {"offers": []}).get("offers", [])}
    idx = {"es": store_index("es"), "us": store_index("us")}
    seen, fresh, skipped = {}, 0, {"tienda_no_fiable": 0, "antigua": 0, "gratis": 0}
    for f, e in read_feeds(OFFER_FEEDS, log):
        region = f["region"]
        title = e["title"]
        temp = None
        m = re.match(r"^\s*(-?\d+)\s*°\s*-\s*(.+)$", title)
        if m:
            temp, title = int(m.group(1)), m.group(2)
        merchant = e["merchant"]
        if not merchant and f["kind"] == "slick":
            mm = re.search(r"(?:\bat\b|@|\bvia\b)\s+([A-Z][\w&.' ]{1,30})\s*$", title)
            merchant = mm.group(1) if mm else ""
        if not merchant and f["kind"] == "blog":
            mm = re.search(r"(?:\bat\b|@)\s+([A-Z][\w&.']+(?:\s[A-Z][\w&.']+)?)", title)
            merchant = mm.group(1) if mm else ""
        if not merchant and f["kind"] == "pepper":
            mm = re.search(r"\[(.+?)\]\s*$", title)
            merchant = mm.group(1) if mm else ""
        store = match_store(merchant, idx[region])
        if not store and f["kind"] == "blog":
            store = match_store(title, idx[region])
        if not store:
            skipped["tienda_no_fiable"] += 1
            continue
        when = e["date"] or NOW
        if NOW - when > timedelta(days=5):
            skipped["antigua"] += 1
            continue
        price = money_num(e["price"]) if e["price"] else None
        if price is None and f["kind"] in ("slick", "blog"):
            price = price_from_title(title)
        if price == 0:
            skipped["gratis"] += 1  # lo gratis va a su propia sección
            FREE_FROM_OFFERS.append({"id": uid(region, e["link"]), "region": region, "kind": "muestras",
                                     "title": clean(title, 140), "what": clean(e["desc"], 220),
                                     "brand": store["name"], "url": e["link"],
                                     "image": e["image"] if e["image"].startswith("https://") else "",
                                     "source": SOURCE_HOME[f["kind"]][0], "date": when.isoformat(),
                                     "first_seen": NOW.isoformat()})
            continue
        disc = None
        md = re.search(r"-\s?(\d{2})\s?%", title) or re.search(r"(\d{2})%\s*(?:off|dto|descuento)", title, re.I)
        if md:
            disc = int(md.group(1))
        oid = uid(region, e["link"])
        src_name, src_home = SOURCE_HOME[f["kind"]]
        if f["kind"] == "blog":
            src_name, src_home = f["name"], re.sub(r"(https://[^/]+/).*", r"\1", f["url"])
        prev = old.get(oid, {})
        item = {
            "id": oid, "region": region, "menu": classify(title, e["categories"], f.get("menu")),
            "title": clean(title, 140), "price": price, "currency": "EUR" if region == "es" else "USD",
            "disc": disc, "store": store["name"], "store_id": store["id"], "store_url": store["url"],
            "url": e["link"], "source": src_name, "source_home": src_home,
            "image": re.sub(r"/re/\d+x\d+/", "/re/300x300/", e["image"]) if e["image"].startswith("https://") else "",
            "temp": temp if temp is not None else prev.get("temp"),
            "desc": clean(e["desc"], 180),
            "published": when.isoformat(), "first_seen": prev.get("first_seen", NOW.isoformat()),
            "last_seen": NOW.isoformat(),
        }
        if COUPON_RX.search(title):
            COUPONS_FROM_OFFERS.append({"id": oid, "region": region, "title": item["title"], "store": store["name"],
                                        "store_id": store["id"], "code": "", "url": e["link"], "image": item["image"],
                                        "source": src_name, "date": when.isoformat()})
        if oid not in old and oid not in seen:
            fresh += 1
        if oid in seen and seen[oid].get("menu") not in ("otros",) and item["menu"] == "otros":
            item["menu"] = seen[oid]["menu"]
        seen[oid] = item
    # Mantener un tiempo las que siguen vivas; quitar las que ya no existen en las fuentes
    removed = 0
    for oid, o in old.items():
        if oid in seen:
            continue
        last = parse_date(o.get("last_seen")) or NOW
        pub = parse_date(o.get("published")) or NOW
        if NOW - last < timedelta(hours=36) and NOW - pub < timedelta(days=4):
            seen[oid] = o
        else:
            removed += 1
    offers = sorted(seen.values(), key=lambda o: o["published"], reverse=True)
    offers = offers[:600]
    by = {}
    for o in offers:
        by.setdefault(o["region"], {}).setdefault(o["menu"], 0)
        by[o["region"]][o["menu"]] += 1
    save("offers.json", {"generated": NOW.isoformat(), "count": len(offers), "by_region_menu": by, "offers": offers})
    ok = any(x["ok"] for x in log)
    report("precios", "Búsqueda de mejores precios", "Best price finder", ok,
           "%d ofertas vivas de tiendas fiables (%d nuevas, %d retiradas por caducar)" % (len(offers), fresh, removed),
           "%d live deals from trusted stores (%d new, %d expired removed)" % (len(offers), fresh, removed),
           log, skipped=skipped)
    return offers


# ---------------------------------------------------------------- 2) noticias
def gnews(q, lang):
    from urllib.parse import quote_plus
    if lang == "es":
        return "https://news.google.com/rss/search?q=%s&hl=es&gl=ES&ceid=ES:es" % quote_plus(q)
    return "https://news.google.com/rss/search?q=%s&hl=en-US&gl=US&ceid=US:en" % quote_plus(q)


NEWS_FEEDS = [
    {"name": "Compradiccion", "url": "https://www.compradiccion.com/feedburner.xml", "lang": "es", "kind": "ofertas"},
    {"name": "Google Noticias · ofertas", "url": gnews("ofertas rebajas España when:3d", "es"), "lang": "es", "kind": "ofertas"},
    {"name": "Google Noticias · consumo", "url": gnews("consumo precios España when:3d", "es"), "lang": "es", "kind": "consumo"},
    {"name": "Google Noticias · supermercados", "url": gnews("supermercados precios España when:3d", "es"), "lang": "es", "kind": "consumo"},
    {"name": "Google News · deals", "url": gnews("best deals sale when:3d", "en"), "lang": "en", "kind": "ofertas"},
    {"name": "Google News · consumer", "url": gnews("consumer prices shopping when:3d", "en"), "lang": "en", "kind": "consumo"},
    {"name": "Retail Dive", "url": "https://www.retaildive.com/feeds/news/", "lang": "en", "kind": "consumo", "optional": True},
]


# Google Noticias en español mezcla medios de Latinoamérica; Promozia en español es para España.
LATAM_RX = re.compile(r"\b(m[eé]xic\w*|argentin\w*|colombi\w*|per[uú]|chile\w*|venezol\w*|venezuela|ecuador\w*|uruguay\w*|"
                      r"paraguay\w*|bolivi\w*|guatemal\w*|hondur\w*|salvador\w*|nicaragu\w*|costa rica|panam[aá]|"
                      r"dominican\w*|puerto ric\w*|cuba\w*|rd\$|soriana|chedraui|aurrer[aá]|liverpool|coppel|elektra|"
                      r"profeco|buen fin|cdmx|canasta b[aá]sica|pesos|bogot[aá]|lima|santiago de chile|buenos aires|nea|"
                      r"walmart|sam's|caracas|frescura|quincena|aguinaldo|d[oó]lares|colones|soles|bol[ií]vares|guadalajara|"
                      r"monterrey|medell[ií]n|quito|asunci[oó]n|montevideo|misiones|pernil|rappi|best buy|mercado libre|oxxo)\b|\$\s?\d", re.I)


def is_latam(title, source):
    return bool(LATAM_RX.search("%s %s" % (title or "", source or "")))


def engine_news():
    log = []
    old = {n["id"]: n for n in load("news.json", {"news": []}).get("news", []) if n.get("id")}
    items = {}
    for f, e in read_feeds(NEWS_FEEDS, log):
        when = e["date"] or NOW
        if NOW - when > timedelta(days=4):
            continue
        title, source = e["title"], e["source"] or f["name"]
        m = re.match(r"^(.*) - ([^-]{2,60})$", title)
        if m and "google" in f["url"]:
            title, source = m.group(1).strip(), m.group(2).strip()
        if f["lang"] == "es" and is_latam(title, source):
            continue
        key = norm(title)[:80]
        nid = uid(key)
        if any(norm(x["title"])[:80] == key for x in items.values()):
            continue
        items[nid] = {"id": nid, "lang": f["lang"], "kind": f["kind"], "title": clean(title, 160), "url": e["link"],
                      "source": source, "date": when.isoformat()}
    for nid, n in old.items():
        d = parse_date(n.get("date"))
        if n.get("lang") == "es" and is_latam(n.get("title"), n.get("source")):
            continue
        if nid not in items and d and NOW - d < timedelta(days=3):
            items[nid] = n
    news = sorted(items.values(), key=lambda n: n["date"], reverse=True)
    keep, cnt = [], {}
    for n in news:
        k = (n["lang"], n["kind"])
        if cnt.get(k, 0) < 30:
            keep.append(n)
            cnt[k] = cnt.get(k, 0) + 1
    save("news.json", {"generated": NOW.isoformat(), "news": keep})
    report("noticias", "Noticias de consumo", "Consumer news", any(x["ok"] for x in log),
           "%d noticias reales con su fuente" % len(keep), "%d real news items with source" % len(keep), log)
    return keep


# ---------------------------------------------------------------- 3) gratis
FREE_FEEDS = [
    {"name": "Chollometro · Muestras gratis", "url": "https://www.chollometro.com/rss/categorias/muestras-gratis", "region": "es", "kind": "muestras"},
    {"name": "Chollometro · Totalmente gratis", "url": "https://www.chollometro.com/rss/categorias/totalmente-gratis", "region": "es", "kind": "muestras", "optional": True},
    {"name": "Hip2Save · Freebies", "url": "https://hip2save.com/category/freebies/feed/", "region": "us", "kind": "muestras"},
    {"name": "Freebie Shark", "url": "https://www.freebieshark.com/feed", "region": "us", "kind": "muestras"},
    {"name": "Craigslist NYC · free stuff", "url": "https://newyork.craigslist.org/search/zip?format=rss", "region": "us", "kind": "segunda-mano", "optional": True},
    {"name": "Craigslist LA · free stuff", "url": "https://losangeles.craigslist.org/search/zip?format=rss", "region": "us", "kind": "segunda-mano", "optional": True},
]
NOT_FREE = re.compile(r"sweepstake|giveaway|sorteo|instant win|\bwin\b|concurso", re.I)


def engine_free(offers):
    log = []
    old = {x["id"]: x for x in load("free.json", {"items": []}).get("items", [])}
    items = {}
    for f, e in read_feeds(FREE_FEEDS, log):
        title = e["title"]
        m = re.match(r"^\s*-?\d+\s*°\s*-\s*(.+)$", title)
        if m:
            title = m.group(1)
        if NOT_FREE.search(title):
            continue
        when = e["date"] or NOW
        if NOW - when > timedelta(days=12):
            continue
        fid = uid(f["region"], e["link"])
        items[fid] = {"id": fid, "region": f["region"], "kind": f["kind"], "title": clean(title, 140),
                      "what": clean(e["desc"], 220), "brand": e["merchant"], "url": e["link"],
                      "image": e["image"] if e["image"].startswith("https://") else "",
                      "source": f["name"].split(" · ")[0], "date": when.isoformat(),
                      "first_seen": old.get(fid, {}).get("first_seen", NOW.isoformat())}
    # Ofertas a 0 € de tiendas fiables del motor de precios también son gratis
    for o in FREE_FROM_OFFERS:
        items.setdefault(o["id"], o)
    removed = 0
    for fid, x in old.items():
        if fid in items:
            continue
        d = parse_date(x.get("date"))
        if d and NOW - d < timedelta(days=10):
            items[fid] = x
        else:
            removed += 1
    lst = sorted(items.values(), key=lambda x: x["date"], reverse=True)[:300]
    save("free.json", {"generated": NOW.isoformat(), "items": lst})
    n_m = sum(1 for x in lst if x["kind"] == "muestras")
    report("gratis", "Cosas gratis y muestras", "Freebies and samples", any(x["ok"] for x in log),
           "%d cosas gratis vivas (%d muestras), %d caducadas retiradas" % (len(lst), n_m, removed),
           "%d live freebies (%d samples), %d expired removed" % (len(lst), n_m, removed), log)
    return lst


# ---------------------------------------------------------------- 3b) cupones y códigos descuento
COUPON_FEEDS = [
    {"name": "Chollometro · Cupones", "url": "https://www.chollometro.com/rss/cupones", "region": "es", "kind": "pepper"},
    {"name": "Hip2Save · Coupons", "url": "https://hip2save.com/category/coupons/feed/", "region": "us", "kind": "blog", "optional": True},
]


def engine_coupons():
    log = []
    old = {x["id"]: x for x in load("coupons.json", {"items": []}).get("items", [])}
    idx = {"es": store_index("es"), "us": store_index("us")}
    items, skipped = {}, 0
    for f, e in read_feeds(COUPON_FEEDS, log):
        title = e["title"]
        m = re.match(r"^\s*-?\d+\s*°\s*-\s*(.+)$", title)
        if m:
            title = m.group(1)
        when = e["date"] or NOW
        if NOW - when > timedelta(days=10):
            continue
        merchant = e["merchant"]
        if not merchant and f["kind"] == "blog":
            mm = re.search(r"\b(?:at|@)\s+([A-Z][\w&.' ]{1,30})", title)
            merchant = mm.group(1) if mm else ""
        store = match_store(merchant, idx[f["region"]]) or match_store(title, idx[f["region"]])
        if not store:
            skipped += 1
            continue
        cid = uid(f["region"], e["link"])
        items[cid] = {"id": cid, "region": f["region"], "title": clean(title, 140), "store": store["name"],
                      "store_id": store["id"], "code": clean(e.get("code", ""), 40), "url": e["link"],
                      "image": e["image"] if e["image"].startswith("https://") else "",
                      "source": f["name"].split(" · ")[0], "date": when.isoformat(), "last_seen": NOW.isoformat()}
    for c in COUPONS_FROM_OFFERS:
        c = dict(c, last_seen=NOW.isoformat())
        items.setdefault(c["id"], c)
    removed = 0
    for cid, x in old.items():
        if cid in items:
            continue
        last = parse_date(x.get("last_seen")) or NOW
        d = parse_date(x.get("date")) or NOW
        if NOW - last < timedelta(hours=48) and NOW - d < timedelta(days=7):
            items[cid] = x
        else:
            removed += 1
    lst = sorted(items.values(), key=lambda x: x["date"], reverse=True)[:300]
    save("coupons.json", {"generated": NOW.isoformat(), "items": lst})
    n_es = sum(1 for x in lst if x["region"] == "es")
    report("cupones", "Cupones y códigos descuento", "Coupons and promo codes", any(x["ok"] for x in log) or bool(lst),
           "%d cupones vivos de tiendas fiables (%d España, %d EE. UU.), %d caducados retirados" % (len(lst), n_es, len(lst) - n_es, removed),
           "%d live coupons from trusted stores (%d Spain, %d USA), %d expired removed" % (len(lst), n_es, len(lst) - n_es, removed),
           log, skipped={"tienda_no_fiable": skipped})
    return lst


# ---------------------------------------------------------------- 6) campañas (atracción)
def nth_weekday(y, m, weekday, n):
    d = date(y, m, 1)
    d += timedelta(days=(weekday - d.weekday()) % 7)
    return d + timedelta(weeks=n - 1)


def last_weekday(y, m, weekday):
    d = date(y, m + 1, 1) - timedelta(days=1) if m < 12 else date(y, 12, 31)
    return d - timedelta(days=(d.weekday() - weekday) % 7)


def campaigns_for(y):
    thanks = nth_weekday(y, 11, 3, 4)
    bf = thanks + timedelta(days=1)
    cm = bf + timedelta(days=3)
    c = [
        ("rebajas-invierno", "es", date(y, 1, 7), "🏷️", "Rebajas de invierno", "Winter sales (Spain)", 45),
        ("san-valentin", "both", date(y, 2, 14), "💝", "San Valentín", "Valentine's Day", 1),
        ("presidents-day", "us", nth_weekday(y, 2, 0, 3), "🇺🇸", "Rebajas de Presidents' Day", "Presidents' Day sales", 1),
        ("dia-padre-es", "es", date(y, 3, 19), "👔", "Día del Padre", "Father's Day (Spain)", 1),
        ("dia-madre-es", "es", nth_weekday(y, 5, 6, 1), "💐", "Día de la Madre", "Mother's Day (Spain)", 1),
        ("mothers-day-us", "us", nth_weekday(y, 5, 6, 2), "💐", "Día de la Madre (EE. UU.)", "Mother's Day", 1),
        ("memorial-day", "us", last_weekday(y, 5, 0), "🇺🇸", "Rebajas de Memorial Day", "Memorial Day sales", 1),
        ("fathers-day-us", "us", nth_weekday(y, 6, 6, 3), "👔", "Día del Padre (EE. UU.)", "Father's Day", 1),
        ("rebajas-verano", "es", date(y, 7, 1), "☀️", "Rebajas de verano", "Summer sales (Spain)", 60),
        ("july-4", "us", date(y, 7, 4), "🎆", "Rebajas del 4 de julio", "4th of July sales", 1),
        ("labor-day", "us", nth_weekday(y, 9, 0, 1), "🇺🇸", "Rebajas de Labor Day", "Labor Day sales", 1),
        ("halloween", "both", date(y, 10, 31), "🎃", "Halloween", "Halloween", 1),
        ("singles-day", "both", date(y, 11, 11), "🛍️", "Singles Day 11.11", "Singles Day 11.11", 1),
        ("black-friday", "both", bf, "🖤", "Black Friday", "Black Friday", 1),
        ("cyber-monday", "both", cm, "💻", "Cyber Monday", "Cyber Monday", 1),
        ("navidad", "both", date(y, 12, 25), "🎄", "Navidad", "Christmas", 1),
        ("reyes", "es", date(y, 1, 6), "👑", "Reyes Magos", "Three Kings Day (Spain)", 1),
    ]
    return [{"id": "%s-%d" % (a, y), "region": r, "date": d.isoformat(), "days": dur, "emoji": em,
             "name_es": es, "name_en": en} for a, r, d, em, es, en, dur in c]


def engine_campaigns():
    today = NOW.date()
    allc = campaigns_for(today.year) + campaigns_for(today.year + 1)
    upcoming = []
    for c in allc:
        start = date.fromisoformat(c["date"])
        end = start + timedelta(days=c["days"] - 1)
        if end >= today and start <= today + timedelta(days=370):
            c["live"] = start <= today <= end
            upcoming.append(c)
    upcoming.sort(key=lambda c: c["date"])
    save("campaigns.json", {"generated": NOW.isoformat(),
                            "rule": "Fechas calculadas por calendario oficial y costumbre comercial de cada país",
                            "campaigns": upcoming})
    nxt = upcoming[0] if upcoming else None
    report("atraccion", "Atracción del cliente", "Customer attraction", True,
           "Calendario con %d campañas y cuenta atrás. Próxima: %s" % (len(upcoming), nxt["name_es"] if nxt else "—"),
           "Calendar with %d campaigns and countdowns. Next: %s" % (len(upcoming), nxt["name_en"] if nxt else "—"))
    return upcoming


# ---------------------------------------------------------------- 5) diseño
def engine_design(campaigns):
    md = (NOW.month, NOW.day)
    themes = [
        ((11, 20), (12, 2), "blackfriday", "🖤", "#111111",
         "Semana de Black Friday y Cyber Monday: ofertas reales de tiendas fiables",
         "Black Friday & Cyber Monday week: real deals from trusted stores"),
        ((12, 3), (12, 31), "navidad", "🎄", "#b3261e",
         "Regalos de Navidad al mejor precio real", "Christmas gifts at the real best price"),
        ((1, 1), (1, 6), "reyes", "👑", "#b3261e",
         "Reyes Magos: últimas ofertas reales", "Last real deals of the holidays"),
        ((1, 7), (2, 13), "rebajas", "🏷️", "#e0453a",
         "Rebajas de invierno: comprobamos si la rebaja es de verdad", "Winter sales: we check if the discount is real"),
        ((2, 1), (2, 14), "sanvalentin", "💝", "#d63384", "San Valentín: regalos reales al mejor precio",
         "Valentine's: real gifts at the best price"),
        ((7, 1), (8, 31), "verano", "☀️", "#e08a00", "Rebajas de verano y viajes al mejor precio",
         "Summer sales and travel at the best price"),
    ]
    pick = ("normal", "✨", "#c9a227", "Ofertas reales de tiendas fiables, actualizadas cada día",
            "Real deals from trusted stores, updated every day")
    for a, b, *rest in themes:
        if a <= md <= b:
            pick = tuple(rest)
            break
    live = [c for c in campaigns if c.get("live")]
    design = {"generated": NOW.isoformat(), "theme": pick[0], "emoji": pick[1], "highlight": pick[2],
              "banner_es": pick[3], "banner_en": pick[4],
              "live_campaign": live[0]["id"] if live else None,
              "palette": {"gold": "#c9a227", "gold_light": "#e6c55a", "white": "#ffffff", "ink": "#1d1a14"}}
    save("design.json", design)
    report("diseno", "Diseño", "Design", True,
           "Tema de temporada «%s» aplicado (blanco y dorado, modo día y noche)" % pick[0],
           "Seasonal theme «%s» applied (white & gold, day and night mode)" % pick[0])
    return design


# ---------------------------------------------------------------- 4) escaparate
def engine_showcase(offers, free, news):
    day = NOW.date().toordinal()
    out = {"generated": NOW.isoformat()}
    for region in ("es", "us"):
        ro = [o for o in offers if o["region"] == region]
        hot = sorted(ro, key=lambda o: (o.get("temp") or 0, o["published"]), reverse=True)
        featured = hot[:12]
        per_menu = {}
        for o in hot:
            if o["menu"] in ("otros",):
                continue
            per_menu.setdefault(o["menu"], [])
            if len(per_menu[o["menu"]]) < 4:
                per_menu[o["menu"]].append(o["id"])
        fr = [x for x in free if x["region"] == region]
        # rotación diaria para que la portada cambie cada día
        if featured:
            k = day % len(featured)
            featured = featured[k:] + featured[:k]
        out[region] = {"featured": [o["id"] for o in featured], "per_menu": per_menu,
                       "free": [x["id"] for x in fr[:6]],
                       "stores_live": sorted({o["store"] for o in ro})}
    save("showcase.json", out)
    report("escaparate", "Escaparate digital", "Digital showcase", True,
           "Portada montada: %d destacados en España y %d en EE. UU." % (len(out["es"]["featured"]), len(out["us"]["featured"])),
           "Home built: %d featured in Spain and %d in the USA" % (len(out["es"]["featured"]), len(out["us"]["featured"])))
    return out


# ---------------------------------------------------------------- 7) marketing
def engine_marketing(offers, campaigns):
    def countdown(c, lang):
        d = (date.fromisoformat(c["date"]) - NOW.date()).days
        name = c["name_es"] if lang == "es" else c["name_en"]
        if d <= 0:
            return ("%s ¡%s es hoy!" if lang == "es" else "%s %s is today!") % (c["emoji"], name)
        if d == 1:
            return ("%s ¡Mañana es %s!" if lang == "es" else "%s %s is tomorrow!") % (c["emoji"], name)
        return ("%s Faltan %d días para %s" if lang == "es" else "%s %d days to %s") % (c["emoji"], d, name)

    posts = {}
    for region, lang in (("es", "es"), ("us", "en")):
        cs = [c for c in campaigns if c["region"] in (region, "both")]
        top = sorted([o for o in offers if o["region"] == region], key=lambda o: (o.get("temp") or 0), reverse=True)[:3]
        lines = []
        for o in top:
            p = ("%.2f €" % o["price"]) if (o["price"] and region == "es") else (("$%.2f" % o["price"]) if o["price"] else "")
            lines.append("• %s%s · %s" % (o["title"][:80], (" — " + p) if p else "", o["store"]))
        head = countdown(cs[0], lang) if cs else ""
        if lang == "es":
            text = "%s\n\n🔥 Ofertas reales de hoy en tiendas fiables:\n%s\n\n📡 Todas aquí 👉 %s" % (head, "\n".join(lines), SITE)
        else:
            text = "%s\n\n🔥 Today's real deals from trusted stores:\n%s\n\n📡 See them all 👉 %s" % (head, "\n".join(lines), SITE)
        posts[lang] = text.strip() if lines else ""
    payload = {"date": NOW.date().isoformat(), "post_es": posts.get("es", ""), "post_en": posts.get("en", ""),
               "hashtags_es": "#ofertas #chollos #ahorro #consumo", "hashtags_en": "#deals #savings #shopping"}
    save("marketing.json", payload)
    ready = bool(payload["post_es"] or payload["post_en"])
    report("marketing", "Marketing", "Marketing", ready,
           "Publicación del día lista para redes (español e inglés)" if ready else "Sin ofertas suficientes para la publicación de hoy",
           "Today's social post ready (Spanish and English)" if ready else "Not enough deals for today's post")
    return payload


def main():
    offers = engine_offers()
    news = engine_news()
    free = engine_free(offers)
    engine_coupons()
    campaigns = engine_campaigns()
    engine_design(campaigns)
    engine_showcase(offers, free, news)
    engine_marketing(offers, campaigns)
    save("engines.json", {"generated": NOW.isoformat(), "engines": REPORT})
    for r in REPORT:
        print(("OK  " if r["ok"] else "ERR ") + r["name_es"] + ": " + r["summary_es"])
        for s in r["sources"]:
            print("      ", s)


if __name__ == "__main__":
    main()
