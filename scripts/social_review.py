#!/usr/bin/env python3
"""
Promozia - Revisión automática de cada publicación ANTES de enseñarla o publicarla.

Comprueba:
  - que la imagen carga y, si es de promozia.com, que es una imagen oficial con el
    logo de Promozia (lista de huellas en data/brand_images.json);
  - que el texto está en español y en inglés y nombra a Promozia;
  - que no queda el nombre antiguo («Rastreador de Precios» / «Price Tracker»);
  - que todos los enlaces van a promozia.com o a una tienda real de la lista y funcionan;
  - que cada precio o descuento sale tal cual de los datos de la web (nunca inventado);
  - que no aparece ninguna otra marca del dueño (aislamiento total entre negocios);
  - que no se repite nada publicado o pendiente en los últimos 14 días;
  - que cada texto cabe en el límite de cada red.

Devuelve una lista de motivos en español sencillo: vacía = todo correcto.
Solo librería estándar.
"""

import hashlib
import re
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta

UA = "Mozilla/5.0 (compatible; PromoziaBot/1.0; +https://promozia.com/)"
DUP_DAYS = 14

# Otras marcas del mismo dueño: NUNCA pueden salir en una publicación de Promozia.
OTHER_BRANDS = [
    ("DAZMOND", r"dazmond"),
    ("DAZ Premium Fit", r"daz[\s._-]*premium[\s._-]*fit"),
    ("DAZ Performance", r"daz[\s._-]*performance"),
    ("Valmont", r"valmont"),
    ("Nexus", r"nexus"),
    ("Equity Intrinsic", r"equity[\s._-]*intrinsic"),
    ("NichoPro", r"nicho[\s._-]*pro"),
    ("LinguaTurbo", r"lingua[\s._-]*turbo"),
    ("VisaGlobo", r"visa[\s._-]*globo"),
    ("Aurora Alma", r"aurora[\s._-]*alma"),
    ("SingVoz", r"sing[\s._-]*voz"),
    ("SportEVLab", r"sport[\s._-]*ev[\s._-]*lab"),
    ("RealTribu", r"real[\s._-]*tribu"),
    ("LotoPulse", r"loto[\s._-]*pulse"),
    ("Study Analytic", r"study[\s._-]*analytic"),
]
OLD_BRAND = re.compile(r"rastreador[\s_-]*de[\s_-]*precios|price[\s_-]*tracker", re.I)

# Límites de cada red (caracteres)
LIMITS = {
    "telegram_es": 1024, "telegram_en": 1024,   # pie de foto de Telegram
    "facebook": 63206,                           # texto de una foto en página de Facebook
    "instagram": 2200,                           # pie de foto de Instagram
    "pinterest_title": 100, "pinterest_desc": 500,
}
IG_MAX_HASHTAGS = 30

ES_WORDS = {"de", "la", "el", "en", "para", "los", "las", "y", "por", "con", "aquí", "ofertas", "precio",
            "ahorro", "hoy", "tiendas", "más", "días", "consejo", "compra", "siempre", "que", "una", "un"}
EN_WORDS = {"the", "of", "to", "and", "for", "at", "in", "deals", "price", "today", "stores", "more",
            "days", "see", "all", "real", "your", "with", "always", "a", "is", "from"}

URL_RE = re.compile(r"https?://[^\s<>\"')\]]+", re.I)
MONEY_RES = [
    (re.compile(r"(?<![\d.,])(\d+(?:[.,]\d{1,2})?)\s?€"), "EUR"),
    (re.compile(r"\$\s?(\d+(?:[.,]\d{1,2})?)(?![\d])"), "USD"),
    (re.compile(r"(?<![\d.,$])(\d+(?:[.,]\d{1,2})?)\s\$"), "USD"),
]
PCT_RE = re.compile(r"(?<![\d.,])(\d+(?:[.,]\d+)?)\s?%")
ROBOT_BLOCK = {401, 403, 429, 503}   # tiendas grandes que bloquean robots: la página existe


