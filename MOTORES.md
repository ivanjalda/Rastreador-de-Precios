# MOTORES — Promozia

Equipo **Radar** (RIGEL (Dirección de Ecommerce, Marca y Monetización; ventas por afiliación)). Total: **107 motores reales** (23 existentes que ya funcionaban + 84 nuevos). Motores nuevos de ventas/captación: 49 de 84 (al menos la mitad: sí). Todos trabajan solo dentro de este negocio.

Los motores nuevos corren juntos en UNA pasada diaria (`motores/ejecutar.py`, workflow `motores.yml`, menos de 4 minutos); los semanales y mensuales rotan solos por día. Los existentes mantienen sus propios workflows.

Reglas: nada de precios, pagos, Stripe, códigos de descuento, correos a clientes ni publicaciones públicas sin aprobación (quedan como PROPUESTA en `propuestas/` o pasan por el aviso de Telegram «🚫 No publicar»). Sin secretos ni datos personales en el repo.

| # | Motor | Rol | Qué hace | Datos | Frecuencia | Ventas | Estado |
|---|---|---|---|---|---|---|---|
| 1 | ofertas_precios | Analista de Precios y Ofertas | Reúne ofertas vivas de tiendas fiables y retira las que caducan (engines.py · precios) | feeds públicos de ofertas | cada 3 h (motores.yml) | sí | activo |
| 2 | noticias_consumo | Editor de Noticias y Guías | 120 noticias reales de consumo con su fuente (engines.py · noticias) | RSS y Google News | cada 3 h (motores.yml) |  | activo |
| 3 | muestras_gratis | Analista de Precios y Ofertas | Muestras y cosas gratis vivas, retira las caducadas (engines.py · gratis) | feeds públicos | cada 3 h (motores.yml) | sí | activo |
| 4 | cupones_vivos | Analista de Precios y Ofertas | Cupones vivos de tiendas fiables ES/EE. UU. (engines.py · cupones) | feeds públicos | cada 3 h (motores.yml) | sí | activo |
| 5 | calendario_campanas | Jefe de Crecimiento y Afiliados | Calendario de 17 campañas con cuenta atrás (engines.py · atracción) | fechas del año | cada 3 h (motores.yml) | sí | activo |
| 6 | diseno_temporada | Responsable de Redes | Tema visual de temporada de la web (engines.py · diseño) | calendario | cada 3 h (motores.yml) |  | activo |
| 7 | escaparate | Analista de Conversión | Monta la portada con los destacados de España y EE. UU. (engines.py · escaparate) | ofertas vivas | cada 3 h (motores.yml) | sí | activo |
| 8 | marketing_dia | Responsable de Redes | Publicación del día lista para redes en español e inglés (engines.py · marketing) | ofertas del día | cada 3 h (motores.yml) | sí | activo |
| 9 | ebay_ofertas | Analista de Precios y Ofertas | Lee ofertas de eBay para ampliar el catálogo (fetch_ebay.py) | API de eBay | cada 4 h (radar_update.yml) | sí | activo |
| 10 | radar_precios | Analista de Precios y Ofertas | Radar con historial de precios y reglas de ahorro real (deal_radar_engine.py) | ofertas + historial | cada 4 h (radar_update.yml) | sí | activo |
| 11 | alertas_telegram | Responsable de Alertas y Email | Avisos de bajada de precio por Telegram (telegram_notifier.py) | alertas + Telegram | cada 4 h (radar_update.yml) | sí | activo |
| 12 | mejora_diaria | Jefa de SEO y Páginas de Tienda | Añade productos vigilados, páginas para Google/Bing y revisa la calidad (growth.py) | watchlist + web | diario (improve_daily.yml) | sí | activo |
| 13 | mantenimiento_web | Ingeniería Web | Revisa y arregla la web automáticamente (maintenance.py) | web + repo | cada 6 h (maintenance.yml) |  | activo |
| 14 | publicacion_social | Responsable de Redes | Publica en redes con veto de 2 horas «No publicar» (social_poster.py) | cola + Telegram + Meta | diario (social_daily.yml) | sí | activo si hay token |
| 15 | revision_social | Cumplimiento y Afiliación | Revisa cada publicación: imagen con logo, ES/EN, sin promesas (social_review.py) | cola de redes | con cada publicación |  | activo |
| 16 | competencia | Analista de Conversión | Estudio semanal de señales de venta de la competencia (competencia.py) | páginas públicas | semanal (semanal.yml) | sí | activo |
| 17 | analitica_semanal | Analista de Conversión | Resumen semanal de visitas y clics (analitica_semanal.py) | colector de analítica | semanal (semanal.yml) |  | activo |
| 18 | prediccion_semanal | Analista de Precios y Ofertas | Previsión semanal sin inventar con pocos datos (prediccion_semanal.py) | histórico propio | semanal (semanal.yml) |  | activo |
| 19 | suscriptores | Responsable de Alertas y Email | Recuento de altas de suscriptores (suscriptores.py) | almacén de altas | diario (motores-diarios.yml) | sí | en seco hasta configurar el almacén |
| 20 | viralidad | Responsable de Redes | Mide qué publicaciones funcionan (viralidad.py) | Meta API | diario (motores-diarios.yml) | sí | en seco hasta tener 6 publicaciones medidas |
| 21 | analitica_inyectada | Ingeniería Web | Mantiene el colector de analítica en todas las páginas (inyectar_analitica.py) | HTML del repo | diario (motores-diarios.yml) |  | activo |
| 22 | asistente_virtual | Analista de Conversión | Base de conocimiento del asistente virtual de la web (asistente/motor.py) | HTML del repo | diario (asistente.yml) | sí | activo |
| 23 | director_yarvis | Ingeniería Web | Estado del negocio para YARVIS (yarvis/director.py) | repo + web | cada 3 h (director-yarvis.yml) |  | activo |
| 24 | titulos_meta | Jefa de SEO y Páginas de Tienda | Audita títulos y descripciones: longitud, vacíos y duplicados en todas las páginas | HTML del repo | diaria |  | ok |
| 25 | schema_json | Jefa de SEO y Páginas de Tienda | Valida que todo el JSON-LD (schema.org) de cada página sea JSON correcto | HTML del repo | diaria |  | ok |
| 26 | hreflang_pares | Jefa de SEO y Páginas de Tienda | Comprueba que cada página con hreflang tenga su par recíproco ES/EN y que apunte a una página que existe | HTML del repo | diaria |  | aviso |
| 27 | sitemap_cobertura | Jefa de SEO y Páginas de Tienda | Compara las páginas del repo con sitemap.xml (faltan, sobran) y valida robots.txt | sitemap.xml + HTML | diaria | sí | ok |
| 28 | enlaces_rotos | Ingeniería Web | Revisa todos los enlaces internos de todas las páginas y lista los que no llevan a ningún archivo | HTML del repo | diaria |  | aviso |
| 29 | alt_imagenes | Jefa de SEO y Páginas de Tienda | Pone texto alternativo (alt) a las imágenes sin él en las páginas generadas (accesibilidad + SEO de imágenes) | HTML de páginas de contenido | diaria | sí | ok |
| 30 | encabezados | Jefa de SEO y Páginas de Tienda | Revisa que cada página tenga un único H1 y que los niveles H2/H3 sigan un orden lógico | HTML del repo | diaria |  | aviso |
| 31 | accesibilidad | Ingeniería Web | Comprueba lo básico de accesibilidad: idioma, viewport, enlaces vacíos y etiquetas de formulario | HTML del repo | diaria |  | ok |
| 32 | contenido_delgado | Editor de Noticias y Guías | Detecta páginas con muy poco texto (riesgo de contenido pobre para Google) y propone ampliarlas | HTML del repo | diaria |  | ok |
| 33 | claims_cumplimiento | Cumplimiento y Afiliación | Rastrea páginas y datos en busca de promesas de ahorro («mejor precio garantizado», «el más barato»), garantías o urgencia falsa | HTML + JSON del repo | diaria |  | ok |
| 34 | disclaimers | Cumplimiento y Afiliación | Comprueba que las páginas de ofertas digan que Promozia no vende y declaren la afiliación (transparencia ante el comprador) | HTML del repo | diaria |  | aviso |
| 35 | secretos_pii | Cumplimiento y Afiliación | Busca claves, tokens y correos personales en un repositorio público (se avisa sin mostrar el valor) | todo el repo | diaria |  | aviso |
| 36 | email_marca | Cumplimiento y Afiliación | Verifica que el contacto visible sea solo el correo de la marca y que no aparezca ningún gmail personal | HTML del repo | diaria |  | ok |
| 37 | uptime_urls | Ingeniería Web | Comprueba que la portada, las páginas clave y los datos respondan 200 desde internet | web pública | diaria |  | ok |
| 38 | actions_salud | Ingeniería Web | Lee las últimas ejecuciones de GitHub Actions de este repo y avisa de las que fallaron en las últimas 24 h | GitHub API | diaria |  | ok |
| 39 | cobertura_legal | Cumplimiento y Afiliación | Comprueba que las páginas legales existan y estén enlazadas en el pie de las páginas principales | HTML del repo | diaria |  | ok |
| 40 | peso_paginas | Ingeniería Web | Mide el peso de páginas, imágenes y JSON públicos y propone aligerar lo que penaliza la carga | archivos del repo | diaria |  | ok |
| 41 | json_publicos_salud | Ingeniería Web | Valida que todos los JSON públicos sean correctos y que sus fechas de «generado» no estén caducadas | *.json del repo | diaria |  | ok |
| 42 | i18n_pares | Jefa de SEO y Páginas de Tienda | Comprueba que cada página tenga su equivalente en el otro idioma y que el selector ES/EN lleve a una página real | HTML del repo | diaria |  | aviso |
| 43 | enlaces_externos | Ingeniería Web | Prueba una muestra rotatoria de enlaces externos (fuentes, tiendas, redes) y avisa de los que devuelven error | web pública | semanal |  | ok · último: 2026-12-09 |
| 44 | canonical_og | Jefa de SEO y Páginas de Tienda | Revisa canonical, Open Graph y Twitter Card de cada página (así se ve al compartirla en redes y en buscadores) | HTML del repo | diaria | sí | ok |
| 45 | noindex_accidental | Jefa de SEO y Páginas de Tienda | Detecta páginas de contenido marcadas noindex por error (se perderían del buscador) | HTML del repo | diaria |  | ok |
| 46 | contenido_mixto | Ingeniería Web | Busca recursos http:// (no seguros) en páginas https, que el navegador bloquea o marca | HTML del repo | diaria |  | ok |
| 47 | paginas_huerfanas | Jefa de SEO y Páginas de Tienda | Encuentra páginas a las que no llega ningún enlace interno (Google las encuentra peor) | HTML del repo | diaria |  | ok |
| 48 | duplicados_texto | Editor de Noticias y Guías | Detecta páginas con el mismo texto (contenido duplicado) para evitar que compitan entre sí | HTML del repo | diaria |  | ok |
| 49 | dimensiones_imagen | Ingeniería Web | Comprueba que las imágenes declaren ancho y alto (evita saltos de diseño al cargar) y usen carga diferida | HTML del repo | diaria |  | aviso |
| 50 | favicon_manifest | Ingeniería Web | Comprueba favicon, manifest y página 404 (señales de una web cuidada y de instalación en móvil) | archivos del repo | diaria |  | aviso |
| 51 | organizacion_schema | Jefa de SEO y Páginas de Tienda | Comprueba que la portada declare Organization/WebSite (schema.org) con logo, contacto de marca y redes | HTML de la portada | diaria | sí | ok |
| 52 | llms_txt | Jefa de SEO y Páginas de Tienda | Publica /llms.txt (guía para buscadores con IA: qué es la marca y sus páginas clave) sin tocar nada más | HTML del repo | diaria | sí | ok |
| 53 | robots_ia | Jefa de SEO y Páginas de Tienda | Revisa robots.txt: que permita a Google/Bing y a los rastreadores de IA y declare el sitemap | robots.txt | diaria | sí | ok |
| 54 | mapa_enlaces_internos | Jefa de SEO y Páginas de Tienda | Cuenta los enlaces internos que recibe cada página clave y propone enlaces nuevos hacia las que menos reciben | HTML del repo | diaria | sí | ok |
| 55 | sitemap_reparar | Jefa de SEO y Páginas de Tienda | Añade al sitemap.xml las páginas publicadas que faltan (solo añade; nunca quita) | sitemap.xml + HTML | diaria | sí | ok |
| 56 | pinterest_pines | Responsable de Redes | Calendario de 7 pines (título, descripción con palabras clave, tablero) con foto real y logo; formato 2:3 | datos propios del negocio | semanal | sí | ok · último: 2026-12-09 |
| 57 | tiktok_ganchos | Responsable de Redes | Guiones de 20-30 s para TikTok/Reels/Shorts con gancho, 3 puntos y cierre; rotan sin repetirse | datos propios + banco de ganchos | semanal (IA) | sí | ok · último: 2026-12-09 |
| 58 | instagram_carruseles | Responsable de Redes | Carruseles de 6 diapositivas (texto por diapositiva + pie con aviso) con capturas reales y logo | datos propios del negocio | semanal | sí | ok · último: 2026-12-09 |
| 59 | youtube_guiones | Responsable de Redes | Guion de vídeo largo (5-7 min) y 3 Shorts con capítulos y descripción optimizada | datos propios + brechas SEO | semanal | sí | ok · último: 2026-12-09 |
| 60 | x_hilos | Responsable de Redes | Hilos de 5 publicaciones para X con el dato del día y enlace a la página que lo explica | datos propios del negocio | semanal | sí | ok · último: 2026-12-09 |
| 61 | linkedin_post | Responsable de Redes | Dos publicaciones semanales para LinkedIn con tono profesional, datos propios y enlace | datos propios del negocio | semanal (IA) | sí | ok · último: 2026-12-09 |
| 62 | reddit_quora | Responsable de Redes | Borradores de respuestas útiles y transparentes para Reddit/Quora/foros (declara que somos la marca, aporta valor antes de enlazar, cero spam) | datos propios + preguntas típicas | semanal (IA) | sí | ok · último: 2026-12-09 |
| 63 | email_bienvenida | Responsable de Alertas y Email | Secuencia de bienvenida de 5 correos (ES y EN) para Brevo: valor primero, venta suave al final | datos propios + guías | mensual (IA) | sí | ok · último: 2026-12-09 |
| 64 | email_reactivacion | Responsable de Alertas y Email | Correos para suscriptores dormidos (30/60/90 días sin abrir): recordatorio útil, encuesta de una pregunta y despedida amable | datos propios del negocio | mensual | sí | ok · último: 2026-12-09 |
| 65 | newsletter_semanal | Responsable de Alertas y Email | Boletín semanal con los 3 datos de la semana y un solo botón, listo para pegar en Brevo | datos propios del negocio | semanal (IA) | sí | ok · último: 2026-12-09 |
| 66 | lead_magnets | Responsable de Alertas y Email | Imanes de suscriptores (plantillas, listas, calendarios) sacados del contenido real para captar el email a cambio de valor | datos propios del negocio | mensual | sí | ok · último: 2026-12-09 |
| 67 | afiliados_socios | Jefe de Crecimiento y Afiliados | Lista de socios y afiliados objetivo con plantilla de contacto honesta y condiciones transparentes | datos propios + tipos de socio | mensual | sí | ok · último: 2026-12-09 |
| 68 | prensa_pitches | Jefe de Crecimiento y Afiliados | Ángulos de prensa y respuestas a periodistas con datos verificables propios | datos propios del negocio | mensual (IA) | sí | ok · último: 2026-12-09 |
| 69 | directorios_gratis | Jefe de Crecimiento y Afiliados | Fichas listas para directorios gratuitos y comparadores (descripción de 60/160/500 caracteres con la marca) | datos propios + lista de directorios | mensual | sí | ok · último: 2026-12-09 |
| 70 | calendario_estacional | Jefe de Crecimiento y Afiliados | Calendario de campañas por fechas reales del sector, con la fecha de preparación de cada contenido | calendario del sector | semanal | sí | ok · último: 2026-12-09 |
| 71 | backlinks_prospectos | Jefe de Crecimiento y Afiliados | Lista de páginas objetivo para conseguir enlaces (recursos, listados, universidades, medios del sector) y plantilla de contacto | tipos de sitio + datos propios | mensual | sí | ok · último: 2026-12-09 |
| 72 | alianzas_comunidades | Jefe de Crecimiento y Afiliados | Alianzas con clubes, comunidades y creadores pequeños del sector (sesión o recurso gratuito a cambio de difusión) | datos propios + tipos de comunidad | mensual | sí | ok · último: 2026-12-09 |
| 73 | referidos_propuesta | Jefe de Crecimiento y Afiliados | Programa de referidos sin dinero en efectivo (recompensa en acceso o contenido) con reglas anti-abuso; SOLO propuesta | datos propios del negocio | mensual | sí | ok · último: 2026-12-09 |
| 74 | pricing_propuesta | Jefe de Monetización | Analiza el precio del plan de pago y propone pruebas (precio, plan anual, prueba gratis) con cálculo de ingresos; SOLO propuesta, nunca toca precios ni Stripe | plan actual + hipótesis | mensual | sí | ok · último: 2026-12-09 |
| 75 | resenas_reales | Jefe de Crecimiento y Afiliados | Gestiona solo opiniones REALES (con permiso, origen y fecha); descarta cualquier otra y prepara la petición honesta | data/opiniones.json | semanal | sí | ok · último: 2026-12-09 |
| 76 | faq_pendientes | Analista de Conversión | Detecta las preguntas frecuentes del negocio que aún no están contestadas en la web y las redacta | FAQ base + texto del sitio | semanal | sí | aviso · último: 2026-12-09 |
| 77 | seo_brechas | Jefa de SEO y Páginas de Tienda | Compara las búsquedas objetivo del negocio con las páginas que ya tenemos y propone las páginas nuevas que faltan (con esquema y preguntas) | lista de búsquedas + páginas del repo | semanal | sí | ok · último: 2026-12-09 |
| 78 | cro_paginas | Analista de Conversión | Puntúa las páginas clave como un visitante impaciente (titular, botón, prueba, preguntas, contacto, aviso) y ordena las que más conversión pierden | páginas clave del repo | diaria | sí | ok |
| 79 | cta_variantes | Analista de Conversión | Propone variantes de titular y botón para las páginas clave (pruebas A/B honestas, sin urgencia falsa) a partir del texto real actual | titulares actuales del repo | semanal | sí | ok · último: 2026-12-09 |
| 80 | ofertas_por_tienda | Jefe de Monetización | Ranking de tiendas por número de ofertas vivas y cuáles faltan en el directorio de afiliación (dónde poner la etiqueta primero) | data/offers.json + stores_directory.json | diaria | sí | ok |
| 81 | huecos_categoria_region | Analista de Precios y Ofertas | Cruza menú × región (moda, tecnología, supermercado, belleza, viajes × ES/EE. UU.) y detecta dónde hay pocas ofertas | data/offers.json | diaria | sí | aviso |
| 82 | calidad_ofertas | Cumplimiento y Afiliación | Audita cada oferta: título, precio, imagen, enlace y tienda; detecta duplicados por título | data/offers.json | diaria |  | aviso |
| 83 | frescura_ofertas | Analista de Precios y Ofertas | Mide la edad de las ofertas y del último ciclo de cada motor de datos (la web promete precios de menos de 48 h) | data/engines.json + status.json | diaria |  | aviso |
| 84 | cupones_calidad | Analista de Precios y Ofertas | Controla los cupones vivos: sin código visible, caducados o de tiendas no verificadas, y propone páginas por tienda | data/coupons.json | diaria | sí | ok |
| 85 | muestras_gratis_calidad | Analista de Precios y Ofertas | Revisa las muestras gratis: tipo, región, duplicados y las mejores para el boletín de EE. UU. | data/free.json | diaria | sí | ok |
| 86 | noticias_cobertura | Editor de Noticias y Guías | Mezcla de noticias por idioma, tipo y fuente; avisa de duplicados y de falta de fuentes distintas | data/news.json | diaria |  | ok |
| 87 | tiendas_directorio | Jefe de Crecimiento y Afiliados | Compara el directorio de tiendas (ES/EE. UU.) con las que tienen ofertas hoy y lista las que no aportan nada | data/stores_directory.json + offers.json | diaria | sí | ok |
| 88 | afiliacion_pendiente | Jefe de Monetización | Comprueba si hay etiquetas de afiliación en data/affiliate.json y calcula cuántas ofertas vivas llevarían comisión si se activan | data/affiliate.json + offers.json | diaria | sí | aviso |
| 89 | historial_precios_salud | Analista de Precios y Ofertas | Comprueba que se esté acumulando historial de precios (la promesa de ahorro real contra 90 días lo necesita) | data/price_history.json + deals.json | diaria |  | aviso |
| 90 | campanas_proximas | Jefe de Crecimiento y Afiliados | Convierte las campañas del calendario en un plan de contenido (qué publicar y cuándo) con cuenta atrás | data/campaigns.json | diaria | sí | ok |
| 91 | ofertas_estrella_redes | Responsable de Redes | Elige las 5 mejores ofertas del día para redes (con foto real y tienda verificada) y escribe el pie de cada una | data/offers.json + brand_images.json | diaria | sí | ok |
| 92 | consultas_nuevas | Jefe de Crecimiento y Afiliados | Propone nuevas consultas de vigilancia a partir de las marcas más repetidas en las ofertas vivas que aún no están en la lista | data/offers.json + watchlist.json | diaria | sí | ok |
| 93 | paginas_tienda_us | Jefa de SEO y Páginas de Tienda | Detecta tiendas grandes de EE. UU. del directorio que aún no tienen página «<tienda> deals today» y propone crearlas | us/ + stores_directory.json | diaria | sí | ok |
| 94 | cupones_por_tienda | Jefa de SEO y Páginas de Tienda | Propone páginas de cupones por tienda (EN/ES) para las tiendas con más cupones vivos hoy | data/coupons.json | diaria | sí | ok |
| 95 | social_cola_salud | Cumplimiento y Afiliación | Revisa la cola de publicaciones en redes: vetadas, pendientes y errores de las últimas ejecuciones | data/social_queue.json + social_log.json | diaria |  | ok |
| 96 | viralidad_lectura | Responsable de Redes | Traduce lo que mide viralidad.json (gancho, formato, franja) en la recomendación del día para el calendario de redes | data/viralidad.json | diaria | sí | ok |
| 97 | suscriptores_estado | Responsable de Alertas y Email | Lee el estado del almacén de suscriptores y avisa de lo que falta para recibir altas reales (alertas por Telegram y correo) | data/suscriptores.json + telegram_bot.json | diaria | sí | aviso |
| 98 | motores_datos_salud | Ingeniería Web | Lee data/engines.json y status.json: motores de datos en error, tiendas omitidas y motivos del descarte | data/engines.json + status.json | diaria |  | ok |
| 99 | fuentes_estado | Ingeniería Web | Comprueba el estado declarado de cada fuente de ofertas (sources.json) y avisa de las caídas o sin usar | data/sources.json | diaria |  | aviso |
| 100 | precios_sospechosos | Cumplimiento y Afiliación | Detecta precios sospechosos (cero, extremadamente bajos o con descuento imposible) antes de que lleguen a la portada | data/offers.json | diaria |  | aviso |
| 101 | paridad_es_us | Analista de Precios y Ofertas | Compara cuántas ofertas, cupones y gratis hay en España y en EE. UU. y avisa del lado que queda cojo | data/offers.json + coupons.json + free.json | diaria | sí | ok |
| 102 | afiliacion_aviso_visible | Cumplimiento y Afiliación | Comprueba que las páginas con enlaces a tiendas muestren el aviso de afiliación y «Promozia no vende» antes del primer enlace | HTML del repo | diaria |  | aviso |
| 103 | premium_alertas_plan | Jefe de Monetización | Prepara el plan Premium de alertas (ilimitadas por Telegram) con hipótesis de precio y bloques de valor; SOLO propuesta, no toca Stripe | plan propuesto + datos de alertas | mensual | sí | ok · último: 2026-12-09 |
| 104 | palabras_clave_ofertas | Jefa de SEO y Páginas de Tienda | Extrae de las ofertas vivas las búsquedas reales que la gente haría (marca + producto + «oferta») y propone titulares para las páginas de categoría | data/offers.json | diaria | sí | ok |
| 105 | telegram_canal_plan | Responsable de Alertas y Email | Plan semanal de 7 mensajes para el canal de Telegram con las ofertas, cupones y gratis del día (borrador con aviso de afiliación) | data/offers.json + coupons.json + free.json | semanal | sí | ok · último: 2026-12-09 |
| 106 | aprendizaje | Analista de Precios y Ofertas | Puntúa de 0 a 100 la utilidad de cada motor en sus últimas 30 ejecuciones (fiabilidad, productividad, eficiencia y valor de ventas) | estado/*.json + API de Actions | diaria |  | ok |
| 107 | evolucion | Analista de Precios y Ofertas | Propone sustitutos para el 10 % peor y motores nuevos para los huecos (solo propone: nunca borra ni apaga nada) | estado/aprendizaje.json | diaria |  | ok |
