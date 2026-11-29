#!/usr/bin/env python3
"""
Rastreador de Precios - Publicación diaria automática y gratuita.

Cada día elige UNA publicación:
  1) el mejor chollo real nuevo (de data/deals.json), o
  2) si no hay chollo nuevo, un consejo de ahorro (data/social_tips.json).
y la publica en español y en inglés en cada red que tenga sus claves guardadas
como secretos de GitHub (si faltan, esa red se salta sin error):

  Telegram   TELEGRAM_BOT_TOKEN, TELEGRAM_CHANNEL_ES, TELEGRAM_CHANNEL_EN
  Facebook   FB_PAGE_ID, FB_PAGE_TOKEN
  Instagram  IG_USER_ID, FB_PAGE_TOKEN
  Pinterest  PINTEREST_TOKEN, PINTEREST_BOARD_ID

Además avisa cada día a Bing (y otros buscadores) con IndexNow, que es gratis
y no necesita cuenta.
Solo librería estándar.
"""

import json
import os
import urllib.parse
import urllib.request
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
SITE = os.environ.get("SITE_URL", "https://ivanjalda.github.io/Rastreador-de-Precios/").rstrip("/") + "/"
INDEXNOW_KEY = "758161c39ccc15bedb90c902911d5baa"
GRAPH = "https://graph.facebook.com/v21.0"


def load(name, default):
    path = os.path.join(DATA, name)
    if not os.path.exists(path):
        return default
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def save(name, payload):
    with open(os.path.join(DATA, name), "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=2)
        fh.write("\n")


def post_form(url, fields, headers=None):
    req = urllib.request.Request(url, data=urllib.parse.urlencode(fields).encode(),
                                 method="POST", headers=headers or {})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode() or "{}")


def post_json(url, payload, headers=None):
    h = {"Content-Type": "application/json"}
    h.update(headers or {})
    req = urllib.request.Request(url, data=json.dumps(payload).encode(), method="POST", headers=h)
    with urllib.request.urlopen(req, timeout=30) as resp:
        body = resp.read().decode()
        return json.loads(body) if body else {"status": resp.status}


def money(v, cur):
    return ("%.2f $" if cur == "USD" else "%.2f €") % v


def pick_post(state):
    deals = load("deals.json", {"deals": []}).get("deals", [])
    posted = set(state.get("posted_deals", []))
    for d in deals:
        key = "%s|%s" % (d["id"], d["best"]["price"])
        if key in posted or not d.get("saving_pct") or not d.get("image"):
            continue
        b = d["best"]
        flag = "🇺🇸" if d.get("region") == "us" else "🇪🇸"
        badges = " · ".join(d.get("badges", []))
        es = ("%s 🔥 %s\n💶 %s en %s\n📉 %d%% por debajo de su precio medio real de 90 días\n%s\n\n"
              "Más ofertas reales y verificadas 👉 %s" % (flag, d["name"], money(b["price"], b["currency"]),
                                                          b["store_name"], round(d["saving_pct"]), badges, SITE))
        en = ("%s 🔥 %s\n💶 %s at %s\n📉 %d%% below its real 90-day average price\n\n"
              "More real, verified deals 👉 %s" % (flag, d["name"], money(b["price"], b["currency"]),
                                                  b["store_name"], round(d["saving_pct"]), SITE))
        return {"kind": "deal", "key": key, "title": d["name"][:95], "image": d["image"],
                "link": b["url"], "es": es, "en": en}

    # Publicación del motor de marketing: ofertas reales de hoy + cuenta atrás de la próxima campaña
    mk = load("marketing.json", {})
    today = datetime.now(timezone.utc).date().isoformat()
    if mk.get("date") == today and (mk.get("post_es") or mk.get("post_en")):
        es = (mk.get("post_es") or mk.get("post_en")) + "\n\n" + mk.get("hashtags_es", "")
        en = (mk.get("post_en") or mk.get("post_es")) + "\n\n" + mk.get("hashtags_en", "")
        return {"kind": "marketing", "key": "mk-" + today, "title": es.split("\n")[0][:95],
                "image": SITE + "assets/post_es.png", "image_en": SITE + "assets/post_en.png", "link": SITE,
                "es": es.strip(), "en": en.strip()}

    tips = load("social_tips.json", {"tips": []}).get("tips", [])
    if not tips:
        return None
    i = state.get("next_tip", 0) % len(tips)
    t = tips[i]
    state["next_tip"] = i + 1
    return {"kind": "tip", "key": "tip-%d" % i, "title": t["title_es"][:95],
            "image": SITE + "assets/post_es.png", "image_en": SITE + "assets/post_en.png", "link": SITE,
            "es": "💡 %s\n\n%s\n\n📡 Rastreador de Precios: ofertas reales, no falsas rebajas 👉 %s" % (t["title_es"], t["text_es"], SITE),
            "en": "💡 %s\n\n%s\n\n📡 Price Tracker: real deals, not fake sales 👉 %s" % (t["title_en"], t["text_en"], SITE)}


