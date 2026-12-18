#!/usr/bin/env python3
"""
Promozia - Publicación diaria automática, con revisión y botón «No publicar».

Cómo funciona (todo gratis y automático):
  1) Cada día se prepara UNA publicación: el mejor chollo real nuevo (data/deals.json),
     o la publicación del motor de marketing (data/marketing.json), o un consejo de ahorro.
  2) REVISIÓN automática (scripts/social_review.py): imagen con logo, español e inglés,
     enlaces que funcionan, precios iguales a los de la web, ninguna otra marca del dueño,
     nada repetido en 14 días y textos que caben en cada red.
       - Si falla: NO se publica y llega a Telegram un mensaje corto con el motivo.
       - Si pasa: llega a Telegram la vista previa con UN botón «🚫 No publicar».
  3) Si en 2 horas nadie pulsa el botón, las siguientes ejecuciones programadas la publican
     solas. Si se pulsa, queda cancelada para siempre y el mensaje cambia a «Cancelada».
  4) Después de publicar llega un aviso corto con los enlaces (agrupado, máximo 10).

Uso:
  python scripts/social_poster.py              -> lee el botón, publica lo vencido y prepara la de hoy
  python scripts/social_poster.py --solo-cola  -> solo lee el botón y publica lo vencido

Secretos de GitHub (si falta alguno, esa red se salta sin error):
  Aviso al dueño  TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID
  Telegram        TELEGRAM_CHANNEL_ES, TELEGRAM_CHANNEL_EN
  Facebook        FB_PAGE_ID, FB_PAGE_TOKEN
  Instagram       IG_USER_ID, FB_PAGE_TOKEN
  Pinterest       PINTEREST_TOKEN, PINTEREST_BOARD_ID

Además avisa cada día a Bing (y otros buscadores) con IndexNow (gratis, sin cuenta).
Solo librería estándar.
"""

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
import uuid
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import social_review as rv  # noqa: E402

try:  # motor de viralidad (opcional: si no hay datos reales o falla, todo sigue igual que antes)
    import viralidad as vi  # noqa: E402
except Exception:  # noqa: BLE001
    vi = None

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("SOCIAL_DATA_DIR") or os.path.join(ROOT, "data")
SITE = os.environ.get("SITE_URL", "https://promozia.com/").rstrip("/") + "/"
INDEXNOW_KEY = "758161c39ccc15bedb90c902911d5baa"
GRAPH = "https://graph.facebook.com/v21.0"
VETO_HOURS = 2
MAX_PUBLISH_PER_RUN = 10
VETO_PREFIX = "pzv:"

try:
    from zoneinfo import ZoneInfo
    TZ_ES = ZoneInfo("Europe/Madrid")
except Exception:  # noqa: BLE001
    TZ_ES = timezone(timedelta(hours=1))


def now_utc():
    return datetime.now(timezone.utc)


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


def get_json(url):
    with urllib.request.urlopen(urllib.request.Request(url), timeout=30) as resp:
        return json.loads(resp.read().decode() or "{}")


def money(v, cur):
    return ("%.2f $" if cur == "USD" else "%.2f €") % v


def env(name):
    return os.environ.get(name, "").strip()


# ---------------------------------------------------------------- Telegram (dueño)
def tg(method, params):
    """Llama a la API de Telegram con el bot. Devuelve el JSON (o {'ok': False})."""
    tok = env("TELEGRAM_BOT_TOKEN")
    if not tok:
        return {"ok": False, "description": "sin token"}
    fields = {k: (json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else v)
              for k, v in params.items()}
    try:
        return post_form("https://api.telegram.org/bot%s/%s" % (tok, method), fields)
    except urllib.error.HTTPError as exc:
        try:
            return json.loads(exc.read().decode() or "{}") or {"ok": False, "error_code": exc.code}
        except Exception:  # noqa: BLE001
            return {"ok": False, "error_code": exc.code}
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "description": str(exc)[:200]}


def owner_ready():
    return bool(env("TELEGRAM_BOT_TOKEN") and env("TELEGRAM_CHAT_ID"))


