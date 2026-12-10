# -*- coding: utf-8 -*-
"""Perfil del negocio: Promozia (promozia.com). Equipo Radar. Solo este negocio."""
MARCA = "Promozia"
EQUIPO = "Radar"
EQUIPO_FIRMA = "Equipo Radar · Promozia"
JEFE_EQUIPO = "Jefatura de Radar"
DIRECCION_TXT = "RIGEL (Dirección de Ecommerce, Marca y Monetización; ventas por afiliación)"
SITE = "https://promozia.com"
EMAIL = "info@promozia.com"
REPO = "ivanjalda/Rastreador-de-Precios"

MODULOS = ["m_comun", "m_ventas_comun", "m_promozia", "m_capa"]

REGLAS_IA = ("Eres parte del equipo de Promozia, rastreador de precios reales, cupones y muestras gratis en España y EE. UU. (español e inglés). "
             "Promozia NO vende, NO cobra y NO envía productos: enseña el mejor precio real y lleva a la tienda; la compra, el pago, el envío y las devoluciones son de cada tienda. "
             "PROHIBIDO: prometer ahorros que no estén en los datos, 'mejor precio garantizado', precios inventados, cupones inventados, urgencia falsa, decir que Promozia vende o cobra. "
             "Si hay enlace de afiliación, se declara. Usa solo los datos que se te dan. Tono claro, positivo y práctico.")

R = {"seo": "Jefa de SEO y Páginas de Tienda", "ed": "Editor de Noticias y Guías", "ing": "Ingeniería Web", "cump": "Cumplimiento y Afiliación",
     "dat": "Analista de Precios y Ofertas", "red": "Responsable de Redes", "email": "Responsable de Alertas y Email", "conv": "Analista de Conversión",
     "crec": "Jefe de Crecimiento y Afiliados", "ventas": "Jefe de Monetización"}

ROLES = {
    R["dat"]: {"persona": "Vigila que cada precio, cupón y muestra gratis sea real, reciente y de una tienda fiable.", "obsesion": "Que ningún precio caducado ni inventado llegue a la web.", "kpis": "ofertas vivas, edad media del precio, tiendas con oferta"},
    R["seo"]: {"persona": "Convierte búsquedas como «ofertas de Walmart hoy» o «cupones Nike» en páginas rápidas, bilingües y con datos de hoy.", "obsesion": "Una página útil por cada tienda y búsqueda de compra que podamos responder con honestidad.", "kpis": "páginas indexadas, brechas cerradas, errores técnicos = 0"},
    R["ed"]: {"persona": "Elige las noticias de consumo y las guías de ahorro que ayudan de verdad, con su fuente.", "obsesion": "Fuente visible en cada noticia y cero titulares engañosos.", "kpis": "noticias vivas, duplicados = 0, frescura"},
    R["crec"]: {"persona": "Busca programas de afiliación, comunidades y alianzas gratuitas para que más gente descubra Promozia.", "obsesion": "Crecer con transparencia: todo enlace de afiliación se declara.", "kpis": "programas activos, enlaces con etiqueta, registros en alertas"},
    R["email"]: {"persona": "Escribe los avisos de precio, el resumen diario y las secuencias que el dueño aprueba.", "obsesion": "Cada mensaje trae un ahorro concreto o no se envía.", "kpis": "suscriptores, aperturas, clics, bajas"},
    R["red"]: {"persona": "Prepara pines, vídeos cortos y carruseles con ofertas reales; todo pasa por el aviso «No publicar».", "obsesion": "Fotos reales con el logo; nada de renders planos ni recortes feos.", "kpis": "piezas aprobadas, guardados, clics"},
    R["conv"]: {"persona": "Mide las páginas como un comprador con prisa y propone pruebas de titular y botón.", "obsesion": "Que el clic a la tienda sea evidente y honesto.", "kpis": "puntuación de conversión, pruebas lanzadas"},
    R["ventas"]: {"persona": "Responsable de los ingresos: afiliación hoy y plan Premium de alertas cuando el dueño lo autorice.", "obsesion": "Ingresos limpios, sin trucos y sin tocar precios por su cuenta.", "kpis": "clics a tienda, etiquetas de afiliación activas, Premium"},
    R["cump"]: {"persona": "Guardián de las reglas: Promozia no vende, la afiliación se declara y no hay promesas de ahorro falsas.", "obsesion": "Cero promesas, aviso de afiliación visible y sin datos personales en un repo público.", "kpis": "incumplimientos = 0"},
    R["ing"]: {"persona": "Mantiene la web rápida, accesible y sin enlaces rotos, a coste cero.", "obsesion": "Que todo cargue rápido y nada devuelva error.", "kpis": "enlaces rotos = 0, peso de página, ejecuciones en verde"},
}
ROLES_INTRO = "Roles del equipo Radar. Reportan a RIGEL (monetización) mediante INFORME_AL_DIRECTOR.md. Promozia no vende ni cobra: gana por afiliación y, más adelante, Premium."
ROL_DE = {}

