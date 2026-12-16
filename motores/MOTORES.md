# MOTORES — Promozia

Equipo **Equipo de Motores · Promozia**. Total: **24 motores reales** de la fábrica (tope 200). Corren juntos cada noche (`motores/ejecutar.py`, workflow `fabrica-motores.yml`). Trabajan solo dentro de este negocio; no tocan precios ni pagos y no publican nada solos.

| # | Motor | Rol | Qué vigila | Frecuencia | Último estado |
|---|---|---|---|---|---|
| 1 | cupones_validos | Cumplimiento y Transparencia | Cupones con tienda y enlace | diaria | ok · 25 cupones con tienda y enlace |
| 2 | datos_frescos | Analista de Datos | Datos que llevan demasiado tiempo sin actualizarse | diaria | ok · Los datos con fecha están frescos (<=10 días) |
| 3 | datos_validos | Analista de Datos | Archivos de datos con JSON válido | diaria | ok · Todos los data/*.json son JSON válido |
| 4 | enlaces_externos_https | Ingeniería Web | Enlaces que usan http:// en vez de https:// | semanal | pendiente ·  |
| 5 | enlaces_rotos_en | Ingeniería Web | Enlaces internos rotos en la sección en | diaria | ok · Sin enlaces internos rotos en en |
| 6 | enlaces_rotos_es | Ingeniería Web | Enlaces internos rotos en la sección es | diaria | ok · Sin enlaces internos rotos en es |
| 7 | enlaces_rotos_privacidad | Ingeniería Web | Enlaces internos rotos en la sección privacidad | diaria | ok · Sin enlaces internos rotos en privacidad |
| 8 | enlaces_rotos_privacy | Ingeniería Web | Enlaces internos rotos en la sección privacy | diaria | ok · Sin enlaces internos rotos en privacy |
| 9 | enlaces_rotos_raiz | Ingeniería Web | Enlaces internos rotos en la sección (raíz) | diaria | aviso · 16 enlaces internos rotos en (raíz) |
| 10 | enlaces_rotos_us | Ingeniería Web | Enlaces internos rotos en la sección us | diaria | aviso · 66 enlaces internos rotos en us |
| 11 | favicon | Ingeniería Web | Favicon declarado en todas las páginas | mensual | pendiente ·  |
| 12 | feed_valido | Analista de Datos | Feeds RSS/Atom con XML válido | semanal | ok · Este sitio no publica feed RSS |
| 13 | img_alt_en | Ingeniería Web | Imágenes con texto alternativo en la sección en | semanal | ok · Todas las imágenes con alt en en |
| 14 | img_alt_es | Ingeniería Web | Imágenes con texto alternativo en la sección es | semanal | ok · Todas las imágenes con alt en es |
| 15 | img_alt_privacidad | Ingeniería Web | Imágenes con texto alternativo en la sección privacidad | semanal | ok · Todas las imágenes con alt en privacidad |
| 16 | img_alt_raiz | Ingeniería Web | Imágenes con texto alternativo en la sección (raíz) | semanal | aviso · 1 páginas con imágenes sin alt en (raíz) |
| 17 | lang_html | Cumplimiento y Transparencia | Atributo lang en <html> de todas las páginas | mensual | aviso · 1 páginas sin atributo lang en <html> |
| 18 | metas_duplicadas | Jefa de SEO | Meta descripciones repetidas en varias páginas | semanal | ok · Cada página tiene su meta descripción |
| 19 | ofertas_frescas | Analista de Datos | Las ofertas se refrescan a tiempo | diaria | ok · 600 ofertas vivas y recientes |
| 20 | robots_sitemap | Cumplimiento y Transparencia | robots.txt presente y con el sitemap indicado | semanal | pendiente ·  |
| 21 | sitemap_cobertura | Jefa de SEO | Páginas públicas que faltan en el sitemap | semanal | pendiente ·  |
| 22 | sitemap_huerfanos | Jefa de SEO | URLs del sitemap que ya no tienen página | semanal | ok · El sitemap no tiene URLs huérfanas |
| 23 | titulos_duplicados | Jefa de SEO | Títulos repetidos en varias páginas | semanal | pendiente ·  |
| 24 | viewport | Ingeniería Web | Meta viewport para móvil en todas las páginas | mensual | aviso · 1 páginas sin meta viewport |
