#!/usr/bin/env python3
"""Pruebas sin conexión del kit de motores (viralidad, analítica, predicción, suscriptores, publicación).
Todo simulado: no usa claves reales, no envía nada, no publica nada.
Ejecutar:  python tests/test_kit_motores.py
"""
import datetime
import json
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = tempfile.mkdtemp()
os.environ["C16_DATOS"] = TMP
os.environ["SECO"] = "1"
for k in ("FB_PAGE_TOKEN", "FB_PAGE_ID", "IG_USER_ID", "ANALITICA_URL", "ANALITICA_CLAVE", "BREVO_API_KEY"):
    os.environ.pop(k, None)
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import c16lib as c  # noqa: E402
import viralidad as vi  # noqa: E402
import analitica_semanal as an  # noqa: E402
import prediccion_semanal as pr  # noqa: E402
import suscriptores as su  # noqa: E402
import competencia as co  # noqa: E402

UTC = datetime.timezone.utc


def limpiar():
    for f in os.listdir(TMP):
        p = os.path.join(TMP, f)
        if os.path.isfile(p):
            os.remove(p)


def item(i, hora, texto, kind="post", fb=None):
    d = datetime.datetime(2026, 12, 1 + i, hora, 0, tzinfo=UTC)
    return {"id": "p%d" % i, "status": "publicada", "published": d.isoformat(), "kind": kind,
            "post": {"es": texto, "image": "x.png", "campana": "social-2026-12-%02d" % (1 + i)},
            "links": {"Facebook": "https://www.facebook.com/1_%d" % i}}


class Viralidad(unittest.TestCase):
    def setUp(self):
        limpiar()

    def test_ganchos(self):
        self.assertEqual(vi.gancho("¿Sabías esto?\nmás"), "pregunta")
        self.assertEqual(vi.gancho("3 motivos para ahorrar"), "numero")
        self.assertEqual(vi.gancho("Hoy hay ofertas"), "afirmacion")
        self.assertEqual(vi.franja(13), "12-17 UTC")

    def test_sin_datos_no_recomienda_ni_inventa(self):
        c.guardar("social_queue.json", {"items": [item(0, 9, "Hola")]})
        self.assertEqual(vi.main(), 0)
        v = c.cargar("viralidad.json")
        self.assertEqual(v["modo"], "seco")
        self.assertEqual(v["publicaciones_medidas"], 0)
        self.assertEqual(v["recomendacion"], {})
        self.assertEqual(c.recomendacion(), {})

    def test_puntua_y_recomienda_con_datos_reales(self):
        items = []
        medidas = {}
        for i in range(8):
            pregunta = i % 2 == 0
            items.append(item(i, 9 if pregunta else 20, ("¿Pregunta %d?" if pregunta else "Dato %d") % i))
            medidas["p%d" % i] = {"alcance": 300 if pregunta else 100, "guardados": 4 if pregunta else 1, "clics": 5 if pregunta else 1, "fuentes": ["facebook"]}
        c.guardar("social_queue.json", {"items": items})
        c.guardar("viralidad.json", {"publicaciones": medidas})   # medidas ya madurar (simulan una lectura previa)
        vi.main()
        v = c.cargar("viralidad.json")
        self.assertEqual(v["publicaciones_medidas"], 8)
        self.assertEqual(v["recomendacion"]["gancho"], "pregunta")
        self.assertEqual(v["recomendacion"]["franja"], "06-11 UTC")
        self.assertIn(v["recomendacion"]["confianza"], ("media", "alta"))
        base = datetime.datetime(2026, 12, 7, 14, 30, tzinfo=UTC)
        t = vi.ajustar_hora(base)
        self.assertTrue(t >= base and 6 <= t.hour <= 11 or t == base)

    def test_poca_diferencia_no_recomienda(self):
        items, medidas = [], {}
        for i in range(8):
            items.append(item(i, 9, ("¿P%d?" if i % 2 else "D%d") % i))
            medidas["p%d" % i] = {"alcance": 100, "guardados": 0, "clics": 0, "fuentes": ["facebook"]}
        c.guardar("social_queue.json", {"items": items})
        c.guardar("viralidad.json", {"publicaciones": medidas})
        vi.main()
        self.assertNotIn("gancho", c.cargar("viralidad.json")["recomendacion"])