NECESITA_DUENO = [
    "Darse de alta (gratis) en los programas de afiliación de Amazon y otras tiendas y pegar las etiquetas en `data/affiliate.json` (hoy vacías): sin eso no hay ingresos.",
    "Crear el bot de Telegram con @BotFather y poner su nombre en `data/telegram_bot.json` para activar las alertas personales.",
    "Aprobar (o descartar) las propuestas en `propuestas/` (redes, correos, directorios); nada de eso se envía ni se publica solo.",
]

PERFIL = {"SITE": SITE, "EQUIPO_FIRMA": EQUIPO_FIRMA, "ROL_DE": ROL_DE, "REGLAS_IA": REGLAS_IA, "MARCA": MARCA, "EMAIL": EMAIL}

CFG = {
    "MARCA": MARCA,
    "DESCRIPCION": "Promozia rastrea precios reales, ofertas verificadas, cupones y muestras gratis de tiendas fiables de España y EE. UU., en español e inglés. No vende: lleva a la tienda.",
    "SKIP": ("googleca", "kit", "tests", "asistente", "cloudflare", "assets"),
    "ALT_PREFIXES": ("es/", "en/", "us/"),
    "DISC_RE": r"no vende|doesn't sell|does not sell|afiliaci|affiliate|directamente en la tienda|directly (from|in|on) the store|buy directly|compras directamente",
    "DISC_DESC": "Comprueba que las páginas de ofertas digan que Promozia no vende y declaren la afiliación (transparencia ante el comprador)",
    "CLAIMS_EXTRA": [r"mejor precio garantizado", r"lowest price (guarantee|guaranteed)", r"el m[aá]s barato de (internet|espa[ñn]a)", r"cheapest (price )?(online|anywhere|in the world)", r"ahorra(r[aá]s)? (siempre|garantizad)"],
    "CLAIMS_DESC": "Rastrea páginas y datos en busca de promesas de ahorro («mejor precio garantizado», «el más barato»), garantías o urgencia falsa",
    "LEGAL_FILES": ["privacidad/index.html", "privacy/index.html"],
    "LEGAL_LINK_RE": r"privacidad|privacy",
    "KEY_PAGES": ["index.html", "es/index.html", "en/index.html", "us/index.html", "es/cupones/index.html", "en/coupons/index.html", "es/gratis/index.html", "en/free/index.html"],
    "UPTIME": ["/", "/es/", "/en/", "/us/", "/es/cupones/", "/en/coupons/", "/data/offers.json", "/sitemap.xml", "/privacidad/"],
    "SITEMAPS_EXTRA": ["sitemap-us.xml"],
    "JSON_EDAD_MAX": 3,
    "MIN_PALABRAS": 80,
    "HASHTAGS": "#ofertas #chollos #deals #coupons #ahorro",
    "TABLERO": "Ofertas reales de hoy",
    "AVISO_SOCIAL": "Aviso: Promozia no vende; enlaza a la tienda y puede recibir comisión por enlaces de afiliación (siempre declarado). Precios del momento de la comprobación.",
    "AVISO_IA": "Los precios cambian: indica siempre la fecha de comprobación y que Promozia no vende.",
    "AVISO_PAG": "aviso de afiliación y «Promozia no vende»",
    "FUENTE_DATOS": "data/offers.json (precios comprobados cada 3 horas)",
    "CTA_TXT": "Mira la oferta real en Promozia",
    "POR_QUE": "Porque un precio solo es chollo si baja de verdad contra la media real.",
    "COMO": "contra la media real de los últimos 90 días y solo en tiendas verificadas",
    "LIMITE": "Los precios pueden cambiar en cualquier momento: comprueba el precio final en la tienda.",
    "GANCHOS": ["{t}: ¿chollo de verdad o solo parece?", "Así comprobamos que «{t}» está barato de verdad", "{d}: lo que nadie te cuenta antes de comprar", "3 señales de que «{t}» merece la pena"],
    "FOROS": ["r/frugal (leer normas)", "Quora", "r/Chollos y foros de ahorro (leer normas)", "Quora en español"],
    "PREGUNTA": "¿Cómo sé si una oferta es real?",
    "LEAD_MAGNETS": ["Calendario de campañas del año con fechas de Black Friday, Prime Day y rebajas (PDF con logo)", "Lista de comprobación «¿es un chollo de verdad?» en 7 pasos", "Plantilla para seguir el precio de 10 productos que quieres comprar", "Guía de muestras gratis por correo en EE. UU. (solo enlaces comprobados)"],
    "SOCIOS": ["Blogs de ahorro y consumo de España y EE. UU.", "Newsletters de ofertas y finanzas personales", "Comunidades de Telegram y Discord de chollos", "Creadores pequeños de vídeos de compras", "Webs de cupones que quieran contenido propio verificado"],
    "ANGULOS_PRENSA": ["«Un rastreador que mide el ahorro contra la media real de 90 días, no contra el precio tachado»", "«Qué tiendas son fiables: los 5 criterios con prueba pública»", "«Cuánto cambian los precios en Black Friday: datos propios»"],
    "DIRECTORIOS": ["Product Hunt", "AlternativeTo", "SaaSHub", "BetaList", "Indie Hackers", "Listados de herramientas de ahorro (GitHub awesome-lists)", "Directorios de comparadores de precios"],
    "BACKLINKS": ["Páginas de «mejores webs de ofertas» y «herramientas para ahorrar»", "Blogs de finanzas personales con sección de recursos", "Universidades y bibliotecas con guías de consumo responsable", "Medios locales con sección de consumo"],
    "ALIANZAS": ["Comunidades de ahorro y consumo en Telegram/Discord", "Asociaciones de consumidores", "Blogs de estudiantes y familias"],
    "TEMA_MAIL": "ahorrar en las compras",
    "RECURSO": "una guía gratuita del calendario de ofertas con datos propios",
    "RECOMPENSA": "alertas de precio ampliadas gratis durante un mes",
    "PLAN": None,
    "CALENDARIO": [("01-06", "Reyes y rebajas de enero (ES)", "Guía de rebajas reales vs precio tachado"), ("02-14", "San Valentín", "Ofertas en regalos y belleza"), ("03-20", "Rebajas de primavera", "Moda y viajes de Semana Santa"),
                   ("05-26", "Memorial Day (EE. UU.)", "Ofertas de colchones, electrodomésticos y moda"), ("07-15", "Amazon Prime Day", "Guía «cómo saber si un Prime Day deal es real»"), ("08-15", "Vuelta al cole / Back to School", "Tecnología y mochilas"),
                   ("09-02", "Labor Day (EE. UU.)", "Ofertas de fin de verano"), ("11-11", "Día del Soltero / Singles Day", "Electrónica y moda"), ("11-27", "Black Friday", "Seguimiento de precios reales"), ("11-30", "Cyber Monday", "Tecnología"), ("12-15", "Navidad", "Regalos por presupuesto")],
    "FAQ_BASE": [("¿Promozia vende los productos?", "No. Promozia enseña el mejor precio real y te lleva a la tienda; la compra, el pago, el envío y las devoluciones los gestiona cada tienda.", ["no vende", "does not sell", "doesn't sell"]),
                 ("¿Cómo sabéis que un precio es real?", "Comparamos con la media real de los últimos 90 días y solo mostramos precios de las últimas 48 horas en tiendas verificadas.", ["media real", "90 días", "90 days"]),
                 ("¿Cómo ganáis dinero?", "Con enlaces de afiliación (siempre declarados) y, más adelante, un plan Premium opcional de alertas.", ["afiliaci", "affiliate"]),
                 ("¿Qué tiendas son fiables?", "Las que cumplen 5 criterios con prueba: datos legales, opiniones reales, pago protegido, devolución de 14 días y plazos reales.", ["5 criterios", "5 criteria", "five criteria"]),
                 ("¿Cómo recibo alertas de precio?", "Con el bot de Telegram de Promozia: eliges una palabra y te avisamos cuando baja.", ["telegram"])],
    "KEYWORDS": [{"q": "ofertas amazon hoy", "lang": "es"}, {"q": "cupones descuento españa", "lang": "es"}, {"q": "muestras gratis por correo", "lang": "es"}, {"q": "comparador de precios moda", "lang": "es"}, {"q": "chollos tecnología hoy", "lang": "es"},
                 {"q": "walmart deals today", "lang": "en"}, {"q": "target deals today", "lang": "en"}, {"q": "free samples by mail usa", "lang": "en"}, {"q": "coupon codes today", "lang": "en"}, {"q": "best buy deals today", "lang": "en"}, {"q": "costco deals this week", "lang": "en"},
                 {"q": "home depot deals today", "lang": "en"}, {"q": "amazon price tracker", "lang": "en"}, {"q": "black friday price history", "lang": "en"}, {"q": "ofertas el corte inglés", "lang": "es"}, {"q": "cupones zara", "lang": "es"}, {"q": "nike coupon codes", "lang": "en"}, {"q": "sephora deals today", "lang": "en"}],
}


