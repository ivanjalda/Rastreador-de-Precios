#!/usr/bin/env python3
"""
Rastreador de Precios - Motor de mejora diaria.

Una vez al día hace crecer la web con datos reales:
  1) Amplía la cobertura: añade cada día nuevas búsquedas reales a data/watchlist.json,
     empezando por las secciones con menos productos (España y EE. UU.).
     El rastreador trae después sus precios reales: nunca se inventa nada.
  2) Actualiza el mapa de la web (sitemap.xml) para que Google y Bing vuelvan a pasar.
  3) Mide cómo va la web y escribe un informe con próximos pasos en data/growth.json
     (se ve en el Panel del dueño).
Solo librería estándar.
"""

import json
import os
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
SITE = os.environ.get("SITE_URL", "https://ivanjalda.github.io/Rastreador-de-Precios/").rstrip("/") + "/"
NEW_PER_DAY = 2

# Búsquedas de productos reales y populares, por sección: (sección, menú, es, us, marca)
POOL = [
    ("moda", "hombre", "Tommy Hilfiger polo hombre", "Tommy Hilfiger polo men", "Tommy Hilfiger"),
    ("moda", "mujer", "Michael Kors bolso", "Michael Kors handbag", "Michael Kors"),
    ("moda", "calzado-complementos", "Adidas Samba", "Adidas Samba sneakers", "Adidas"),
    ("moda", "hombre", "Levi's 501 vaqueros", "Levi's 501 jeans", "Levi's"),
    ("moda", "calzado-complementos", "reloj Casio G-Shock", "Casio G-Shock watch", "Casio"),
    ("moda", "mujer", "Calvin Klein bolso mujer", "Calvin Klein women bag", "Calvin Klein"),
    ("moda", "calzado-complementos", "New Balance 530", "New Balance 530 sneakers", "New Balance"),
    ("tecnologia", "moviles-tablets", "Samsung Galaxy S25 nuevo", "Samsung Galaxy S25 unlocked new", "Samsung"),
    ("tecnologia", "moviles-tablets", "iPad Air M2 nuevo", "iPad Air M2 new", "Apple"),
    ("tecnologia", "perifericos", "AirPods Pro 2", "AirPods Pro 2", "Apple"),
    ("tecnologia", "gaming-consolas", "Nintendo Switch OLED", "Nintendo Switch OLED console", "Nintendo"),
    ("tecnologia", "gaming-consolas", "Xbox Series X consola", "Xbox Series X console", "Microsoft"),
    ("tecnologia", "ordenadores-componentes", "SSD Samsung 990 Pro 2TB", "Samsung 990 Pro 2TB SSD", "Samsung"),
    ("tecnologia", "ordenadores-componentes", "MacBook Air M3 nuevo", "MacBook Air M3 new", "Apple"),
    ("tecnologia", "tv-audio", "Sonos Era 100", "Sonos Era 100 speaker", "Sonos"),
    ("tecnologia", "tv-audio", "barra de sonido Samsung", "Samsung soundbar", "Samsung"),
    ("tecnologia", "perifericos", "Logitech MX Master 3S", "Logitech MX Master 3S mouse", "Logitech"),
    ("belleza", "cremas-serums", "La Roche-Posay Effaclar Duo", "La Roche-Posay Effaclar Duo", "La Roche-Posay"),
    ("belleza", "cremas-serums", "The Ordinary Niacinamide 10%", "The Ordinary Niacinamide 10%", "The Ordinary"),
    ("belleza", "cremas-serums", "CeraVe crema hidratante", "CeraVe moisturizing cream", "CeraVe"),
    ("belleza", "alternativas", "serum retinol 0.5%", "retinol serum 0.5%", ""),
    ("supermercado", "proteinas-saludable", "proteína whey 1kg", "whey protein 2lb", ""),
    ("supermercado", "bebidas", "café en grano 1kg", "whole bean coffee 2lb", ""),
    ("supermercado", "despensa", "aceite de oliva virgen extra 5 litros", "extra virgin olive oil 3 liter", ""),
]


def load(name, default):
    path = os.path.join(DATA, name)
    try:
        with open(path, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:  # noqa: BLE001
        return default


def save(path, payload):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=1)
        fh.write("\n")


def main():
    today = datetime.now(timezone.utc).date().isoformat()
    growth = load("growth.json", {"history": []})
    if growth.get("last_day") == today:
        print("La mejora de hoy ya está hecha.")
        return

    watch = load("watchlist.json", {"queries": []})
    queries = watch.setdefault("queries", [])
    have = {(q["region"], q["q"].lower()) for q in queries}

    # Secciones con menos búsquedas primero
    count = {}
    for q in queries:
        count[(q["menu"], q["section"])] = count.get((q["menu"], q["section"]), 0) + 1
    pool = sorted(POOL, key=lambda p: count.get((p[0], p[1]), 0))

    added = []
    for menu, section, q_es, q_us, brand in pool:
        if len(added) >= NEW_PER_DAY:
            break
        if ("es", q_es.lower()) in have:
            continue
        queries.append({"region": "es", "menu": menu, "section": section, "q": q_es, "brand": brand})
        queries.append({"region": "us", "menu": menu, "section": section, "q": q_us, "brand": brand})
        added.append(q_es)
    if added:
        save(os.path.join(DATA, "watchlist.json"), watch)

    # Mapa de la web con la fecha de hoy
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as fh:
        fh.write('<?xml version="1.0" encoding="UTF-8"?>\n'
                 '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                 '  <url><loc>%s</loc><lastmod>%s</lastmod><changefreq>daily</changefreq><priority>1.0</priority></url>\n'
                 '</urlset>\n' % (SITE, today))

    status = load("status.json", {})
    health = load("health.json", {})
    sources = load("sources.json", {"sources": []}).get("sources", [])
    pending = [s["name"] for s in sources if "pendiente" in s.get("status", "") or "falta" in s.get("status", "")]
    empty_menus = [m for m, n in (status.get("deals_by_menu") or {}).items() if not n]

    next_steps = []
    if pending:
        next_steps.append("Conectar tiendas: " + ", ".join(pending[:4]))
    if empty_menus:
        next_steps.append("Menús todavía sin ofertas: " + ", ".join(empty_menus))
    if not status.get("stores_verified"):
        next_steps.append("Verificar la primera tienda para empezar a publicar ofertas")
    if health and not health.get("ok", True):
        next_steps.append("Revisar avisos del mantenimiento")

    entry = {"date": today, "added_queries": added,
             "products_tracked": status.get("products_in", 0),
             "deals_published": status.get("deals_out", 0),
             "watchlist_size": len(queries)}
    growth = {"last_day": today, "today": entry, "next_steps": next_steps,
              "history": (growth.get("history", []) + [entry])[-90:]}
    save(os.path.join(DATA, "growth.json"), growth)
    print(json.dumps(entry, ensure_ascii=False))


if __name__ == "__main__":
    main()