class Analitica(unittest.TestCase):
    def setUp(self):
        limpiar()

    def test_agregar_y_embudo(self):
        dias = {"2026-11-30": {"eventos": {"pagina_vista": 10, "registro": 2, "clic_premium": 3, "pago": 1}, "paginas": {"/a": 6, "/b": 4}, "origenes": {"directo": 10}, "campanas": {}},
                "2026-12-01": {"eventos": {"pagina_vista": 20, "registro": 1, "clic_premium": 1}, "paginas": {"/a": 20}, "origenes": {"social": 20}, "campanas": {"social-2026-12-01": 5}}}
        semanas, paginas, origenes, camp = an.agregar(dias)
        self.assertEqual(semanas["2026-W49"]["pagina_vista"], 30)
        self.assertEqual(paginas["/a"], 26)
        e = an.embudo({"pagina_vista": 30, "registro": 3, "clic_premium": 4, "pago": 1})
        self.assertEqual(e["abandono_premium"], 3)
        self.assertEqual(e["conversion_registro_pct"], 10.0)

    def test_sin_secretos_no_escribe(self):
        self.assertEqual(an.main(), 0)
        self.assertFalse(os.path.exists(os.path.join(TMP, "analitica_resumen.json")))


class Prediccion(unittest.TestCase):
    def setUp(self):
        limpiar()

    def test_menos_de_3_semanas_no_predice(self):
        self.assertIsNone(pr.predecir([5, 6]))
        c.guardar("analitica_semanas.json", {"semanas": {"2026-W47": {"completa": True, "pagina_vista": 10}}})
        pr.main()
        self.assertEqual(c.cargar("prediccion_semanal.json")["estado"], "sin datos suficientes")
        self.assertEqual(c.cargar("prediccion_semanal.json")["predicciones"], {})

    def test_predice_con_tendencia(self):
        p = pr.predecir([100, 110, 120, 130])
        self.assertEqual(p["previsto"], 140)
        self.assertEqual((p["minimo"], p["maximo"]), (100, 130))
        self.assertEqual(pr.predecir([10, 10, 10])["previsto"], 10)
        self.assertEqual(pr.predecir([30, 20, 10, 0])["previsto"], 0)

    def test_resumen_con_datos_reales(self):
        sem = {"2026-W4%d" % i: {"completa": True, "pagina_vista": 100 + 10 * i, "registro": 5, "clic_premium": 2, "pago": 0} for i in range(5, 9)}
        c.guardar("analitica_semanas.json", {"semanas": sem})
        pr.main()
        j = c.cargar("prediccion_semanal.json")
        self.assertEqual(j["estado"], "con predicción")
        self.assertEqual(j["predicciones"]["visitas"]["previsto"], 190)
        self.assertEqual((j["predicciones"]["visitas"]["minimo"], j["predicciones"]["visitas"]["maximo"]), (150, 180))


class Suscriptores(unittest.TestCase):
    def setUp(self):
        limpiar()

    def test_seco_sin_brevo(self):
        self.assertEqual(su.main(), 0)
        self.assertEqual(c.cargar("suscriptores.json")["modo"], "seco")


class Competencia(unittest.TestCase):
    def test_secciones(self):
        urls = ["https://a.com/stocks/aapl", "https://a.com/stocks/msft", "https://a.com/en/blog/x", "https://b.com/otra"]
        self.assertEqual(co.secciones(urls, "https://a.com"), {"stocks": 2, "blog": 1})




if __name__ == "__main__":
    unittest.main(verbosity=2)
