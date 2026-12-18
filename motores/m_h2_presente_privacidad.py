# -*- coding: utf-8 -*-
"""Promozia · Subtitulos H2 presentes en la seccion privacidad (motor h2_presente_privacidad, generado por la fábrica el 2026-12-16; solo este negocio)."""
import re
import json
import os
from base import motor, titulo_de, meta_desc
import util_fab as U
import perfil


@motor(id="h2_presente_privacidad", rol="Jefa de SEO", desc="Subtitulos H2 presentes en la seccion privacidad", fuente="HTML del sitio", freq="semanal")
def h2_presente_privacidad(ctx):
    SECCION = 'privacidad'
    pags = U.paginas_de(ctx, SECCION)
    malos = [rel for rel,h in sorted(pags.items()) if not re.search(r"(?is)<h2\b", h or "")]
    if malos:
        return U.resultado("aviso", "%d paginas sin ningun <h2> en %s" % (len(malos), SECCION),
                           ["Estructurar el contenido con subtitulos <h2>"], malos, n=len(malos))
    return U.resultado("ok", "Subtitulos H2 presentes en %s" % SECCION, n=0)