def TEMAS(ctx):
    """Datos reales de hoy: ofertas, cupones y muestras gratis (data/*.json de este repo)."""
    out = []
    ofs = (ctx.json("data/offers.json", {}) or {}).get("offers", [])
    ofs = [o for o in ofs if o.get("image") and o.get("price")]
    ofs.sort(key=lambda o: -(o.get("temp") or 0))
    for o in ofs[:30]:
        ruta = "/es/%s/" % o["menu"] if o.get("region") == "es" and o.get("menu") not in ("otros",) else ("/us/" if o.get("region") == "us" else "/")
        out.append({"t": (o["title"] or "")[:80], "d": "%s %s en %s" % (o["price"], o.get("currency", ""), o.get("store", "la tienda")), "u": ruta})
    for c in ((ctx.json("data/coupons.json", {}) or {}).get("items", []))[:8]:
        out.append({"t": "Cupón: " + (c.get("title") or "")[:70], "d": "tienda %s" % c.get("store", ""), "u": "/es/cupones/" if c.get("region") == "es" else "/en/coupons/"})
    for f in ((ctx.json("data/free.json", {}) or {}).get("items", []))[:8]:
        out.append({"t": "Gratis: " + (f.get("title") or "")[:70], "d": (f.get("what") or "")[:60], "u": "/es/gratis/" if f.get("region") == "es" else "/en/free/"})
    return out