def tell_owner(text):
    if not owner_ready():
        print("Aviso (sin Telegram):", text)
        return None
    r = tg("sendMessage", {"chat_id": env("TELEGRAM_CHAT_ID"), "text": text[:4000],
                           "disable_web_page_preview": "true"})
    return r


def es_time(dt):
    return dt.astimezone(TZ_ES).strftime("%d/%m a las %H:%M")


# ---------------------------------------------------------------- redes configuradas
def platforms():
    out = []
    if env("TELEGRAM_BOT_TOKEN") and (env("TELEGRAM_CHANNEL_ES") or env("TELEGRAM_CHANNEL_EN")):
        out.append("Telegram")
    if env("FB_PAGE_ID") and env("FB_PAGE_TOKEN"):
        out.append("Facebook")
    if env("IG_USER_ID") and env("FB_PAGE_TOKEN"):
        out.append("Instagram")
    if env("PINTEREST_TOKEN") and env("PINTEREST_BOARD_ID"):
        out.append("Pinterest")
    return out


# ---------------------------------------------------------------- cola
def load_queue():
    q = load("social_queue.json", {})
    q.setdefault("items", [])
    q.setdefault("vetoed_keys", [])
    q.setdefault("telegram_offset", 0)
    return q


def prune_queue(q):
    limit = now_utc() - timedelta(days=60)
    keep = []
    for it in q["items"]:
        at = rv._parse_dt(it.get("created", "")) or now_utc()
        if it.get("status") == "pendiente" or at >= limit:
            keep.append(it)
    q["items"] = keep[-300:]
    q["vetoed_keys"] = q["vetoed_keys"][-1000:]


def recent_keys(q, log, days=rv.DUP_DAYS):
    since = now_utc() - timedelta(days=days)
    keys = set()
    for it in q["items"]:
        at = rv._parse_dt(it.get("created", ""))
        if at and at >= since and it.get("status") in ("pendiente", "publicada"):
            keys.add(it.get("key"))
    for r in log.get("runs", []):
        at = rv._parse_dt(r.get("date", ""))
        if at and at >= since and r.get("post") and r.get("published", True):
            keys.add(r["post"])
    return keys


def legacy_keys(log):
    # registros antiguos (antes de la revisión) que sí se publicaron
    return [(r.get("date", ""), r.get("post")) for r in log.get("runs", [])
            if r.get("post") and r.get("published", True) and not r.get("queue")]


def review_ctx(q, log, exclude_id=None):
    deals = load("deals.json", {"deals": []})
    brand = load("brand_images.json", {}).get("aprobadas", {})
    return {
        "site": SITE,
        "offers": load("offers.json", {"offers": []}).get("offers", []),
        "deals": deals,
        "brand_hashes": set(brand),
        "store_domains": rv.store_domains(load("stores_directory.json", {}), load("stores.json", {}), deals),
        "history": q["items"],
        "vetoed_keys": set(q["vetoed_keys"]),
        "legacy_keys": legacy_keys(log),
        "now": now_utc(),
        "fetch": rv.http_fetch,
        "exclude_id": exclude_id,
    }


