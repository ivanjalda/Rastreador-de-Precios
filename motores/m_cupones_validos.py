# -*- coding: utf-8 -*-
"""Promozia · Cupones con tienda y enlace (motor cupones_validos, generado por la fábrica el 2026-12-16; solo este negocio)."""
import re
import json
import os
from base import motor, titulo_de, meta_desc
import util_fab as U
import perfil


@motor(id="cupones_validos", rol="Cumplimiento y Transparencia", desc="Cupones con tienda y enlace", fuente="data/coupons.json", freq="diaria")
def cupones_validos(ctx):
    d = ctx.json("data/coupons.json", None)
    items = (d.get("items") if isinstance(d, dict) else d) or []
    malos = [i for i, c in enumerate(items) if isinstance(c, dict) and not (c.get("url") and (c.get("store") or c.get("store_id")))]
    if malos:
        return U.resultado("aviso", "%d cupones sin tienda o sin enlace" % len(malos),
                           ["Quitar o completar los cupones incompletos"], ["#%d" % i for i in malos], n=len(malos))
    return U.resultado("ok", "%d cupones con tienda y enlace" % len(items))