def _l(id, rol, desc, fuente, freq, estado="activo", ventas=False):
    return {"id": id, "rol": rol, "desc": desc, "fuente": fuente, "freq": freq, "estado": estado, "ventas": ventas}


LEGACY = [
    _l("enlaces_vivos", R["dat"], "Quita ofertas, cupones y gratis cuyo enlace da «no existe» dos veces seguidas (motores_datos.py)", "enlaces de las tiendas", "cada 3 h (motores.yml)", ventas=True),
    _l("quitar_duplicados", R["dat"], "Deja solo la oferta más reciente cuando sale repetida (motores_datos.py)", "data/offers.json", "cada 3 h (motores.yml)"),
    _l("quitar_cupones_caducados", R["dat"], "Quita cupones de más de 7 días o marcados como caducados (motores_datos.py)", "data/coupons.json", "cada 3 h (motores.yml)", ventas=True),
    _l("ofertas_sin_foto", R["dat"], "Mide las ofertas sin foto y pone el logo de la tienda si existe (motores_datos.py)", "ofertas + directorio de tiendas", "cada 3 h (motores.yml)"),
    _l("etiqueta_temporada", R["dat"], "Marca las ofertas de la campaña activa (motores_datos.py)", "ofertas + campañas", "cada 3 h (motores.yml)", ventas=True),
    _l("certificado_https", R["ing"], "Días que faltan para que caduque el candado HTTPS de promozia.com (motores_web.py)", "promozia.com", "diaria (improve_daily.yml)"),
    _l("ofertas_precios", R["dat"], "Reúne ofertas vivas de tiendas fiables y retira las que caducan (engines.py · precios)", "feeds públicos de ofertas", "cada 3 h (motores.yml)", ventas=True),
    _l("noticias_consumo", R["ed"], "120 noticias reales de consumo con su fuente (engines.py · noticias)", "RSS y Google News", "cada 3 h (motores.yml)"),
    _l("muestras_gratis", R["dat"], "Muestras y cosas gratis vivas, retira las caducadas (engines.py · gratis)", "feeds públicos", "cada 3 h (motores.yml)", ventas=True),
    _l("cupones_vivos", R["dat"], "Cupones vivos de tiendas fiables ES/EE. UU. (engines.py · cupones)", "feeds públicos", "cada 3 h (motores.yml)", ventas=True),
    _l("calendario_campanas", R["crec"], "Calendario de 17 campañas con cuenta atrás (engines.py · atracción)", "fechas del año", "cada 3 h (motores.yml)", ventas=True),
    _l("diseno_temporada", R["red"], "Tema visual de temporada de la web (engines.py · diseño)", "calendario", "cada 3 h (motores.yml)"),
    _l("escaparate", R["conv"], "Monta la portada con los destacados de España y EE. UU. (engines.py · escaparate)", "ofertas vivas", "cada 3 h (motores.yml)", ventas=True),
    _l("marketing_dia", R["red"], "Publicación del día lista para redes en español e inglés (engines.py · marketing)", "ofertas del día", "cada 3 h (motores.yml)", ventas=True),
    _l("ebay_ofertas", R["dat"], "Lee ofertas de eBay para ampliar el catálogo (fetch_ebay.py)", "API de eBay", "cada 4 h (radar_update.yml)", ventas=True),
    _l("radar_precios", R["dat"], "Radar con historial de precios y reglas de ahorro real (deal_radar_engine.py)", "ofertas + historial", "cada 4 h (radar_update.yml)", ventas=True),
    _l("alertas_telegram", R["email"], "Avisos de bajada de precio por Telegram (telegram_notifier.py)", "alertas + Telegram", "cada 4 h (radar_update.yml)", ventas=True),
    _l("mejora_diaria", R["seo"], "Añade productos vigilados, páginas para Google/Bing y revisa la calidad (growth.py)", "watchlist + web", "diario (improve_daily.yml)", ventas=True),
    _l("mantenimiento_web", R["ing"], "Revisa y arregla la web automáticamente (maintenance.py)", "web + repo", "cada 6 h (maintenance.yml)"),
    _l("publicacion_social", R["red"], "Publica en redes con veto de 2 horas «No publicar» (social_poster.py)", "cola + Telegram + Meta", "diario (social_daily.yml)", "activo si hay token", ventas=True),
    _l("revision_social", R["cump"], "Revisa cada publicación: imagen con logo, ES/EN, sin promesas (social_review.py)", "cola de redes", "con cada publicación"),
    _l("competencia", R["conv"], "Estudio semanal de señales de venta de la competencia (competencia.py)", "páginas públicas", "semanal (semanal.yml)", ventas=True),
    _l("analitica_semanal", R["conv"], "Resumen semanal de visitas y clics (analitica_semanal.py)", "colector de analítica", "semanal (semanal.yml)"),
    _l("prediccion_semanal", R["dat"], "Previsión semanal sin inventar con pocos datos (prediccion_semanal.py)", "histórico propio", "semanal (semanal.yml)"),
    _l("suscriptores", R["email"], "Recuento de altas de suscriptores (suscriptores.py)", "almacén de altas", "diario (motores-diarios.yml)", "en seco hasta configurar el almacén", ventas=True),
    _l("viralidad", R["red"], "Mide qué publicaciones funcionan (viralidad.py)", "Meta API", "diario (motores-diarios.yml)", "en seco hasta tener 6 publicaciones medidas", ventas=True),
    _l("analitica_inyectada", R["ing"], "Mantiene el colector de analítica en todas las páginas (inyectar_analitica.py)", "HTML del repo", "diario (motores-diarios.yml)"),
    _l("asistente_virtual", R["conv"], "Base de conocimiento del asistente virtual de la web (asistente/motor.py)", "HTML del repo", "diario (asistente.yml)", ventas=True),
    _l("director_yarvis", R["ing"], "Estado del negocio para YARVIS (yarvis/director.py)", "repo + web", "cada 3 h (director-yarvis.yml)"),
]
