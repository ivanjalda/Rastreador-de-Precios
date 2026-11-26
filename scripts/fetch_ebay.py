#!/usr/bin/env python3
"""
Rastreador de Precios - Recogida de precios reales de eBay (España y EE. UU.).

Usa la API oficial y gratuita de eBay (Browse API). Necesita dos secretos en GitHub:
  EBAY_CLIENT_ID y EBAY_CLIENT_SECRET   (cuenta gratuita en developer.ebay.com)
Opcional, para cobrar comisión con eBay Partner Network:
  EBAY_CAMPAIGN_ID
Si faltan los secretos, no hace nada y termina sin error.

Lee data/watchlist.json (qué buscar en cada menú, sección y país) y guarda
cada precio real con su fecha en data/price_history.json.
Solo artículos NUEVOS y con precio fijo (nada de subastas ni usados).
Solo librería estándar.
"""

import base64
import json
import os
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
HISTORY = os.path.join(DATA, "price_history.json")
WATCHLIST = os.path.join(DATA, "watchlist.json")

MARKET = {"es": ("EBAY_ES", "EUR"), "us": ("EBAY_US", "USD")}
ITEMS_PER_QUERY = 10
KEEP_DAYS = 120


def load(path, default):
    if not os.path.exists(path):
        return default
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def get_token(client_id, secret):
    auth = base64.b64encode(("%s:%s" % (client_id, secret)).encode()).decode()
    body = urllib.parse.urlencode({
        "grant_type": "client_credentials",
        "scope": "https://api.ebay.com/oauth/api_scope",
    }).encode()
    req = urllib.request.Request(
        "https://api.ebay.com/identity/v1/oauth2/token", data=body, method="POST",
        headers={"Authorization": "Basic " + auth,
                 "Content-Type": "application/x-www-form-urlencoded"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode())["access_token"]


def search(token, marketplace, currency, query, campaign):
    params = urllib.parse.urlencode({
        "q": query,
        "limit": ITEMS_PER_QUERY,
        "filter": "conditions:{NEW},buyingOptions:{FIXED_PRICE},priceCurrency:%s" % currency,
    })
    headers = {"Authorization": "Bearer " + token,
               "X-EBAY-C-MARKETPLACE-ID": marketplace}
    if campaign:
        headers["X-EBAY-C-ENDUSERCTX"] = "affiliateCampaignId=%s" % campaign
    req = urllib.request.Request(
        "https://api.ebay.com/buy/browse/v1/item_summary/search?" + params, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode()).get("itemSummaries", [])


def main():
    cid = os.environ.get("EBAY_CLIENT_ID", "").strip()
    sec = os.environ.get("EBAY_CLIENT_SECRET", "").strip()
    campaign = os.environ.get("EBAY_CAMPAIGN_ID", "").strip()
    if not cid or not sec:
        print("eBay sin configurar: no se recogen precios.")
        return

    token = get_token(cid, sec)
    now = datetime.now(timezone.utc)
    today = now.date().isoformat()
    cutoff = now - timedelta(days=KEEP_DAYS)

    hist = load(HISTORY, {"products": []})
    products = {p["id"]: p for p in hist.get("products", [])}
    watch = load(WATCHLIST, {"queries": []}).get("queries", [])

    seen = 0
    for w in watch:
        region = w.get("region")
        if region not in MARKET:
            continue
        marketplace, currency = MARKET[region]
        try:
            items = search(token, marketplace, currency, w["q"], campaign)
        except Exception as exc:  # noqa: BLE001
            print("Error buscando '%s' (%s): %s" % (w["q"], region, exc))
            continue
        for it in items:
            price = it.get("price") or {}
            try:
                value = float(price.get("value"))
            except (TypeError, ValueError):
                continue
            if price.get("currency") != currency or value <= 0:
                continue
            pid = "ebay-%s-%s" % (region, it.get("itemId"))
            url = it.get("itemAffiliateWebUrl") or it.get("itemWebUrl")
            if not url:
                continue
            prod = products.setdefault(pid, {
                "id": pid, "region": region, "menu": w["menu"], "section": w["section"],
                "name": it.get("title", ""), "brand": w.get("brand", ""),
                "image": (it.get("image") or {}).get("imageUrl", ""),
                "offers": [{"store": "ebay-" + region, "url": url, "price": value,
                            "currency": currency, "updated": now.isoformat(),
                            "history": []}],
            })
            off = prod["offers"][0]
            off.update({"url": url, "price": value, "updated": now.isoformat()})
            history = [h for h in off.get("history", [])
                       if h.get("date", "")[:10] != today
                       and h.get("date", "") >= cutoff.isoformat()]
            history.append({"date": now.isoformat(), "price": value})
            off["history"] = history
            seen += 1

    # Quitar productos que llevan más de 7 días sin aparecer
    week_ago = (now - timedelta(days=7)).isoformat()
    hist["products"] = [p for p in products.values()
                        if p["offers"][0].get("updated", "") >= week_ago]
    with open(HISTORY, "w", encoding="utf-8") as fh:
        json.dump(hist, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    print("eBay: %d precios reales guardados, %d productos en seguimiento"
          % (seen, len(hist["products"])))


if __name__ == "__main__":
    main()
