import unittest
from fastapi.testclient import TestClient

from app.main import app
from app.repository import _normalize_row


class TestKoiCatalogApp(unittest.TestCase):
    def setUp(self) -> None:
        self.client = TestClient(app)

    def test_catalog_home_renders_100_koi_and_hides_sold(self) -> None:
        res = self.client.get("/")
        self.assertEqual(res.status_code, 200)
        self.assertIn("KRL-26-", res.text)
        self.assertIn("100", res.text)

        all_res = self.client.get("/api/koi?show_sold=true")
        self.assertEqual(all_res.status_code, 200)
        all_items = all_res.json()["items"]
        self.assertEqual(len(all_items), 100)

        sold_items = [item for item in all_items if item["status"].lower() == "sold"]
        self.assertTrue(len(sold_items) >= 1)
        self.assertNotIn(sold_items[0]["koi_id"], res.text)

    def test_koi_detail_page_and_404(self) -> None:
        res = self.client.get("/koi/KRL-26-001")
        self.assertEqual(res.status_code, 200)
        self.assertIn("Oct 2026", res.text)
        self.assertIn("wa.me/", res.text)

        not_found = self.client.get("/koi/UNKNOWN-999")
        self.assertEqual(not_found.status_code, 404)

    def test_api_filtering_by_variety_and_size(self) -> None:
        res = self.client.get("/api/koi?variety=Showa")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertGreater(data["count"], 0)
        self.assertTrue(all(item["variety"] == "Showa" for item in data["items"]))

    def test_setup_and_refresh_endpoints(self) -> None:
        setup_res = self.client.get("/setup")
        self.assertEqual(setup_res.status_code, 200)
        self.assertIn("Google Sheets", setup_res.text)

        refresh_res = self.client.post("/api/refresh")
        self.assertEqual(refresh_res.status_code, 200)
        self.assertEqual(refresh_res.json()["status"], "refreshed")
        self.assertEqual(refresh_res.json()["count"], 100)

    def test_normalize_row_flexible_columns(self) -> None:
        koi = _normalize_row(
            {
                "Koi ID": "KRL-99",
                "Variety": "Kohaku",
                "Breeder": "Sakai",
                "Length (cm)": "52.5 cm",
                "Photos": "https://example.com/1.jpg, https://example.com/2.jpg",
                "Price": "18000",
            }
        )
        self.assertIsNotNone(koi)
        assert koi is not None
        self.assertEqual(koi.koi_id, "KRL-99")
        self.assertEqual(koi.length_cm, 52.5)
        self.assertEqual(len(koi.photos), 2)
        self.assertEqual(koi.formatted_price("₹"), "₹18,000")


if __name__ == "__main__":
    unittest.main()