# ---------------------------------------------------------------- elegir publicación
def pick_post(state, skip_keys):
    deals = load("deals.json", {"deals": []}).get("deals", [])
    posted = set(state.get("posted_deals", []))
    # Viralidad: si los datos reales dicen que otro formato funciona mejor, se le da prioridad
    # (2 de cada 3 días; el resto se prueba lo de siempre para seguir aprendiendo).
    pref = vi.formato_preferido() if vi else None
    if pref in ("marketing", "tip"):
        deals = []
    for d in deals:
        key = "%s|%s" % (d["id"], d["best"]["price"])
        if key in posted or key in skip_keys or not d.get("saving_pct") or not d.get("image"):
            continue
        b = d["best"]
        flag = "🇺🇸" if d.get("region") == "us" else "🇪🇸"
        badges = " · ".join(d.get("badges", []))
        es = ("%s 🔥 %s\n💶 %s en %s\n📉 %d%% por debajo de su precio medio real de 90 días\n%s\n\n"
              "Más ofertas reales y verificadas en Promozia 👉 %s" % (flag, d["name"], money(b["price"], b["currency"]),
                                                                    b["store_name"], round(d["saving_pct"]), badges, SITE))
        en = ("%s 🔥 %s\n💶 %s at %s\n📉 %d%% below its real 90-day average price\n\n"
              "More real, verified deals on Promozia 👉 %s" % (flag, d["name"], money(b["price"], b["currency"]),
                                                              b["store_name"], round(d["saving_pct"]), SITE))
        return {"kind": "deal", "key": key, "deal_id": d["id"], "title": d["name"][:95], "image": d["image"],
                "link": b["url"], "es": es, "en": en}

    # Publicación del motor de marketing: ofertas reales de hoy + cuenta atrás de la próxima campaña
    mk = load("marketing.json", {})
    today = now_utc().date().isoformat()
    key = "mk-" + today
    if pref != "tip" and mk.get("date") == today and (mk.get("post_es") or mk.get("post_en")) and key not in skip_keys:
        # si falta un idioma, la revisión lo detecta (no se copia un idioma en el otro)
        es = (mk.get("post_es") or "") + "\n\n" + mk.get("hashtags_es", "")
        en = (mk.get("post_en") or "") + "\n\n" + mk.get("hashtags_en", "")
        es, en = es.strip(), en.strip()
        if "promozia" not in es.lower():
            es += "\n\n📡 Promozia"
        if "promozia" not in en.lower():
            en += "\n\n📡 Promozia"
        return {"kind": "marketing", "key": key, "title": (es or en).split("\n")[0][:95],
                "image": SITE + "assets/post_es.png", "image_en": SITE + "assets/post_en.png", "link": SITE,
                "es": es, "en": en}

    tips = load("social_tips.json", {"tips": []}).get("tips", [])
    if not tips:
        return None
    start = state.get("next_tip", 0) % len(tips)
    for step in range(len(tips)):
        i = (start + step) % len(tips)
        if "tip-%d" % i in skip_keys:
            continue
        t = tips[i]
        state["next_tip"] = i + 1
        return {"kind": "tip", "key": "tip-%d" % i, "title": t["title_es"][:95],
                "image": SITE + "assets/post_es.png", "image_en": SITE + "assets/post_en.png", "link": SITE,
                "es": "💡 %s\n\n%s\n\n📡 Promozia: ofertas reales, no falsas rebajas 👉 %s" % (t["title_es"], t["text_es"], SITE),
                "en": "💡 %s\n\n%s\n\n📡 Promozia: real deals, not fake sales 👉 %s" % (t["title_en"], t["text_en"], SITE)}
    return None


def apply_rebrand(post):
    for k in ("es", "en", "title"):
        post[k] = rv.rebrand_text(post.get(k, ""))
    return post