# ---------------------------------------------------------------- utilidades
def rebrand_text(text):
    """Cambia cualquier resto del nombre antiguo por «Promozia»."""
    return OLD_BRAND.sub("Promozia", text or "")


def norm(text):
    t = unicodedata.normalize("NFKC", text or "").lower()
    return re.sub(r"\s+", " ", t).strip()


def text_hash(post):
    return hashlib.sha1((norm(post.get("es")) + "||" + norm(post.get("en"))).encode("utf-8")).hexdigest()


def shorten_lines(text, limit):
    """Recorta por líneas completas (sin cortar palabras) para que quepa en `limit`."""
    if len(text) <= limit:
        return text
    lines = text.split("\n")
    tail = [ln for ln in lines if "promozia.com" in ln.lower()][-1:]
    out = []
    for ln in lines:
        if ln in tail:
            continue
        cand = "\n".join(out + [ln] + tail)
        if len(cand) > limit:
            break
        out.append(ln)
    res = "\n".join(out + tail).strip()
    return res[:limit]


def captions(post):
    """Textos exactos que recibe cada red. El publicador usa ESTOS mismos textos."""
    es, en = post.get("es", ""), post.get("en", "")
    return {
        "telegram_es": es,
        "telegram_en": en,
        "facebook": es + "\n\n— — —\n\n" + en,
        "instagram": es + "\n\n" + en,
        "pinterest_title": post.get("title", ""),
        "pinterest_desc": shorten_lines(es, LIMITS["pinterest_desc"]),
    }


def host_of(url):
    h = (urllib.parse.urlparse(url).hostname or "").lower()
    return h[4:] if h.startswith("www.") else h


