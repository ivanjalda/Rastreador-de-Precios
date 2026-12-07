"""Pruebas en seco del enlace «Comparar precio en Amazon» de las páginas de EE. UU. (sin red)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import seo_pages as sp  # noqa: E402


class CompararAmazon(unittest.TestCase):
    def test_quita_precio_y_tienda(self):
        self.assertEqual(sp.amazon_words("Viral Mystery Squishy Dumpling Only $4.97 on Walmart.com!"),
                         ["Viral", "Mystery", "Squishy", "Dumpling"])

    def test_sin_etiqueta_no_anade_tag(self):
        self.assertNotIn("tag=", sp.amazon_link("Nike Air Max 90", tag=""))

    def test_con_etiqueta(self):
        self.assertTrue(sp.amazon_link("Nike Air Max 90", tag="promozia-20").endswith("&tag=promozia-20"))

    def test_tarjeta_amazon_sin_comparar(self):
        t = sp.T["en"]
        self.assertNotIn('class="cmp"', sp.card("offers", {"title": "Echo Dot", "store_id": "amazon", "store": "Amazon"}, t))
        self.assertIn('class="cmp"', sp.card("offers", {"title": "Echo Dot", "store_id": "target", "store": "Target"}, t))

    def test_cupones_y_muestras_sin_comparar(self):
        t = sp.T["es"]
        self.assertNotIn("cmp", sp.card("coupons", {"title": "10% off", "store": "Nike"}, t))
        self.assertNotIn("cmp", sp.card("free", {"title": "Free sample"}, t))

    def test_js_lleva_la_misma_lista(self):
        self.assertNotIn("__STOP__", sp.LIVE_JS)
        self.assertIn('"walmart.com"', sp.LIVE_JS)


if __name__ == "__main__":
    unittest.main()