# ---------------------------------------------------------------- leer el botón
def read_vetoes(q):
    """Lee las pulsaciones del botón «No publicar». Devuelve True si se pudo leer."""
    chat = env("TELEGRAM_CHAT_ID")
    r = tg("getUpdates", {"offset": int(q.get("telegram_offset", 0)), "timeout": 0, "limit": 100})
    if not r.get("ok"):
        print("No se pudo leer Telegram:", str(r)[:200])
        return False
    by_id = {it["id"]: it for it in q["items"]}
    for up in r.get("result", []):
        q["telegram_offset"] = max(int(q.get("telegram_offset", 0)), int(up.get("update_id", 0)) + 1)
        cb = up.get("callback_query")
        if not cb:
            continue
        data = cb.get("data") or ""
        msg = cb.get("message") or {}
        from_chat = str((msg.get("chat") or {}).get("id", ""))
        if not data.startswith(VETO_PREFIX) or from_chat != chat:
            continue  # solo botones de Promozia y solo desde el chat del dueño
        it = by_id.get(data[len(VETO_PREFIX):])
        if not it:
            tg("answerCallbackQuery", {"callback_query_id": cb.get("id"), "text": "No la encuentro."})
            continue
        if it["status"] == "pendiente":
            it["status"] = "cancelada"
            it["cancelled"] = now_utc().isoformat()
            if it.get("key") and it["key"] not in q["vetoed_keys"]:
                q["vetoed_keys"].append(it["key"])
            tg("answerCallbackQuery", {"callback_query_id": cb.get("id"), "text": "Cancelada. No se publicará."})
            tg("editMessageCaption", {"chat_id": chat, "message_id": it.get("preview_message_id") or msg.get("message_id"),
                                      "caption": "🚫 Cancelada. Esta publicación de Promozia no saldrá nunca.\n\n«%s»" % it["title"][:200],
                                      "reply_markup": {"inline_keyboard": []}})
        elif it["status"] == "publicada":
            tg("answerCallbackQuery", {"callback_query_id": cb.get("id"), "text": "Ya estaba publicada."})
        else:
            tg("answerCallbackQuery", {"callback_query_id": cb.get("id"), "text": "Ya estaba cancelada."})
    return True


# ---------------------------------------------------------------- publicar en las redes
def publish(post):
    """Publica en cada red configurada. Devuelve (resultados, enlaces)."""
    caps = rv.captions(post)
    results, links = {}, {}
    img_en = post.get("image_en", post["image"])
    tok = env("TELEGRAM_BOT_TOKEN")
    for lang, chan, img in (("es", env("TELEGRAM_CHANNEL_ES"), post["image"]),
                            ("en", env("TELEGRAM_CHANNEL_EN"), img_en)):
        if tok and chan:
            try:
                r = post_form("https://api.telegram.org/bot%s/sendPhoto" % tok,
                              {"chat_id": chan, "photo": img, "caption": caps["telegram_" + lang]})
                results["telegram_" + lang] = "ok" if r.get("ok") else str(r)[:200]
                mid = (r.get("result") or {}).get("message_id")
                if r.get("ok") and chan.startswith("@") and mid:
                    links["Telegram " + lang.upper()] = "https://t.me/%s/%s" % (chan[1:], mid)
            except Exception as exc:  # noqa: BLE001
                results["telegram_" + lang] = "error: %s" % exc
    page, ptok = env("FB_PAGE_ID"), env("FB_PAGE_TOKEN")
    if page and ptok:
        try:
            r = post_form("%s/%s/photos" % (GRAPH, page),
                          {"url": post["image"], "caption": caps["facebook"], "access_token": ptok})
            results["facebook"] = "ok" if r.get("id") else str(r)[:200]
            if r.get("id"):
                links["Facebook"] = "https://www.facebook.com/%s" % (r.get("post_id") or r["id"])
        except Exception as exc:  # noqa: BLE001
            results["facebook"] = "error: %s" % exc
    ig = env("IG_USER_ID")
    if ig and ptok:
        try:
            c = post_form("%s/%s/media" % (GRAPH, ig),
                          {"image_url": post["image"], "caption": caps["instagram"], "access_token": ptok})
            r = post_form("%s/%s/media_publish" % (GRAPH, ig), {"creation_id": c["id"], "access_token": ptok})
            results["instagram"] = "ok" if r.get("id") else str(r)[:200]
            if r.get("id"):
                try:
                    pl = get_json("%s/%s?%s" % (GRAPH, r["id"], urllib.parse.urlencode(
                        {"fields": "permalink", "access_token": ptok}))).get("permalink")
                except Exception:  # noqa: BLE001
                    pl = None
                links["Instagram"] = pl or "https://www.instagram.com/"
        except Exception as exc:  # noqa: BLE001
            results["instagram"] = "error: %s" % exc
    pin_tok, board = env("PINTEREST_TOKEN"), env("PINTEREST_BOARD_ID")
    if pin_tok and board:
        try:
            r = post_json("https://api.pinterest.com/v5/pins", {
                "board_id": board, "title": caps["pinterest_title"], "link": post["link"],
                "description": caps["pinterest_desc"],
                "media_source": {"source_type": "image_url", "url": post["image"]},
            }, {"Authorization": "Bearer " + pin_tok})
            results["pinterest"] = "ok" if r.get("id") else str(r)[:200]
            if r.get("id"):
                links["Pinterest"] = "https://www.pinterest.com/pin/%s/" % r["id"]
        except Exception as exc:  # noqa: BLE001
            results["pinterest"] = "error: %s" % exc
    return results, links


