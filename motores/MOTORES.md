# MOTORES — Promozia

Equipo **Equipo de Motores · Promozia**. Total: **152 motores reales** de la fábrica (tope 200). Corren juntos cada noche (`motores/ejecutar.py`, workflow `fabrica-motores.yml`). Trabajan solo dentro de este negocio; no tocan precios ni pagos y no publican nada solos.

| # | Motor | Rol | Qué vigila | Frecuencia | Último estado |
|---|---|---|---|---|---|
| 1 | ancho_completo_en | Ingeniería Web | Ancho completo (regla del dueno) en la seccion en | semanal | aviso · 8 paginas con ancho fijo en px en en (regla: ocupar todo el ancho) |
| 2 | ancho_completo_es | Ingeniería Web | Ancho completo (regla del dueno) en la seccion es | semanal | aviso · 8 paginas con ancho fijo en px en es (regla: ocupar todo el ancho) |
| 3 | ancho_completo_privacidad | Ingeniería Web | Ancho completo (regla del dueno) en la seccion privacidad | semanal | ok · Sin anchos fijos en px en privacidad |
| 4 | ancho_completo_privacy | Ingeniería Web | Ancho completo (regla del dueno) en la seccion privacy | semanal | ok · Sin anchos fijos en px en privacy |
| 5 | ancho_completo_raiz | Ingeniería Web | Ancho completo (regla del dueno) en la seccion (raíz) | semanal | aviso · 1 paginas con ancho fijo en px en (raíz) (regla: ocupar todo el ancho) |
| 6 | ancho_completo_us | Ingeniería Web | Ancho completo (regla del dueno) en la seccion us | semanal | aviso · 26 paginas con ancho fijo en px en us (regla: ocupar todo el ancho) |
| 7 | canonical_absoluto_en | Jefa de SEO | Canonical absoluto (https) en la seccion en | semanal | ok · Canonical absoluto en en |
| 8 | canonical_absoluto_es | Jefa de SEO | Canonical absoluto (https) en la seccion es | semanal | ok · Canonical absoluto en es |
| 9 | canonical_absoluto_privacidad | Jefa de SEO | Canonical absoluto (https) en la seccion privacidad | semanal | ok · Canonical absoluto en privacidad |
| 10 | canonical_absoluto_privacy | Jefa de SEO | Canonical absoluto (https) en la seccion privacy | semanal | ok · Canonical absoluto en privacy |
| 11 | canonical_absoluto_raiz | Jefa de SEO | Canonical absoluto (https) en la seccion (raíz) | semanal | aviso · 1 paginas con canonical ausente o no absoluto en (raíz) |
| 12 | canonical_absoluto_us | Jefa de SEO | Canonical absoluto (https) en la seccion us | semanal | ok · Canonical absoluto en us |
| 13 | canonical_en | Jefa de SEO | Enlace canónico en la sección en | semanal | ok · Canónico presente en en |
| 14 | canonical_es | Jefa de SEO | Enlace canónico en la sección es | semanal | ok · Canónico presente en es |
| 15 | canonical_privacidad | Jefa de SEO | Enlace canónico en la sección privacidad | semanal | ok · Canónico presente en privacidad |
| 16 | canonical_privacy | Jefa de SEO | Enlace canónico en la sección privacy | semanal | ok · Canónico presente en privacy |
| 17 | canonical_raiz | Jefa de SEO | Enlace canónico en la sección (raíz) | semanal | aviso · 1 páginas sin enlace canónico en (raíz) |
| 18 | canonical_us | Jefa de SEO | Enlace canónico en la sección us | semanal | ok · Canónico presente en us |
| 19 | cupones_validos | Cumplimiento y Transparencia | Cupones con tienda y enlace | diaria | ok · 25 cupones con tienda y enlace |
| 20 | datos_frescos | Analista de Datos | Datos que llevan demasiado tiempo sin actualizarse | diaria | ok · Los datos con fecha están frescos (<=10 días) |
| 21 | datos_validos | Analista de Datos | Archivos de datos con JSON válido | diaria | ok · Todos los data/*.json son JSON válido |
| 22 | enlace_externo_seguro_en | Ingeniería Web | Enlaces externos en nueva pestana seguros en la seccion en | semanal | ok · Enlaces externos seguros en en |
| 23 | enlace_externo_seguro_es | Ingeniería Web | Enlaces externos en nueva pestana seguros en la seccion es | semanal | ok · Enlaces externos seguros en es |
| 24 | enlace_externo_seguro_privacidad | Ingeniería Web | Enlaces externos en nueva pestana seguros en la seccion privacidad | semanal | ok · Enlaces externos seguros en privacidad |
| 25 | enlace_externo_seguro_privacy | Ingeniería Web | Enlaces externos en nueva pestana seguros en la seccion privacy | semanal | ok · Enlaces externos seguros en privacy |
| 26 | enlace_externo_seguro_raiz | Ingeniería Web | Enlaces externos en nueva pestana seguros en la seccion (raíz) | semanal | ok · Enlaces externos seguros en (raíz) |
| 27 | enlace_externo_seguro_us | Ingeniería Web | Enlaces externos en nueva pestana seguros en la seccion us | semanal | ok · Enlaces externos seguros en us |
| 28 | enlaces_externos_https | Ingeniería Web | Enlaces que usan http:// en vez de https:// | semanal | ok · Ningún enlace usa http:// inseguro |
| 29 | enlaces_rotos_en | Ingeniería Web | Enlaces internos rotos en la sección en | diaria | ok · Sin enlaces internos rotos en en |
| 30 | enlaces_rotos_es | Ingeniería Web | Enlaces internos rotos en la sección es | diaria | ok · Sin enlaces internos rotos en es |
| 31 | enlaces_rotos_privacidad | Ingeniería Web | Enlaces internos rotos en la sección privacidad | diaria | ok · Sin enlaces internos rotos en privacidad |
| 32 | enlaces_rotos_privacy | Ingeniería Web | Enlaces internos rotos en la sección privacy | diaria | ok · Sin enlaces internos rotos en privacy |
| 33 | enlaces_rotos_raiz | Ingeniería Web | Enlaces internos rotos en la sección (raíz) | diaria | aviso · 16 enlaces internos rotos en (raíz) |
| 34 | enlaces_rotos_us | Ingeniería Web | Enlaces internos rotos en la sección us | diaria | aviso · 72 enlaces internos rotos en us |
| 35 | favicon | Ingeniería Web | Favicon declarado en todas las páginas | mensual | aviso · 4 páginas sin favicon declarado |
| 36 | feed_valido | Analista de Datos | Feeds RSS/Atom con XML válido | semanal | ok · Este sitio no publica feed RSS |
| 37 | h1_unico_en | Jefa de SEO | Un H1 único por página en la sección en | semanal | ok · Un H1 por página en en |
| 38 | h1_unico_es | Jefa de SEO | Un H1 único por página en la sección es | semanal | ok · Un H1 por página en es |
| 39 | h1_unico_privacidad | Jefa de SEO | Un H1 único por página en la sección privacidad | semanal | ok · Un H1 por página en privacidad |
| 40 | h1_unico_privacy | Jefa de SEO | Un H1 único por página en la sección privacy | semanal | ok · Un H1 por página en privacy |
| 41 | h1_unico_raiz | Jefa de SEO | Un H1 único por página en la sección (raíz) | semanal | aviso · 2 páginas sin un H1 único en (raíz) |
| 42 | h1_unico_us | Jefa de SEO | Un H1 único por página en la sección us | semanal | ok · Un H1 por página en us |
| 43 | h2_presente_en | Jefa de SEO | Subtitulos H2 presentes en la seccion en | semanal | ok · Subtitulos H2 presentes en en |
| 44 | h2_presente_es | Jefa de SEO | Subtitulos H2 presentes en la seccion es | semanal | ok · Subtitulos H2 presentes en es |
| 45 | h2_presente_privacidad | Jefa de SEO | Subtitulos H2 presentes en la seccion privacidad | semanal | ok · Subtitulos H2 presentes en privacidad |
| 46 | h2_presente_privacy | Jefa de SEO | Subtitulos H2 presentes en la seccion privacy | semanal | ok · Subtitulos H2 presentes en privacy |
| 47 | h2_presente_raiz | Jefa de SEO | Subtitulos H2 presentes en la seccion (raíz) | semanal | aviso · 1 paginas sin ningun <h2> en (raíz) |
| 48 | h2_presente_us | Jefa de SEO | Subtitulos H2 presentes en la seccion us | semanal | ok · Subtitulos H2 presentes en us |
| 49 | heading_orden_en | Jefa de SEO | Orden de encabezados sin saltos en la seccion en | semanal | ok · Orden de encabezados correcto en en |
| 50 | heading_orden_es | Jefa de SEO | Orden de encabezados sin saltos en la seccion es | semanal | ok · Orden de encabezados correcto en es |
| 51 | heading_orden_privacidad | Jefa de SEO | Orden de encabezados sin saltos en la seccion privacidad | semanal | ok · Orden de encabezados correcto en privacidad |
| 52 | heading_orden_privacy | Jefa de SEO | Orden de encabezados sin saltos en la seccion privacy | semanal | ok · Orden de encabezados correcto en privacy |
| 53 | heading_orden_raiz | Jefa de SEO | Orden de encabezados sin saltos en la seccion (raíz) | semanal | aviso · 1 paginas que saltan niveles de encabezado en (raíz) |
| 54 | heading_orden_us | Jefa de SEO | Orden de encabezados sin saltos en la seccion us | semanal | aviso · 22 paginas que saltan niveles de encabezado en us |
| 55 | html_lang_en | Ingeniería Web | Atributo lang en <html> en la seccion en | mensual | ok · Atributo lang presente en en |
| 56 | html_lang_es | Ingeniería Web | Atributo lang en <html> en la seccion es | mensual | ok · Atributo lang presente en es |
| 57 | html_lang_privacidad | Ingeniería Web | Atributo lang en <html> en la seccion privacidad | mensual | ok · Atributo lang presente en privacidad |
| 58 | html_lang_privacy | Ingeniería Web | Atributo lang en <html> en la seccion privacy | mensual | ok · Atributo lang presente en privacy |
| 59 | html_lang_raiz | Ingeniería Web | Atributo lang en <html> en la seccion (raíz) | mensual | aviso · 1 paginas sin atributo lang en <html> en (raíz) |
| 60 | html_lang_us | Ingeniería Web | Atributo lang en <html> en la seccion us | mensual | ok · Atributo lang presente en us |
| 61 | img_alt_en | Ingeniería Web | Imágenes con texto alternativo en la sección en | semanal | ok · Todas las imágenes con alt en en |
| 62 | img_alt_es | Ingeniería Web | Imágenes con texto alternativo en la sección es | semanal | ok · Todas las imágenes con alt en es |
| 63 | img_alt_privacidad | Ingeniería Web | Imágenes con texto alternativo en la sección privacidad | semanal | ok · Todas las imágenes con alt en privacidad |
| 64 | img_alt_privacy | Ingeniería Web | Imágenes con texto alternativo en la sección privacy | semanal | ok · Todas las imágenes con alt en privacy |
| 65 | img_alt_raiz | Ingeniería Web | Imágenes con texto alternativo en la sección (raíz) | semanal | aviso · 1 páginas con imágenes sin alt en (raíz) |
| 66 | img_alt_us | Ingeniería Web | Imágenes con texto alternativo en la sección us | semanal | aviso · 24 páginas con imágenes sin alt en us |
| 67 | img_src_existe_en | Ingeniería Web | Imagenes internas que existen en la seccion en | diaria | ok · Todas las imagenes internas existen en en |
| 68 | img_src_existe_es | Ingeniería Web | Imagenes internas que existen en la seccion es | diaria | ok · Todas las imagenes internas existen en es |
| 69 | img_src_existe_privacidad | Ingeniería Web | Imagenes internas que existen en la seccion privacidad | diaria | ok · Todas las imagenes internas existen en privacidad |
| 70 | img_src_existe_privacy | Ingeniería Web | Imagenes internas que existen en la seccion privacy | diaria | ok · Todas las imagenes internas existen en privacy |
| 71 | img_src_existe_raiz | Ingeniería Web | Imagenes internas que existen en la seccion (raíz) | diaria | aviso · 3 imagenes internas que no existen en (raíz) |
| 72 | img_src_existe_us | Ingeniería Web | Imagenes internas que existen en la seccion us | diaria | aviso · 24 imagenes internas que no existen en us |
| 73 | jsonld_en | Jefa de SEO | Datos estructurados (schema.org) en la sección en | semanal | ok · Datos estructurados presentes en en |
| 74 | jsonld_es | Jefa de SEO | Datos estructurados (schema.org) en la sección es | semanal | ok · Datos estructurados presentes en es |
| 75 | jsonld_privacidad | Jefa de SEO | Datos estructurados (schema.org) en la sección privacidad | semanal | ok · Datos estructurados presentes en privacidad |
| 76 | jsonld_privacy | Jefa de SEO | Datos estructurados (schema.org) en la sección privacy | semanal | ok · Datos estructurados presentes en privacy |
| 77 | jsonld_raiz | Jefa de SEO | Datos estructurados (schema.org) en la sección (raíz) | semanal | aviso · 1 páginas sin datos estructurados en (raíz) |
| 78 | jsonld_us | Jefa de SEO | Datos estructurados (schema.org) en la sección us | semanal | ok · Datos estructurados presentes en us |
| 79 | lang_html | Cumplimiento y Transparencia | Atributo lang en <html> de todas las páginas | mensual | aviso · 1 páginas sin atributo lang en <html> |
| 80 | logo_marca_en | Ingeniería Web | Logo o nombre de marca visible en la seccion en | semanal | ok · Marca o logo presente en en |
| 81 | logo_marca_es | Ingeniería Web | Logo o nombre de marca visible en la seccion es | semanal | ok · Marca o logo presente en es |
| 82 | logo_marca_privacidad | Ingeniería Web | Logo o nombre de marca visible en la seccion privacidad | semanal | ok · Marca o logo presente en privacidad |
| 83 | logo_marca_privacy | Ingeniería Web | Logo o nombre de marca visible en la seccion privacy | semanal | ok · Marca o logo presente en privacy |
| 84 | logo_marca_raiz | Ingeniería Web | Logo o nombre de marca visible en la seccion (raíz) | semanal | aviso · 1 paginas sin el nombre de marca ni logo en (raíz) |
| 85 | logo_marca_us | Ingeniería Web | Logo o nombre de marca visible en la seccion us | semanal | ok · Marca o logo presente en us |
| 86 | meta_charset_en | Ingeniería Web | Codificacion <meta charset> en la seccion en | mensual | ok · charset declarado en en |
| 87 | meta_charset_es | Ingeniería Web | Codificacion <meta charset> en la seccion es | mensual | ok · charset declarado en es |
| 88 | meta_charset_privacidad | Ingeniería Web | Codificacion <meta charset> en la seccion privacidad | mensual | ok · charset declarado en privacidad |
| 89 | meta_charset_privacy | Ingeniería Web | Codificacion <meta charset> en la seccion privacy | mensual | ok · charset declarado en privacy |
| 90 | meta_charset_raiz | Ingeniería Web | Codificacion <meta charset> en la seccion (raíz) | mensual | aviso · 1 paginas sin <meta charset> en (raíz) |
| 91 | meta_charset_us | Ingeniería Web | Codificacion <meta charset> en la seccion us | mensual | ok · charset declarado en us |
| 92 | metas_duplicadas | Jefa de SEO | Meta descripciones repetidas en varias páginas | semanal | ok · Cada página tiene su meta descripción |
| 93 | metas_unicas_en | Jefa de SEO | Meta descripciones unicas dentro de la seccion en | semanal | ok · Meta descripciones unicas en en |
| 94 | metas_unicas_es | Jefa de SEO | Meta descripciones unicas dentro de la seccion es | semanal | ok · Meta descripciones unicas en es |
| 95 | metas_unicas_privacidad | Jefa de SEO | Meta descripciones unicas dentro de la seccion privacidad | semanal | ok · Meta descripciones unicas en privacidad |
| 96 | metas_unicas_privacy | Jefa de SEO | Meta descripciones unicas dentro de la seccion privacy | semanal | ok · Meta descripciones unicas en privacy |
| 97 | metas_unicas_raiz | Jefa de SEO | Meta descripciones unicas dentro de la seccion (raíz) | semanal | ok · Meta descripciones unicas en (raíz) |
| 98 | metas_unicas_us | Jefa de SEO | Meta descripciones unicas dentro de la seccion us | semanal | ok · Meta descripciones unicas en us |
| 99 | ofertas_frescas | Analista de Datos | Las ofertas se refrescan a tiempo | diaria | ok · 600 ofertas vivas y recientes |
| 100 | og_imagen_en | Jefa de SEO | Imagen social (og:image) declarada y real en la seccion en | semanal | ok · og:image correcto en en |
| 101 | og_imagen_es | Jefa de SEO | Imagen social (og:image) declarada y real en la seccion es | semanal | ok · og:image correcto en es |
| 102 | og_imagen_privacidad | Jefa de SEO | Imagen social (og:image) declarada y real en la seccion privacidad | semanal | aviso · 1 paginas con og:image ausente o rota en privacidad |
| 103 | og_imagen_privacy | Jefa de SEO | Imagen social (og:image) declarada y real en la seccion privacy | semanal | aviso · 1 paginas con og:image ausente o rota en privacy |
| 104 | og_imagen_raiz | Jefa de SEO | Imagen social (og:image) declarada y real en la seccion (raíz) | semanal | aviso · 1 paginas con og:image ausente o rota en (raíz) |
| 105 | og_imagen_us | Jefa de SEO | Imagen social (og:image) declarada y real en la seccion us | semanal | ok · og:image correcto en us |
| 106 | open_graph_en | Jefa de SEO | Open Graph para compartir en redes en la sección en | semanal | ok · Open Graph completo en en |
| 107 | open_graph_es | Jefa de SEO | Open Graph para compartir en redes en la sección es | semanal | ok · Open Graph completo en es |
| 108 | open_graph_privacidad | Jefa de SEO | Open Graph para compartir en redes en la sección privacidad | semanal | aviso · 1 páginas sin Open Graph completo en privacidad |
| 109 | open_graph_privacy | Jefa de SEO | Open Graph para compartir en redes en la sección privacy | semanal | aviso · 1 páginas sin Open Graph completo en privacy |
| 110 | open_graph_raiz | Jefa de SEO | Open Graph para compartir en redes en la sección (raíz) | semanal | aviso · 1 páginas sin Open Graph completo en (raíz) |
| 111 | open_graph_us | Jefa de SEO | Open Graph para compartir en redes en la sección us | semanal | ok · Open Graph completo en us |
| 112 | robots_sitemap | Cumplimiento y Transparencia | robots.txt presente y con el sitemap indicado | semanal | ok · robots.txt presente y con el sitemap indicado |
| 113 | seo_meta_en | Jefa de SEO | Meta descripción en la sección en | semanal | ok · Meta descripción presente en 8 páginas de en |
| 114 | seo_meta_es | Jefa de SEO | Meta descripción en la sección es | semanal | ok · Meta descripción presente en 8 páginas de es |
| 115 | seo_meta_privacidad | Jefa de SEO | Meta descripción en la sección privacidad | semanal | ok · Meta descripción presente en 1 páginas de privacidad |
| 116 | seo_meta_privacy | Jefa de SEO | Meta descripción en la sección privacy | semanal | ok · Meta descripción presente en 1 páginas de privacy |
| 117 | seo_meta_raiz | Jefa de SEO | Meta descripción en la sección (raíz) | semanal | aviso · 1 páginas sin meta descripción útil en (raíz) |
| 118 | seo_meta_us | Jefa de SEO | Meta descripción en la sección us | semanal | ok · Meta descripción presente en 26 páginas de us |
| 119 | seo_titulos_en | Jefa de SEO | Títulos <title> mejorables en la sección en | semanal | aviso · 2 páginas con el título mejorable en en |
| 120 | seo_titulos_es | Jefa de SEO | Títulos <title> mejorables en la sección es | semanal | aviso · 4 páginas con el título mejorable en es |
| 121 | seo_titulos_privacidad | Jefa de SEO | Títulos <title> mejorables en la sección privacidad | semanal | ok · Títulos correctos en 1 páginas de privacidad |
| 122 | seo_titulos_privacy | Jefa de SEO | Títulos <title> mejorables en la sección privacy | semanal | ok · Títulos correctos en 1 páginas de privacy |
| 123 | seo_titulos_raiz | Jefa de SEO | Títulos <title> mejorables en la sección (raíz) | semanal | aviso · 1 páginas con el título mejorable en (raíz) |
| 124 | seo_titulos_us | Jefa de SEO | Títulos <title> mejorables en la sección us | semanal | aviso · 4 páginas con el título mejorable en us |
| 125 | sin_placeholder_en | Jefa de SEO | Sin texto de relleno en la seccion en | semanal | ok · Sin texto de relleno en en |
| 126 | sin_placeholder_es | Jefa de SEO | Sin texto de relleno en la seccion es | semanal | aviso · 1 paginas con texto de relleno o pendiente en es |
| 127 | sin_placeholder_privacidad | Jefa de SEO | Sin texto de relleno en la seccion privacidad | semanal | ok · Sin texto de relleno en privacidad |
| 128 | sin_placeholder_privacy | Jefa de SEO | Sin texto de relleno en la seccion privacy | semanal | ok · Sin texto de relleno en privacy |
| 129 | sin_placeholder_raiz | Jefa de SEO | Sin texto de relleno en la seccion (raíz) | semanal | ok · Sin texto de relleno en (raíz) |
| 130 | sin_placeholder_us | Jefa de SEO | Sin texto de relleno en la seccion us | semanal | ok · Sin texto de relleno en us |
| 131 | sitemap_cobertura | Jefa de SEO | Páginas públicas que faltan en el sitemap | semanal | aviso · 28 páginas públicas no están en el sitemap |
| 132 | sitemap_huerfanos | Jefa de SEO | URLs del sitemap que ya no tienen página | semanal | ok · El sitemap no tiene URLs huérfanas |
| 133 | texto_pobre_en | Analista de Conversión | Páginas con poco contenido en la sección en | semanal | ok · Contenido suficiente en en |
| 134 | texto_pobre_es | Analista de Conversión | Páginas con poco contenido en la sección es | semanal | ok · Contenido suficiente en es |
| 135 | texto_pobre_privacidad | Analista de Conversión | Páginas con poco contenido en la sección privacidad | semanal | ok · Contenido suficiente en privacidad |
| 136 | texto_pobre_privacy | Analista de Conversión | Páginas con poco contenido en la sección privacy | semanal | ok · Contenido suficiente en privacy |
| 137 | texto_pobre_raiz | Analista de Conversión | Páginas con poco contenido en la sección (raíz) | semanal | aviso · 2 páginas con poco texto en (raíz) |
| 138 | texto_pobre_us | Analista de Conversión | Páginas con poco contenido en la sección us | semanal | ok · Contenido suficiente en us |
| 139 | titulos_duplicados | Jefa de SEO | Títulos repetidos en varias páginas | semanal | ok · Cada página tiene un título único |
| 140 | titulos_unicos_en | Jefa de SEO | Titulos unicos dentro de la seccion en | semanal | ok · Titulos unicos en en |
| 141 | titulos_unicos_es | Jefa de SEO | Titulos unicos dentro de la seccion es | semanal | ok · Titulos unicos en es |
| 142 | titulos_unicos_privacidad | Jefa de SEO | Titulos unicos dentro de la seccion privacidad | semanal | ok · Titulos unicos en privacidad |
| 143 | titulos_unicos_privacy | Jefa de SEO | Titulos unicos dentro de la seccion privacy | semanal | ok · Titulos unicos en privacy |
| 144 | titulos_unicos_raiz | Jefa de SEO | Titulos unicos dentro de la seccion (raíz) | semanal | ok · Titulos unicos en (raíz) |
| 145 | titulos_unicos_us | Jefa de SEO | Titulos unicos dentro de la seccion us | semanal | ok · Titulos unicos en us |
| 146 | twitter_card_en | Jefa de SEO | Tarjeta de Twitter/X declarada en la seccion en | semanal | ok · twitter:card en todas las paginas de en |
| 147 | twitter_card_es | Jefa de SEO | Tarjeta de Twitter/X declarada en la seccion es | semanal | ok · twitter:card en todas las paginas de es |
| 148 | twitter_card_privacidad | Jefa de SEO | Tarjeta de Twitter/X declarada en la seccion privacidad | semanal | aviso · 1 paginas sin twitter:card en privacidad |
| 149 | twitter_card_privacy | Jefa de SEO | Tarjeta de Twitter/X declarada en la seccion privacy | semanal | aviso · 1 paginas sin twitter:card en privacy |
| 150 | twitter_card_raiz | Jefa de SEO | Tarjeta de Twitter/X declarada en la seccion (raíz) | semanal | aviso · 2 paginas sin twitter:card en (raíz) |
| 151 | twitter_card_us | Jefa de SEO | Tarjeta de Twitter/X declarada en la seccion us | semanal | aviso · 2 paginas sin twitter:card en us |
| 152 | viewport | Ingeniería Web | Meta viewport para móvil en todas las páginas | mensual | aviso · 1 páginas sin meta viewport |
