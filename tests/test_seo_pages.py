"""Pruebas en seco de las páginas de búsqueda de EE. UU. (no publican ni avisan a nadie)."""
import os, re, sys, unittest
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
            if sp.region_of(p[0]) == "us":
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


if __name__ == "__main__":
    unittest.main()