def publish_due(q, log, state):
    """Publica las pendientes cuyo plazo de 2 horas ya pasó y nadie canceló."""
    now = now_utc()
    due = [it for it in q["items"] if it.get("status") == "pendiente"
           and (rv._parse_dt(it.get("publish_after", "")) or now) <= now][:MAX_PUBLISH_PER_RUN]
    done, failed = [], []
    for it in due:
        post = it["post"]
        # Segunda revisión justo antes de publicar (los enlaces o los datos pueden haber cambiado)
        reasons = rv.review(post, review_ctx(q, log, exclude_id=it["id"]))
        if reasons:
            it["status"] = "rechazada"
            it["reason"] = reasons
            failed.append(it)
            tg("editMessageReplyMarkup", {"chat_id": env("TELEGRAM_CHAT_ID"), "message_id": it.get("preview_message_id"),
                                          "reply_markup": {"inline_keyboard": []}})
            continue
        results, links = publish(post)
        it["status"] = "publicada"
        it["published"] = now.isoformat()
        it["results"], it["links"] = results, links
        if post.get("kind") == "deal":
            state["posted_deals"] = (state.get("posted_deals", []) + [post["key"]])[-500:]
        save("social_queue.json", q)   # guardado al momento: nunca se publica dos veces
        save("social_state.json", state)
        tg("editMessageReplyMarkup", {"chat_id": env("TELEGRAM_CHAT_ID"), "message_id": it.get("preview_message_id"),
                                      "reply_markup": {"inline_keyboard": []}})
        done.append(it)
    if done:
        lines = ["✅ Promozia: ya está publicado"]
        for it in done:
            lines.append("")
            lines.append("• «%s»" % it["title"][:80])
            for name, url in it["links"].items():
                lines.append("  %s: %s" % (name, url))
            bad = [k for k, v in it["results"].items() if v != "ok"]
            if bad:
                lines.append("  No se pudo en: %s" % ", ".join(bad))
            if not it["links"] and not bad:
                lines.append("  (sin redes conectadas)")
        tell_owner("\n".join(lines))
    for it in failed:
        tell_owner("⛔ Promozia: no publico «%s».\nMotivo: %s." % (it["title"][:80], "; ".join(it["reason"][:3])))
    return done, failed


