import unittest
from pathlib import Path

from fastapi.testclient import TestClient

import api_server


class TestApiServer(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(api_server.app)
        self.payload = {
            "name": "API Smoke Client",
            "datetime": "1990-03-15T10:30:00",
            "timezone": "Asia/Kolkata",
            "latitude": 28.6139,
            "longitude": 77.2090,
            "varshaphal_year": 2026,
            "generate_pdf": True,
        }

    def test_health_and_console_routes(self):
        health = self.client.get("/health")
        self.assertEqual(health.status_code, 200)
        self.assertEqual(health.json().get("status"), "ok")

        console = self.client.get("/")
        self.assertEqual(console.status_code, 200)
        self.assertIn("Ardhnarishwar Astromedical OS", console.text)

    def test_packet_generation_and_pdf_download(self):
        resp = self.client.post("/api/v1/packet", json=self.payload)
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertIn("D1", data)
        self.assertIn("plugins", data)

        pdf_resp = self.client.get("/api/v1/pdf/api_smoke_client")
        self.assertEqual(pdf_resp.status_code, 200)
        self.assertEqual(pdf_resp.headers.get("content-type"), "application/pdf")
        self.assertTrue(pdf_resp.content.startswith(b"%PDF"))

        generated_pdf = Path(api_server.PACKETS_DIR) / "api_smoke_client_report.pdf"
        self.assertTrue(generated_pdf.exists())




class TestPacketsHistory(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(api_server.app)

    def test_list_saved_packets_history(self):
        payload = {
            "name": "History Audit Client",
            "datetime": "1990-03-15T10:30:00",
            "timezone": "Asia/Kolkata",
            "latitude": 28.6139,
            "longitude": 77.2090,
            "lang": "hi",
            "generate_pdf": False,
        }
        post_resp = self.client.post("/api/v1/packet", json=payload)
        self.assertEqual(post_resp.status_code, 200, post_resp.text)

        list_resp = self.client.get("/api/v1/packets")
        self.assertEqual(list_resp.status_code, 200, list_resp.text)
        body = list_resp.json()

        items = body.get("packets") if isinstance(body, dict) else body
        self.assertIsInstance(items, list)
        self.assertTrue(len(items) >= 1)

        slugs = [
            (item.get("slug") if isinstance(item, dict) else str(item))
            for item in items
        ]
        self.assertTrue(any("history_audit_client" in (s or "") for s in slugs))

if __name__ == "__main__":
    unittest.main()


class TestHindiSupport(unittest.TestCase):
    def test_hindi_packet_and_pdf(self):
        client = TestClient(api_server.app)
        payload = {
            "name": "Hindi Test Client",
            "datetime": "1990-03-15T10:30:00",
            "timezone": "Asia/Kolkata",
            "latitude": 28.6139,
            "longitude": 77.2090,
            "varshaphal_year": 2026,
            "generate_pdf": True,
            "lang": "hi",
        }
        resp = client.post("/api/v1/packet", json=payload)
        self.assertEqual(resp.status_code, 200)
        pdf_resp = client.get("/api/v1/pdf/hindi_test_client")
        self.assertEqual(pdf_resp.status_code, 200)
        self.assertTrue(pdf_resp.content.startswith(b"%PDF"))
