import unittest
from plugins import muhurta


class TestMuhurtaPlugin(unittest.TestCase):
    def setUp(self):
        self.sample_packet = {
            "birth_meta": {
                "name": "Muhurta Test Native",
                "datetime": "1990-03-15T10:30:00",
                "timezone": "Asia/Kolkata",
                "latitude": 28.6139,
                "longitude": 77.2090,
            },
            "D1": {
                "Lagna": {"sign_num": 2, "sign": "Taurus", "longitude": 45.0},
                "Moon": {"sign_num": 7, "sign": "Libra", "longitude": 195.0, "nakshatra": "Swati"},
            },
            "plugins": {},
        }

    def test_evaluate_muhurta_returns_ok_and_core_fields(self):
        res = muhurta.evaluate_muhurta(
            self.sample_packet,
            muhurta_dt="2026-12-14T10:15:00",
            timezone_str="Asia/Kolkata",
        )
        self.assertEqual(res.get("status"), "ok")
        windows = res.get("windows") or {}
        self.assertIn("rahu_kalam", windows)
        self.assertIn("abhijit_muhurta", windows)
        self.assertIn("tara_bala", res)
        self.assertIn("chandra_bala", res)

    def test_run_hook_standby_or_ok(self):
        res = muhurta.run(self.sample_packet)
        self.assertIn(res.get("status"), {"ok", "standby"})


if __name__ == "__main__":
    unittest.main()