# ---------------------------------------------------------------- preparar la de hoy
def prepare_today(q, log, state):
    """Elige, revisa y manda la vista previa con el botón. Devuelve el elemento de la cola o None."""
    today = now_utc().date().isoformat()
    for it in q["items"]:
        if it.get("created", "")[:10] == today and it.get("status") in ("pendiente", "publicada", "cancelada"):
            print("Ya hay una publicación preparada hoy.")
            return None
    nets = platforms()
    if not nets:
        print("No hay ninguna red conectada: hoy no se prepara publicación.")
        return None
    if not owner_ready():
        print("Falta TELEGRAM_BOT_TOKEN o TELEGRAM_CHAT_ID: sin vista previa no se publica nada.")
        return None
    skip = recent_keys(q, log) | set(q["vetoed_keys"])
    post = pick_post(state, skip)
    if not post:
        print("No hay nada nuevo que publicar hoy.")
        return None
    apply_rebrand(post)
    now = now_utc()
    it = {"id": uuid.uuid4().hex[:10], "key": post["key"], "kind": post["kind"], "title": post["title"],
          "created": now.isoformat(), "hash": rv.text_hash(post), "post": post}
    reasons = rv.review(post, review_ctx(q, log))
    if reasons:
        it["status"] = "rechazada"
        it["reason"] = reasons
        q["items"].append(it)
        tell_owner("⛔ Promozia: hoy no publico «%s».\nMotivo: %s." % (post["title"][:80], "; ".join(reasons[:3])))
        return it
    when = now + timedelta(hours=VETO_HOURS)
    if vi:
        when = vi.ajustar_hora(when)   # misma espera mínima de 2 h; solo se retrasa a la franja que mejor funciona
    head = ("👀 Promozia · Publicación revisada ✅\n"
            "Saldrá sola a partir del %s (hora de España) en: %s.\n"
            "Si NO quieres que salga, pulsa el botón.\n— — —\n" % (es_time(when), ", ".join(nets)))
    caption = head + post["es"]
    if len(caption) > 1024:
        caption = caption[:1020] + "…"
    r = tg("sendPhoto", {"chat_id": env("TELEGRAM_CHAT_ID"), "photo": post["image"], "caption": caption,
                         "reply_markup": {"inline_keyboard": [[{"text": "🚫 No publicar",
                                                                "callback_data": VETO_PREFIX + it["id"]}]]}})
    if not r.get("ok"):
        it["status"] = "rechazada"
        it["reason"] = ["no se pudo enviar la vista previa a Telegram"]
        q["items"].append(it)
        print("Vista previa no enviada:", str(r)[:200])
        return it
    it["status"] = "pendiente"
    it["publish_after"] = when.isoformat()
    it["preview_message_id"] = (r.get("result") or {}).get("message_id")
    q["items"].append(it)
    return it


# ---------------------------------------------------------------- ejecución
def warn_cannot_read(q):
    last = rv._parse_dt(q.get("last_read_warning", "") or "")
    if last and now_utc() - last < timedelta(hours=24):
        return
    q["last_read_warning"] = now_utc().isoformat()
    tell_owner("⏸️ Promozia: ahora mismo no puedo leer el botón «No publicar». "
               "Por seguridad, las publicaciones esperan y saldrán en cuanto vuelva a funcionar.")


def indexnow():
    host = urllib.parse.urlparse(SITE).netloc
    try:
        post_json("https://api.indexnow.org/indexnow", {
            "host": host, "key": INDEXNOW_KEY,
            "keyLocation": SITE + INDEXNOW_KEY + ".txt",
            "urlList": [SITE, SITE + "#moda", SITE + "#tecnologia", SITE + "#supermercado", SITE + "#belleza", SITE + "#viajes"],
        })
        return "ok"
    except Exception as exc:  # noqa: BLE001
        return "error: %s" % exc


def run(only_queue=False):
    state = load("social_state.json", {"next_tip": 0, "posted_deals": []})
    log = load("social_log.json", {"runs": []})
    q = load_queue()
    summary = {"date": now_utc().isoformat(), "queue": True, "post": None, "published": False, "results": {}}

    can_read = owner_ready() and read_vetoes(q)
    if can_read:
        done, failed = publish_due(q, log, state)
        summary["results"]["publicadas"] = [it["key"] for it in done]
        summary["results"]["rechazadas_al_publicar"] = [it["key"] for it in failed]
    elif any(it.get("status") == "pendiente" for it in q["items"]):
        # sin poder leer el botón no se publica nada: el veto tiene que poder funcionar
        warn_cannot_read(q)
        summary["results"]["espera"] = "no se pudo leer el botón; nada publicado"

    if not only_queue:
        it = prepare_today(q, log, state)
        if it:
            summary["post"] = it["key"]
            summary["results"]["revision"] = it["status"] if it["status"] == "pendiente" else "rechazada: " + "; ".join(it.get("reason", []))
        summary["results"]["indexnow_bing"] = indexnow()

    prune_queue(q)
    busy = any(v for k, v in summary["results"].items())
    if not only_queue or busy:
        log["runs"] = (log.get("runs", []) + [summary])[-120:]
    save("social_queue.json", q)
    save("social_state.json", state)
    save("social_log.json", log)
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    run(only_queue="--solo-cola" in sys.argv[1:])