def run():
    state = load("social_state.json", {"next_tip": 0, "posted_deals": []})
    log = load("social_log.json", {"runs": []})
    post = pick_post(state)
    results = {}
    env = os.environ.get

    if post:
        img_en = post.get("image_en", post["image"])
        # Telegram (canales en español e inglés)
        tok = env("TELEGRAM_BOT_TOKEN", "").strip()
        for lang, chan, img in (("es", env("TELEGRAM_CHANNEL_ES", ""), post["image"]),
                                ("en", env("TELEGRAM_CHANNEL_EN", ""), img_en)):
            if tok and chan.strip():
                try:
                    r = post_form("https://api.telegram.org/bot%s/sendPhoto" % tok,
                                  {"chat_id": chan.strip(), "photo": img, "caption": post[lang][:1000]})
                    results["telegram_" + lang] = "ok" if r.get("ok") else str(r)[:200]
                except Exception as exc:  # noqa: BLE001
                    results["telegram_" + lang] = "error: %s" % exc
        # Facebook (página)
        page, ptok = env("FB_PAGE_ID", "").strip(), env("FB_PAGE_TOKEN", "").strip()
        if page and ptok:
            try:
                r = post_form("%s/%s/photos" % (GRAPH, page),
                              {"url": post["image"], "caption": post["es"] + "\n\n— — —\n\n" + post["en"], "access_token": ptok})
                results["facebook"] = "ok" if r.get("id") else str(r)[:200]
            except Exception as exc:  # noqa: BLE001
                results["facebook"] = "error: %s" % exc
        # Instagram (cuenta profesional unida a la página)
        ig = env("IG_USER_ID", "").strip()
        if ig and ptok:
            try:
                c = post_form("%s/%s/media" % (GRAPH, ig),
                              {"image_url": post["image"], "caption": (post["es"] + "\n\n" + post["en"])[:2100], "access_token": ptok})
                r = post_form("%s/%s/media_publish" % (GRAPH, ig), {"creation_id": c["id"], "access_token": ptok})
                results["instagram"] = "ok" if r.get("id") else str(r)[:200]
            except Exception as exc:  # noqa: BLE001
                results["instagram"] = "error: %s" % exc
        # Pinterest
        pin_tok, board = env("PINTEREST_TOKEN", "").strip(), env("PINTEREST_BOARD_ID", "").strip()
        if pin_tok and board:
            try:
                r = post_json("https://api.pinterest.com/v5/pins", {
                    "board_id": board, "title": post["title"], "link": post["link"],
                    "description": post["es"][:490],
                    "media_source": {"source_type": "image_url", "url": post["image"]},
                }, {"Authorization": "Bearer " + pin_tok})
                results["pinterest"] = "ok" if r.get("id") else str(r)[:200]
            except Exception as exc:  # noqa: BLE001
                results["pinterest"] = "error: %s" % exc

        if post["kind"] == "deal":
            state["posted_deals"] = (state.get("posted_deals", []) + [post["key"]])[-500:]

    # Bing y otros buscadores: aviso diario gratuito
    host = urllib.parse.urlparse(SITE).netloc
    try:
        post_json("https://api.indexnow.org/indexnow", {
            "host": host, "key": INDEXNOW_KEY,
            "keyLocation": SITE + INDEXNOW_KEY + ".txt",
            "urlList": [SITE, SITE + "#moda", SITE + "#tecnologia", SITE + "#supermercado", SITE + "#belleza", SITE + "#viajes"],
        })
        results["indexnow_bing"] = "ok"
    except Exception as exc:  # noqa: BLE001
        results["indexnow_bing"] = "error: %s" % exc

    log["runs"] = (log.get("runs", []) + [{
        "date": datetime.now(timezone.utc).isoformat(),
        "post": post["key"] if post else None, "results": results}])[-60:]
    save("social_state.json", state)
    save("social_log.json", log)
    print(json.dumps(log["runs"][-1], ensure_ascii=False))


if __name__ == "__main__":
    run()
