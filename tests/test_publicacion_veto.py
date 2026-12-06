#!/usr/bin/env python3
"""
Pruebas sin conexión (todo simulado) del flujo: revisión -> vista previa con botón -> 2 horas -> publicación.
Ejecutar:  python tests/test_publicacion_veto.py
No usa claves reales ni publica nada.
"""
import json
import os
import shutil
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = tempfile.mkdtemp()
os.environ["SOCIAL_DATA_DIR"] = TMP
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import social_poster as sp  # noqa: E402
import social_review as rv  # noqa: E402

TODAY = datetime.now(timezone.utc).date().isoformat()
IMG = {name: open(os.path.join(ROOT, "assets", name), "rb").read() for name in ("post_es.png", "post_en.png")}
OFFERS = [
    {"id": "a1", "region": "es", "title": "Cubo Rubik 3x3", "price": 6.26, "store": "Amazon", "url": "https://www.amazon.es/x"},
    {"id": "b1", "region": "us", "title": "Touchscreen Gloves", "price": 8.49, "store": "Amazon", "url": "https://www.amazon.com/x"},
]


def marketing(es_line="• Cubo Rubik 3x3 — 6.26 € · Amazon", extra_es=""):
    return {"date": TODAY,
            "post_es": "🎄 Faltan 19 días para Navidad\n\n🔥 Ofertas reales de hoy en tiendas fiables:\n%s\n\n📡 Todas aquí 👉 https://promozia.com/%s" % (es_line, extra_es),
            "post_en": "🎄 19 days to Christmas\n\n🔥 Today's real deals from trusted stores:\n• Touchscreen Gloves — $8.49 · Amazon\n\n📡 See them all 👉 https://promozia.com/",
            "hashtags_es": "#ofertas #chollos", "hashtags_en": "#deals #savings"}


class Net:
    """Simula Telegram, Facebook, Instagram, Pinterest y las comprobaciones de enlaces."""

    def __init__(self):
        self.tg_calls, self.platform_calls, self.updates = [], [], []
        self.updates_ok = True
        self.broken = set()
        self.next_mid = 100

    def tg(self, method, params):
        self.tg_calls.append((method, params))
        if method == "getUpdates":
            if not self.updates_ok:
                return {"ok": False, "error_code": 409, "description": "Conflict"}
            ups = [u for u in self.updates if u["update_id"] >= int(params.get("offset", 0))]
            return {"ok": True, "result": ups}
        if method in ("sendPhoto", "sendMessage"):
            self.next_mid += 1
            return {"ok": True, "result": {"message_id": self.next_mid}}
        return {"ok": True, "result": True}

    def fetch(self, url, method="GET", timeout=20):
        if url in self.broken:
            return 404, "text/html", b""
        for name, body in IMG.items():
            if url.endswith(name):
                return 200, "image/png", body if method == "GET" else b""
        return 200, "text/html", b"<html>ok</html>"

    def post_form(self, url, fields, headers=None):
        self.platform_calls.append(("form", url, fields))
        if "/media_publish" in url:
            return {"id": "IGMEDIA1"}
        if "/media" in url:
            return {"id": "IGCONT1"}
        if "/photos" in url:
            return {"id": "FBPHOTO1", "post_id": "PAGE_FBPOST1"}
        if "sendPhoto" in url:
            return {"ok": True, "result": {"message_id": 55}}
        return {}

    def post_json(self, url, payload, headers=None):
        if "indexnow" in url:
            return {"ok": True}  # aviso a buscadores: no es una publicación
        self.platform_calls.append(("json", url, payload))
        return {"id": "PIN1"} if "pinterest" in url else {"ok": True}

    def get_json(self, url):
        return {"permalink": "https://www.instagram.com/p/ABC/"}


