# MOTORES — Promozia

Equipo **Equipo de Motores · Promozia**. Total: **12 motores reales** de la fábrica (tope 200). Corren juntos cada noche (`motores/ejecutar.py`, workflow `fabrica-motores.yml`). Trabajan solo dentro de este negocio; no tocan precios ni pagos y no publican nada solos.

| # | Motor | Rol | Qué vigila | Frecuencia | Último estado |
|---|---|---|---|---|---|
| 1 | cupones_validos | Cumplimiento y Transparencia | Cupones con tienda y enlace | diaria | ok · 25 cupones con tienda y enlace |
| 2 | datos_frescos | Analista de Datos | Datos que llevan demasiado tiempo sin actualizarse | diaria | ok · Los datos con fecha están frescos (<=10 días) |
| 3 | datos_validos | Analista de Datos | Archivos de datos con JSON válido | diaria | ok · Todos los data/*.json son JSON válido |
| 4 | enlaces_externos_https | Ingeniería Web | Enlaces que usan http:// en vez de https:// | semanal | ok · Ningún enlace usa http:// inseguro |
| 5 | favicon | Ingeniería Web | Favicon declarado en todas las páginas | mensual | aviso · 4 páginas sin favicon declarado |
| 6 | metas_duplicadas | Jefa de SEO | Meta descripciones repetidas en varias páginas | semanal | ok · Cada página tiene su meta descripción |
| 7 | ofertas_frescas | Analista de Datos | Las ofertas se refrescan a tiempo | diaria | ok · 600 ofertas vivas y recientes |
| 8 | robots_sitemap | Cumplimiento y Transparencia | robots.txt presente y con el sitemap indicado | semanal | ok · robots.txt presente y con el sitemap indicado |
| 9 | sitemap_cobertura | Jefa de SEO | Páginas públicas que faltan en el sitemap | semanal | aviso · 26 páginas públicas no están en el sitemap |
| 10 | sitemap_huerfanos | Jefa de SEO | URLs del sitemap que ya no tienen página | semanal | ok · El sitemap no tiene URLs huérfanas |
| 11 | titulos_duplicados | Jefa de SEO | Títulos repetidos en varias páginas | semanal | ok · Cada página tiene un título único |
| 12 | viewport | Ingeniería Web | Meta viewport para móvil en todas las páginas | mensual | aviso · 1 páginas sin meta viewport |
