"""Pruebas en seco de las páginas de búsqueda de EE. UU. y España (no publican ni avisan a nadie)."""
import json, os, re, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import seo_pages as sp  # noqa: E402


class SeoPagesTest(unittest.TestCase):
    def setUp(self):
        self.offers = [{"region": "us", "store_id": "amazon", "store": "Amazon", "title": "Echo Dot", "price": 22.0, "currency": "USD", "url": "https://x/1", "source": "dealnews", "temp": 5},
                       {"region": "es", "store_id": "amazon", "store": "Amazon", "title": "Solo España", "price": 9.0, "currency": "EUR", "url": "https://x/2", "source": "Chollometro"}]
        self.coupons = [{"region": "us", "store": "Macy's", "title": "Extra 20% off", "code": "SAVE20", "url": "https://x/3", "source": "Hip2Save"}]
        self.free = [{"region": "us", "kind": "muestras", "title": "Free sample", "url": "https://x/4", "source": "Freebie Shark"}]

    def test_every_page_is_us_only_and_honest(self):
        for p in sp.PAGES:
            html = sp.page(p, self.offers, self.coupons, self.free, "2026-12-07")
            self.assertIn('<link rel="canonical" href="%s%s/">' % (sp.SITE, p[0]), html)
            self.assertNotIn("Solo España", html)
            self.assertNotIn("Stripe", html)
            self.assertIn("FAQPage", html)

    def test_store_without_deals_says_so(self):
        p = [x for x in sp.PAGES if x[3] == "target"][0]
        html = sp.page(p, self.offers, self.coupons, self.free, "2026-12-07")
        self.assertIn("no live deals from this store", html)

    def test_pairs_exist(self):
        slugs = {p[0] for p in sp.PAGES}
        for p in sp.PAGES:
            if p[7]:
                self.assertIn(p[7], slugs)

    def test_coupon_code_shown(self):
        p = [x for x in sp.PAGES if x[2] == "coupons" and x[1] == "en"][0]
        self.assertIn("SAVE20", sp.page(p, self.offers, self.coupons, self.free, "2026-12-07"))


class SpainPagesTest(unittest.TestCase):
    def setUp(self):
        self.offers = [{"region": "us", "store_id": "amazon", "store": "Amazon", "title": "Solo USA", "price": 22.0, "currency": "USD", "url": "https://x/1", "source": "dealnews"},
                       {"region": "es", "store_id": "amazon", "store": "Amazon", "title": "Guitarra", "price": 12.99, "currency": "EUR", "url": "https://x/2", "source": "Chollometro"},
                       {"region": "es", "store_id": "lidl", "store": "Lidl", "title": "Sartén", "price": 9.5, "currency": "EUR", "url": "https://x/5", "source": "Chollometro"}]
        self.coupons = [{"region": "us", "store": "Macy's", "title": "Solo USA cupon", "code": "USA20", "url": "https://x/3", "source": "Hip2Save"},
                        {"region": "es", "store": "Zalando", "title": "10% extra", "code": "ESP10", "url": "https://x/6", "source": "Chollometro"}]
        self.free = [{"region": "us", "kind": "muestras", "title": "Solo USA muestra", "url": "https://x/4", "source": "Freebie Shark"},
                     {"region": "es", "kind": "muestras", "title": "Muestra España", "url": "https://x/7", "source": "Muestras"}]

    def render(self, p):
        return sp.page(p, self.offers, self.coupons, self.free, "2026-12-07")

    def test_twelve_pages_and_stores_in_directory(self):
        self.assertEqual(len(sp.ES_PAGES), 12)
        ids = {s["id"] for s in json.load(open(os.path.join(sp.DATA, "stores_directory.json"), encoding="utf-8"))["es"]}
        for p in sp.ES_PAGES:
            self.assertTrue(p[0].startswith("es/tiendas/"))
            if p[2] == "offers":
                self.assertIn(p[3], ids)

    def test_only_spain_data_and_euros(self):
        for p in sp.ES_PAGES:
            html = self.render(p)
            grid = html.split('id="live"')[1].split("</main>")[0].split("<h2>")[0]
            for solo in ("Solo USA", "USA20"):
                self.assertNotIn(solo, html)
            self.assertNotIn("$", grid)
            self.assertIn("x.region==='es'", html)
            self.assertNotIn("x.region==='us'", html)
        self.assertIn("12,99 €", self.render([x for x in sp.ES_PAGES if x[3] == "amazon"][0]))
        self.assertIn("ESP10", self.render([x for x in sp.ES_PAGES if x[2] == "coupons"][0]))
        self.assertIn("Muestra España", self.render([x for x in sp.ES_PAGES if x[2] == "free"][0]))

    def test_seo_limits_and_links(self):
        for p in sp.ES_PAGES:
            html = self.render(p)
            title = re.search("<title>(.*)</title>", html).group(1)
            desc = re.search('name="description" content="(.*?)"', html).group(1)
            self.assertLessEqual(len(title), 70, title)
            self.assertTrue(120 <= len(desc) <= 160, (p[0], len(desc)))
            self.assertIn('<html lang="es-ES">', html)
            self.assertIn("<h1>", html)
            self.assertIn('hreflang="x-default"', html)
            self.assertNotIn('hreflang="en', html)
            self.assertIn("../../../?region=es&lang=es", html)
            self.assertIn("../../../?alerts=1&region=es&lang=es", html)
            self.assertIn("Inicio</a> › <a", html)
            self.assertIn("FAQPage", html)
            self.assertEqual(html.count("<details>"), 3)

    def test_us_pages_not_changed_by_region_support(self):
        html = self.render(sp.PAGES[0])
        self.assertIn('<html lang="en-US">', html)
        self.assertIn("x.region==='us'", html)
        self.assertIn('href="../../?alerts=1"', html)
        self.assertNotIn("region=es", html)
        self.assertNotIn("Solo España", html)
        self.assertEqual(sp.live_js("us"), sp.LIVE_JS)
        self.assertTrue(all(len(p) == 8 for p in sp.PAGES))

    def test_hub_lists_all_pages(self):
        html = sp.hub("2026-12-07")
        for p in sp.ES_PAGES:
            self.assertIn('href="%s/"' % p[0][len(sp.ES_DIR):], html)


if __name__ == "__main__":
    unittest.main()