def write(name, payload):
    with open(os.path.join(TMP, name), "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False)


def read(name):
    with open(os.path.join(TMP, name), encoding="utf-8") as fh:
        return json.load(fh)


class Flow(unittest.TestCase):
    def setUp(self):
        for f in os.listdir(TMP):
            os.remove(os.path.join(TMP, f))
        shutil.copy(os.path.join(ROOT, "data", "brand_images.json"), TMP)
        shutil.copy(os.path.join(ROOT, "data", "stores_directory.json"), TMP)
        shutil.copy(os.path.join(ROOT, "data", "social_tips.json"), TMP)
        write("offers.json", {"offers": OFFERS})
        write("deals.json", {"deals": []})
        write("marketing.json", marketing())
        self.net = Net()
        sp.tg, sp.post_form, sp.post_json, sp.get_json = self.net.tg, self.net.post_form, self.net.post_json, self.net.get_json
        rv.http_fetch = self.net.fetch
        os.environ.update({"TELEGRAM_BOT_TOKEN": "x", "TELEGRAM_CHAT_ID": "999", "TELEGRAM_CHANNEL_ES": "@promozia_es",
                           "FB_PAGE_ID": "PAGE", "FB_PAGE_TOKEN": "t", "IG_USER_ID": "IG", "PINTEREST_TOKEN": "p",
                           "PINTEREST_BOARD_ID": "B"})

    def methods(self, name):
        return [p for m, p in self.net.tg_calls if m == name]

    def expire_all(self):
        q = read("social_queue.json")
        for it in q["items"]:
            if it.get("publish_after"):
                it["publish_after"] = (datetime.now(timezone.utc) - timedelta(minutes=1)).isoformat()
        write("social_queue.json", q)

    # 1) revisión correcta -> vista previa con UN botón, sin publicar todavía
    def test_pass_sends_preview(self):
        sp.run()
        q = read("social_queue.json")
        self.assertEqual(q["items"][0]["status"], "pendiente")
        photo = self.methods("sendPhoto")[0]
        self.assertEqual(photo["chat_id"], "999")
        kb = photo["reply_markup"]["inline_keyboard"]
        self.assertEqual(len(kb), 1)
        self.assertEqual(kb[0][0]["text"], "🚫 No publicar")
        self.assertIn("Saldrá sola", photo["caption"])
        self.assertEqual(self.net.platform_calls, [])  # nada publicado aún
        # antes de 2 horas, la ejecución cada 3 horas no publica
        sp.run(only_queue=True)
        self.assertEqual(self.net.platform_calls, [])
        print("\n[OK] revisión superada -> vista previa:", photo["caption"].split("\n")[1])

    # 2) botón pulsado -> cancelada para siempre, mensaje cambiado a «Cancelada»
    def test_veto_never_published(self):
        sp.run()
        it = read("social_queue.json")["items"][0]
        self.net.updates = [
            {"update_id": 7, "callback_query": {"id": "cbX", "data": "pzv:" + it["id"],
                                                 "message": {"message_id": 1, "chat": {"id": 12345}}}},  # otro chat: se ignora
            {"update_id": 8, "callback_query": {"id": "cb1", "data": "pzv:" + it["id"],
                                                 "message": {"message_id": it["preview_message_id"], "chat": {"id": 999}}}},
        ]
        self.expire_all()
        sp.run(only_queue=True)
        q = read("social_queue.json")
        self.assertEqual(q["items"][0]["status"], "cancelada")
        self.assertIn(it["key"], q["vetoed_keys"])
        self.assertEqual(q["telegram_offset"], 9)
        self.assertTrue(any("Cancelada" in p["caption"] for p in self.methods("editMessageCaption")))
        self.assertEqual(self.net.platform_calls, [])
        # aunque se vuelva a intentar, nunca se publica ni se vuelve a proponer
        q["items"][0]["created"] = (datetime.now(timezone.utc) - timedelta(days=1)).isoformat()
        write("social_queue.json", q)
        sp.run()
        q = read("social_queue.json")
        self.assertNotIn(it["key"], [x["key"] for x in q["items"][1:]])
        self.assertEqual([c for c in self.net.platform_calls if "graph.facebook" in c[1]], [])
        print("\n[OK] botón pulsado -> cancelada, nunca publicada")

    # 3) pasan 2 horas sin pulsar -> se publica y llega la confirmación con enlaces
    def test_expired_published(self):
        sp.run()
        self.expire_all()
        self.net.tg_calls.clear()
        sp.run(only_queue=True)
        q = read("social_queue.json")
        it = q["items"][0]
        self.assertEqual(it["status"], "publicada")
        urls = " ".join(c[1] for c in self.net.platform_calls)
        for net in ("/PAGE/photos", "/IG/media_publish", "pinterest.com/v5/pins", "sendPhoto"):
            self.assertIn(net, urls)
        msg = self.methods("sendMessage")[0]["text"]
        self.assertIn("ya está publicado", msg)
        self.assertIn("https://www.pinterest.com/pin/PIN1/", msg)
        self.assertIn("https://www.instagram.com/p/ABC/", msg)
        self.assertIn("https://t.me/promozia_es/55", msg)
        # una segunda ejecución no la publica otra vez
        n = len(self.net.platform_calls)
        sp.run(only_queue=True)
        self.assertEqual(len(self.net.platform_calls), n)
        print("\n[OK] 2 horas sin veto -> publicada:\n" + msg)

    # 4) revisión fallida -> no se publica y llega el motivo
    def test_fail_sends_reason(self):
        write("marketing.json", marketing(es_line="• Cubo Rubik 3x3 — 1.00 € · Amazon", extra_es="\nVisita también DAZMOND"))
        sp.run()
        q = read("social_queue.json")
        self.assertEqual(q["items"][0]["status"], "rechazada")
        self.assertEqual(self.methods("sendPhoto"), [])
        msg = self.methods("sendMessage")[0]["text"]
        self.assertIn("Motivo", msg)
        self.assertIn("DAZMOND", msg)
        self.assertIn("precio", msg)
        self.assertEqual(self.net.platform_calls, [])
        print("\n[OK] revisión fallida ->", msg)

    def test_fail_broken_link_and_old_image(self):
        self.net.broken.add("https://promozia.com/")
        old = self.net.fetch
        self.net.fetch = lambda u, m="GET", timeout=20: (200, "image/png", b"x" * 5000) if u.endswith(".png") else old(u, m)
        rv.http_fetch = self.net.fetch
        sp.run()
        msg = self.methods("sendMessage")[0]["text"]
        self.assertIn("enlace no funciona", msg)
        self.assertIn("logo de Promozia", msg)
        print("\n[OK] enlace roto / imagen sin logo ->", msg)

    def test_cannot_read_button_holds(self):
        sp.run()
        self.expire_all()
        self.net.updates_ok = False
        sp.run(only_queue=True)
        self.assertEqual(read("social_queue.json")["items"][0]["status"], "pendiente")
        self.assertEqual(self.net.platform_calls, [])
        self.assertTrue(any("no puedo leer el botón" in p["text"] for p in self.methods("sendMessage")))
        print("\n[OK] sin poder leer el botón -> no se publica nada")

    def test_duplicate_and_lengths_and_rebrand(self):
        post = {"kind": "tip", "key": "tip-1", "title": "Rastreador de Precios", "es": "x", "en": "y"}
        sp.apply_rebrand(post)
        self.assertEqual(post["title"], "Promozia")
        long_post = {"kind": "tip", "key": "k", "title": "t", "link": "https://promozia.com/",
                     "image": "https://promozia.com/assets/post_es.png",
                     "es": "Consejo de ahorro para hoy en Promozia " + "a" * 1100,
                     "en": "Saving tip for today from Promozia, see the deals"}
        ctx = sp.review_ctx(sp.load_queue(), {"runs": [{"date": datetime.now(timezone.utc).isoformat(), "post": "k"}]})
        reasons = rv.review(long_post, ctx)
        self.assertTrue(any("demasiado largo" in r for r in reasons))
        self.assertTrue(any("repetida" in r for r in reasons))
        print("\n[OK] límites y repetidos ->", reasons)


if __name__ == "__main__":
    unittest.main(verbosity=2)
