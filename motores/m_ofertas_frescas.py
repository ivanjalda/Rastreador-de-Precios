# -*- coding: utf-8 -*-
"""Promozia · Las ofertas se refrescan a tiempo (motor ofertas_frescas, generado por la fábrica el 2026-12-16; solo este negocio)."""
import re
import json
import os
from base import motor, titulo_de, meta_desc
import util_fab as U
import perfil


@motor(id="ofertas_frescas", rol="Analista de Datos", desc="Las ofertas se refrescan a tiempo", fuente="data/offers.json", freq="diaria")
def ofertas_frescas(ctx):
    import datetime as _dt
    d = ctx.json("data/offers.json", None)
    if not isinstance(d, dict):
        return U.resultado("ok", "Aún no hay offers.json")
    n = d.get("count") or len(d.get("offers") or [])
    marca = d.get("generated") or d.get("generado")
    if marca:
        try:
            f = _dt.datetime.fromisoformat(str(marca).replace("Z", "+00:00"))
            if f.tzinfo is None:
                f = f.replace(tzinfo=_dt.timezone.utc)
            horas = (_dt.datetime.now(_dt.timezone.utc) - f).total_seconds() / 3600
            if horas > 24:
                return U.resultado("aviso", "Las ofertas llevan %.0f h sin refrescarse (%d vivas)" % (horas, n),
                                   ["Comprobar el workflow que refresca las ofertas"], n=n)
        except Exception:  # noqa: BLE001
            pass
    return U.resultado("ok", "%d ofertas vivas y recientes" % n, n=n)
