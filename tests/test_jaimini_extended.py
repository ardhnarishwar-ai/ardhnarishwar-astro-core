import unittest
from core import jaimini_extended


class TestJaiminiExtended(unittest.TestCase):
    def setUp(self):
        self.sample_packet = {
            "birth_meta": {
                "name": "Jaimini Test Native",
                "datetime": "1990-03-15T10:30:00",
                "timezone": "Asia/Kolkata",
                "latitude": 28.6139,
                "longitude": 77.2090,
            },
            "D1": {
                "Lagna": {"sign_num": 2, "sign": "Taurus", "longitude": 45.0},
                "Sun": {"sign_num": 11, "sign": "Aquarius", "longitude": 325.0},
                "Moon": {"sign_num": 7, "sign": "Libra", "longitude": 195.0},
                "Mars": {"sign_num": 10, "sign": "Capricorn", "longitude": 285.0, "dignity": "Exalted"},
                "Mercury": {"sign_num": 11, "sign": "Aquarius", "longitude": 320.0},
                "Jupiter": {"sign_num": 3, "sign": "Gemini", "longitude": 70.0},
                "Venus": {"sign_num": 2, "sign": "Taurus", "longitude": 40.0},
                "Saturn": {"sign_num": 10, "sign": "Capricorn", "longitude": 290.0},
                "Rahu": {"sign_num": 10, "sign": "Capricorn", "longitude": 280.0},
                "Ketu": {"sign_num": 4, "sign": "Cancer", "longitude": 100.0},
            },
            "houses": {
                "2": {"sign_num": 3, "occupants": ["Jupiter"]},
                "8": {"sign_num": 9, "occupants": []},
            },
            "plugins": {},
        }

    def test_arudha_padas_and_exception_rule(self):
        res = jaimini_extended.evaluate_jaimini_extended(self.sample_packet)
        self.assertEqual(res.get("status"), "ok")

        arudhas = res.get("arudha_padas") or {}
        padas = arudhas.get("padas") or {}
        self.assertEqual(len(padas), 12)

        al = arudhas.get("arudha_lagna") or {}
        self.assertTrue(al.get("exception_applied"))
        self.assertEqual(al.get("sign_num"), 11)

        a6 = arudhas.get("roga_pada_a6") or {}
        a8 = arudhas.get("mrityu_pada_a8") or {}
        self.assertIn(a6.get("sign_num"), range(1, 13))
        self.assertIn(a8.get("sign_num"), range(1, 13))

    def test_solar_upagrahas_computed(self):
        res = jaimini_extended.evaluate_jaimini_extended(self.sample_packet)
        upagrahas = res.get("solar_upagrahas") or {}
        for name in ("Dhuma", "Vyatipata", "Parivesha", "Indrachapa", "Upaketu"):
            self.assertIn(name, upagrahas)
            self.assertIn(upagrahas[name]["sign_num"], range(1, 13))

    def test_narayana_dasha_12_periods(self):
        res = jaimini_extended.evaluate_jaimini_extended(self.sample_packet)
        nd = res.get("narayana_dasha") or {}
        self.assertEqual(nd.get("status"), "ok")
        self.assertEqual(len(nd.get("periods") or []), 12)
        self.assertIn("active", nd)

    def test_run_hook(self):
        res = jaimini_extended.run(self.sample_packet)
        self.assertEqual(res.get("status"), "ok")


if __name__ == "__main__":
    unittest.main()
