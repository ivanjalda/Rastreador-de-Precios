#!/usr/bin/env python3
"""MOTOR 5 · Mejora diaria con estudio de la competencia (Promozia).

Cada día, antes de la mejora diaria (growth.py):
  1. Lee las ofertas más votadas HOY en 3 competidores reales, por sus RSS públicos
     (Slickdeals y dealnews en EE. UU., Chollometro en España). Solo títulos y tienda; no copia nada.
  2. Compara con lo que Promozia publica hoy (data/offers.json):
       - qué parte de sus ofertas destacadas tenemos también,
       - qué marcas destacan ellos y nosotros no vigilamos,
       - qué tiendas destacan ellos y no están en nuestra lista de tiendas fiables (solo se apuntan:
         una tienda nueva se revisa a mano antes de entrar).
  3. Aplica UNA mejora comprobada: añade a la lista de vigilancia (data/watchlist.json) hasta
     2 marcas que salen al menos 2 veces en la competencia hoy, que son marcas conocidas
     (lista de growth.py o ya vigiladas en la otra región) y que aún no vigilamos en esa región.
  4. Guarda data/competencia_diaria.json con el resultado y el historial de 30 días, para medir
     si la cobertura sube con el tiempo.

Uso: python scripts/estudio_competencia.py  (sin claves; solo fuentes públicas)
"""
import json
import os
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import engines as E  # noqa: E402
import growth as G  # noqa: E402

COMPETIDORES = [
    {"name": "Slickdeals", "url": "https://slickdeals.net/newsearch.php?mode=frontpage&searcharea=deals&searchin=first&rss=1", "region": "us"},
    {"name": "dealnews", "url": "https://www.dealnews.com/?rss=1", "region": "us"},
    {"name": "Chollometro", "url": "https://www.chollometro.com/rss/hot", "region": "es"},
]
MAX_NUEVAS = 2
MIN_MENCIONES = 2
SALIDA = "competencia_diaria.json"


def marcas_conocidas(watch):
    marcas = {p[4] for p in G.POOL}
    marcas |= {q.get("brand") for q in watch if q.get("brand")}
    return sorted((m for m in marcas if m and len(m) >= 2), key=len, reverse=True)


def menciones(titulo, marcas):
    t = " " + E._plain(titulo) + " "
    vistas = []
    for m in marcas:
        k = E._plain(m)
        if (" " + k + " ") in t or (" " + k + "'") in t or (" " + k + ",") in t or (" " + k + ":") in t:
            if not any(k in E._plain(v) for v in vistas):
                vistas.append(m)
    return vistas


def estudiar(entradas, nuestras, watch, idx_por_region):
    """entradas: lista de (competidor, entrada RSS). Devuelve (informe, nuevas_vigilancias)."""
    marcas = marcas_conocidas(watch)
    vigiladas = {(q.get("region"), E._plain(q.get("brand") or "")) for q in watch}
    nuestras_tiendas = {(o.get("region"), o.get("store_id")) for o in nuestras}
    nuestros_titulos = {E.norm(o.get("title", ""))[:60] for o in nuestras}

    por_comp, cuenta_marca, ejemplo_marca, tiendas_fuera = {}, {}, {}, {}
    for comp, e in entradas:
        reg = comp["region"]
        st = E.match_store(e.get("merchant") or "", idx_por_region[reg])
        if not st:
            for s, keys in idx_por_region[reg]:
                if any(len(k) >= 4 and (" " + k + " ") in (" " + E.norm(e["title"]) + " ") for k in keys):
                    st = s
                    break
        c = por_comp.setdefault(comp["name"], {"region": reg, "leidas": 0, "tienda_fiable": 0, "tambien_en_promozia": 0})
        c["leidas"] += 1
        if st:
            c["tienda_fiable"] += 1
            if (reg, st.get("id")) in nuestras_tiendas or E.norm(e["title"])[:60] in nuestros_titulos:
                c["tambien_en_promozia"] += 1
        elif e.get("merchant"):
            tiendas_fuera[(reg, e["merchant"].strip())] = tiendas_fuera.get((reg, e["merchant"].strip()), 0) + 1
        for m in menciones(e["title"], marcas):
            cuenta_marca[(reg, m)] = cuenta_marca.get((reg, m), 0) + 1
            ejemplo_marca.setdefault((reg, m), e["title"])

    candidatas = sorted(((n, reg, m) for (reg, m), n in cuenta_marca.items()
                         if n >= MIN_MENCIONES and (reg, E._plain(m)) not in vigiladas), reverse=True)
    nuevas = []
    for n, reg, m in candidatas:
        if len(nuevas) >= MAX_NUEVAS:
            break
        menu = E.classify(ejemplo_marca[(reg, m)], [])
        if menu not in G.MENUS or menu in ("cupones", "gratis"):
            continue
        nuevas.append({"region": reg, "menu": menu, "section": "competencia", "q": m, "brand": m,
                       "origen": "competencia", "menciones": n})

    total = sum(c["leidas"] for c in por_comp.values())
    fiables = sum(c["tienda_fiable"] for c in por_comp.values())
    tambien = sum(c["tambien_en_promozia"] for c in por_comp.values())
    informe = {
        "competidores": por_comp,
        "leidas": total,
        "cobertura_pct": round(100.0 * tambien / fiables, 1) if fiables else None,
        "marcas_destacadas": [{"region": r, "marca": m, "veces": n} for (r, m), n in
                              sorted(cuenta_marca.items(), key=lambda kv: -kv[1])[:10]],
        "tiendas_fuera_de_la_lista": [{"region": r, "tienda": t, "veces": n} for (r, t), n in
                                      sorted(tiendas_fuera.items(), key=lambda kv: -kv[1]) if n >= 2][:10],
    }
    return informe, nuevas


def main():
    log = []
    entradas = []
    for comp in COMPETIDORES:
        try:
            items = E.parse_feed(E.fetch(comp["url"]))
            log.append({"competidor": comp["name"], "ok": True, "items": len(items)})
            entradas.extend((comp, e) for e in items)
        except Exception as exc:  # noqa: BLE001
            log.append({"competidor": comp["name"], "ok": False, "error": str(exc)[:120]})
    nuestras = E.load("offers.json", {}).get("offers", [])
    watch_doc = E.load("watchlist.json", {"queries": []})
    watch = watch_doc.get("queries", [])
    idx = {"es": E.store_index("es"), "us": E.store_index("us")}

    informe, nuevas = estudiar(entradas, nuestras, watch, idx)
    if nuevas:
        watch_doc["queries"] = watch + nuevas
        E.save("watchlist.json", watch_doc)

    previo = E.load(SALIDA, {})
    hoy = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    hist = [h for h in previo.get("historial", []) if h.get("dia") != hoy][-29:]
    hist.append({"dia": hoy, "cobertura_pct": informe["cobertura_pct"], "leidas": informe["leidas"],
                 "mejoras": [n["q"] for n in nuevas]})
    salida = {"generado": datetime.now(timezone.utc).isoformat(timespec="seconds"), "lectura": log,
              **informe, "mejora_aplicada": nuevas, "historial": hist,
              "nota": "Solo títulos públicos de RSS de la competencia; no se copia contenido."}
    E.save(SALIDA, salida)
    print("Competencia: %d ofertas leídas, cobertura %s%%, mejoras: %s" % (
        informe["leidas"], informe["cobertura_pct"], ", ".join(n["q"] for n in nuevas) or "ninguna hoy"))
    return 0 if any(x["ok"] for x in log) else 1


if __name__ == "__main__":
    sys.exit(main())
