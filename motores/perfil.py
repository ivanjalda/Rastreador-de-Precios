# -*- coding: utf-8 -*-
"""Perfil de Promozia para la fábrica de motores. SOLO este negocio; nada se comparte con otras marcas."""
MARCA = 'Promozia'
SITE = 'https://promozia.com'
EMAIL = 'contacto@promozia.com'
EQUIPO_FIRMA = "Equipo de Motores \u00b7 " + MARCA
REGLAS_IA = 'Formas parte del equipo de Promozia, rastreador de ofertas y mejores precios. Tono útil y honesto. Todo lo publicado es real y con su fuente. PROHIBIDO inventar ofertas o precios, o tocar pagos.'

# Perfil que reciben los motores (base.Ctx lo usa). ROL_DE lo rellena el ejecutor.
PERFIL = {"SITE": SITE, "EQUIPO_FIRMA": EQUIPO_FIRMA, "ROL_DE": {}, "REGLAS_IA": REGLAS_IA, "MARCA": MARCA, "EMAIL": EMAIL}

# Backlog de tareas reales. La fábrica crea cada noche los próximos que falten (hasta 200).
# Entradas con "por_seccion" se repiten por cada sección real del sitio.
BACKLOG = (
    ['ofertas_frescas', 'cupones_validos']
    + ['robots_sitemap', 'datos_validos', 'datos_frescos', 'sitemap_cobertura', 'sitemap_huerfanos', 'titulos_duplicados', 'metas_duplicadas', 'enlaces_externos_https', 'favicon', 'viewport', 'lang_html', 'feed_valido']
    + [{"tarea": k, "por_seccion": True} for k in ['enlaces_rotos', 'img_alt', 'seo_titulos', 'seo_meta', 'h1_unico', 'jsonld', 'open_graph', 'canonical', 'texto_pobre']]
)

EXTRA_POR_SECCION = ['ancho_completo', 'logo_marca', 'og_imagen', 'twitter_card', 'meta_charset', 'html_lang', 'img_src_existe', 'enlace_externo_seguro', 'titulos_unicos', 'metas_unicas', 'h2_presente', 'sin_placeholder', 'canonical_absoluto', 'heading_orden']
BACKLOG = tuple(BACKLOG) + tuple({"tarea": k, "por_seccion": True} for k in EXTRA_POR_SECCION)
