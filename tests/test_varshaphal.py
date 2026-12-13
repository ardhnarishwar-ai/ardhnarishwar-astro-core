import unittest
from plugins import varshaphal


class TestVarshaphalPlugin(unittest.TestCase):
    def setUp(self):
        self.sample_packet = {
            "birth_meta": {
                "name": "Varshaphal Test Native",
                "datetime": "1990-03-15T10:30:00",
                "timezone": "Asia/Kolkata",
                "latitude": 28.6139,
                "longitude": 77.2090,
            },
            "D1": {
                "Lagna": {"sign_num": 2, "sign": "Taurus", "longitude": 45.0},
                "Sun": {"sign_num": 12, "sign": "Pisces", "longitude": 330.5},
                "Moon": {"sign_num": 7, "sign": "Libra", "longitude": 195.0},
            },
            "plugins": {},
            "extra": {},
        }

    def test_evaluate_varshaphal_muntha_sahams_and_mudda(self):
        res_2026 = varshaphal.evaluate_varshaphal(self.sample_packet, target_year=2026)
        self.assertEqual(res_2026.get("status"), "ok")
        self.assertEqual(res_2026.get("target_year"), 2026)
        self.assertEqual(res_2026.get("completed_years"), 36)

        muntha_2026 = res_2026.get("muntha") or {}
        self.assertEqual(muntha_2026.get("sign_num"), 2)
        self.assertEqual(muntha_2026.get("sign"), "Taurus")

        self.assertIn(
            res_2026.get("varshesha_year_lord"),
            {"Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"},
        )

        sahams = res_2026.get("sahams") or {}
        for key in ("punya_saham", "roga_saham", "roga_saturn_saham"):
            self.assertIn(key, sahams)
            self.assertIn(sahams[key].get("sign_num"), range(1, 13))

        mudda = res_2026.get("mudda_dasha") or []
        self.assertEqual(len(mudda), 9)

    def test_muntha_advances_next_year(self):
        res_2027 = varshaphal.evaluate_varshaphal(self.sample_packet, target_year=2027)
        muntha_2027 = res_2027.get("muntha") or {}
        self.assertEqual(muntha_2027.get("sign_num"), 3)
        self.assertEqual(muntha_2027.get("sign"), "Gemini")

    def test_run_hook_reads_extra_query(self):
        pkt = dict(self.sample_packet)
        pkt["extra"] = {"varshaphal_query": {"target_year": 2026}}
        res = varshaphal.run(pkt)
        self.assertEqual(res.get("status"), "ok")
        self.assertEqual(res.get("target_year"), 2026)


if __name__ == "__main__":
    unittest.main()