def http_fetch(url, method="GET", timeout=20):
    """Devuelve (código, tipo de contenido, bytes). Código 0 = no se pudo conectar."""
    req = urllib.request.Request(url, method=method, headers={"User-Agent": UA, "Accept": "*/*"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read(5_000_000) if method == "GET" else b""
            return resp.status, resp.headers.get("Content-Type", ""), body
    except urllib.error.HTTPError as exc:
        return exc.code, exc.headers.get("Content-Type", "") if exc.headers else "", b""
    except Exception:  # noqa: BLE001
        return 0, "", b""


def _num(s):
    return round(float(s.replace(",", ".")), 2)


def offer_line(o, region):
    """Misma línea que escribe el motor de marketing (scripts/engines.py, engine_marketing)."""
    if o.get("price") and region == "es":
        p = "%.2f €" % o["price"]
    elif o.get("price"):
        p = "$%.2f" % o["price"]
    else:
        p = ""
    return "• %s%s · %s" % (o["title"][:80], (" — " + p) if p else "", o["store"])


def store_domains(stores_directory, stores, deals):
    doms = set()
    for region in ("es", "us"):
        for s in (stores_directory or {}).get(region, []) or []:
            if s.get("url"):
                doms.add(host_of(s["url"]))
    for s in (stores or {}).get("stores", []) or []:
        if s.get("url"):
            doms.add(host_of(s["url"]))
    for d in (deals or {}).get("deals", []) or []:
        for o in [d.get("best") or {}] + list(d.get("offers") or []):
            if o.get("url"):
                doms.add(host_of(o["url"]))
    return {d for d in doms if d}


def _domain_ok(host, allowed):
    return any(host == d or host.endswith("." + d) for d in allowed)


# ---------------------------------------------------------------- revisión
def review(post, ctx):
    """
    ctx: site, offers (lista), deals (dict), brand_hashes (set), store_domains (set),
         history (lista de publicaciones guardadas), vetoed_keys (set), legacy_keys (lista (fecha, clave)),
         now (datetime con zona), fetch (función como http_fetch), exclude_id (opcional)
    """
    reasons = []
    fetch = ctx.get("fetch") or http_fetch
    site_host = host_of(ctx["site"])
    es, en, title = post.get("es", ""), post.get("en", ""), post.get("title", "")
    caps = captions(post)
    all_text = "\n".join([es, en, title, post.get("link", ""), post.get("image", ""), post.get("image_en", "")])

    # 1) Nombre de la marca
    if OLD_BRAND.search(all_text):
        reasons.append("todavía aparece el nombre antiguo (Rastreador de Precios / Price Tracker)")
    if "promozia" not in es.lower() or "promozia" not in en.lower():
        reasons.append("el texto no nombra a Promozia en los dos idiomas")

    # 2) Aislamiento: ninguna otra marca del dueño
    for name, pat in OTHER_BRANDS:
        if re.search(r"(?<![a-z0-9])" + pat + r"(?![a-z0-9])", all_text, re.I):
            reasons.append("menciona otra marca tuya (%s); cada negocio va por separado" % name)

    # 3) Español e inglés
    wes = set(re.findall(r"[a-záéíóúñü]+", es.lower()))
    wen = set(re.findall(r"[a-záéíóúñü]+", en.lower()))
    if not es.strip() or not en.strip() or norm(es) == norm(en):
        reasons.append("falta el texto en español o en inglés")
    else:
        if len(wes & ES_WORDS) < 2:
            reasons.append("el texto en español no parece estar en español")
        if len(wen & EN_WORDS) < 2:
            reasons.append("el texto en inglés no parece estar en inglés")

    # 4) Límites de cada red
    for k, lim in LIMITS.items():
        if len(caps[k]) > lim:
            reasons.append("el texto es demasiado largo para %s (%d de %d letras)" % (k.split("_")[0].capitalize(), len(caps[k]), lim))
    if len(re.findall(r"#\w+", caps["instagram"])) > IG_MAX_HASHTAGS:
        reasons.append("demasiadas etiquetas # para Instagram (máximo 30)")
    if not title.strip():
        reasons.append("la publicación no tiene título")

    # 5) Precios y descuentos: solo los que vienen de los datos de la web
    reasons += _check_prices(post, ctx)

    # 6) Enlaces: solo promozia.com o tiendas reales, y que funcionen
    urls = set(u.rstrip(".,;:!?") for u in URL_RE.findall(es + "\n" + en))
    if post.get("link"):
        urls.add(post["link"])
    allowed = set(ctx.get("store_domains") or set())
    checked = 0
    for u in sorted(urls):
        h = host_of(u)
        is_site = h == site_host or h.endswith("." + site_host)
        if not is_site and not _domain_ok(h, allowed):
            reasons.append("hay un enlace que no es de Promozia ni de una tienda de confianza (%s)" % h)
            continue
        if checked >= 8:
            continue
        checked += 1
        code, _, _ = fetch(u, "HEAD")
        if code in (0, 405) or (code >= 400 and code not in ROBOT_BLOCK) or (is_site and code >= 400):
            code, _, _ = fetch(u, "GET")
        ok = 200 <= code < 400 or (not is_site and code in ROBOT_BLOCK)
        if not ok:
            reasons.append("un enlace no funciona (%s, código %s)" % (h, code or "sin respuesta"))

    # 7) Imagen: que cargue y lleve el logo cuando es nuestra
    imgs = [post.get("image", "")]
    if post.get("image_en") and post.get("image_en") != post.get("image"):
        imgs.append(post["image_en"])
    for img in imgs:
        if not img:
            reasons.append("la publicación no tiene imagen")
            continue
        code, ctype, body = fetch(img, "GET")
        if code != 200 or not ctype.lower().startswith("image/") or len(body) < 1000:
            reasons.append("la imagen no carga bien (código %s)" % (code or "sin respuesta"))
            continue
        h = host_of(img)
        if h == site_host or h.endswith("." + site_host):
            if hashlib.sha256(body).hexdigest() not in ctx.get("brand_hashes", set()):
                reasons.append("la imagen no es la oficial con el logo de Promozia")
        else:
            deal = _deal_for(post, ctx)
            if post.get("kind") != "deal" or not deal or deal.get("image") != img:
                reasons.append("la imagen no viene ni de Promozia ni del producto de la oferta")

    # 8) Sin repetir en 14 días
    reasons += _check_duplicates(post, ctx)

    # sin repetidos, en el mismo orden
    seen, out = set(), []
    for r in reasons:
        if r not in seen:
            seen.add(r)
            out.append(r)
    return out


def _deal_for(post, ctx):
    for d in (ctx.get("deals") or {}).get("deals", []) or []:
        if d.get("id") == post.get("deal_id"):
            return d
    return None


def _check_prices(post, ctx):
    reasons = []
    kind = post.get("kind")
    allowed_money, allowed_pct = set(), set()
    texts = {"es": post.get("es", ""), "en": post.get("en", ""), "title": post.get("title", "")}

    if kind == "deal":
        d = _deal_for(post, ctx)
        if not d:
            return ["la oferta ya no está en los datos de la web (precio sin comprobar)"]
        b = d.get("best") or {}
        allowed_money.add((_num("%.2f" % b.get("price", 0)), b.get("currency")))
        if d.get("saving_pct") is not None:
            allowed_pct.add(float(round(d["saving_pct"])))
        # el nombre del producto es dato de la web: sus cifras no cuentan como inventadas
        for k in texts:
            texts[k] = texts[k].replace(d.get("name", "") or "\0", "").replace((d.get("name") or "")[:95] or "\0", "")
    elif kind == "marketing":
        offers = ctx.get("offers") or []
        for lang, region in (("es", "es"), ("en", "us")):
            valid = {offer_line(o, region) for o in offers if o.get("region") == region}
            kept = []
            for ln in texts[lang].split("\n"):
                if ln.startswith("• "):
                    if ln not in valid:
                        reasons.append("un precio u oferta no coincide con los datos de la web («%s»)" % ln[2:50])
                    continue  # línea comprobada contra los datos
                kept.append(ln)
            texts[lang] = "\n".join(kept)
        # el título es la primera línea (cuenta atrás), sin precios
    # consejos y resto: no se permite ningún precio ni descuento suelto

    for k, t in texts.items():
        for rx, cur in MONEY_RES:
            for m in rx.finditer(t):
                if (_num(m.group(1)), cur) not in allowed_money:
                    reasons.append("aparece un precio que no está en los datos de la web (%s)" % m.group(0).strip())
        for m in PCT_RE.finditer(t):
            if _num(m.group(1)) not in allowed_pct:
                reasons.append("aparece un descuento que no está en los datos de la web (%s)" % m.group(0).strip())
    return reasons


def _parse_dt(s):
    try:
        return datetime.fromisoformat(s)
    except Exception:  # noqa: BLE001
        return None


def _check_duplicates(post, ctx):
    now = ctx["now"]
    since = now - timedelta(days=DUP_DAYS)
    key, h = post.get("key"), text_hash(post)
    if key in (ctx.get("vetoed_keys") or set()):
        return ["esta publicación ya la cancelaste con el botón; no se vuelve a proponer"]
    for it in ctx.get("history") or []:
        if it.get("id") and it.get("id") == ctx.get("exclude_id"):
            continue
        if it.get("status") not in ("pendiente", "publicada"):
            continue
        at = _parse_dt(it.get("created", ""))
        if not at or at < since:
            continue
        if it.get("key") == key or it.get("hash") == h:
            return ["es repetida: ya se publicó o está esperando en los últimos 14 días"]
    for at_s, k in ctx.get("legacy_keys") or []:
        at = _parse_dt(at_s)
        if at and at >= since and k == key:
            return ["es repetida: ya se publicó en los últimos 14 días"]
    return []
