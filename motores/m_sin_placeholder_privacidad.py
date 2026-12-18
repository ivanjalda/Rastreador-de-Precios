# -*- coding: utf-8 -*-
"""Promozia · Sin texto de relleno en la seccion privacidad (motor sin_placeholder_privacidad, generado por la fábrica el 2026-12-16; solo este negocio)."""
import re
import json
import os
from base import motor, titulo_de, meta_desc
import util_fab as U
import perfil


@motor(id="sin_placeholder_privacidad", rol="Jefa de SEO", desc="Sin texto de relleno en la seccion privacidad", fuente="HTML del sitio", freq="semanal")
def sin_placeholder_privacidad(ctx):
    SECCION = 'privacidad'
    pags = U.paginas_de(ctx, SECCION)
    pat = re.compile(r"(?i)lorem ipsum|texto de ejemplo|placeholder|\bTODO\b|xxxxx")
    malos = [rel for rel,h in sorted(pags.items()) if pat.search(U.texto(h))]
    if malos:
        return U.resultado("aviso", "%d paginas con texto de relleno o pendiente en %s" % (len(malos), SECCION),
                           ["Sustituir el texto de relleno por contenido real"], malos, n=len(malos))
    return U.resultado("ok", "Sin texto de relleno en %s" % SECCION, n=0)
