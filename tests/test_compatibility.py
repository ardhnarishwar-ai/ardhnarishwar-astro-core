import unittest
from plugins import compatibility


class TestCompatibilityPlugin(unittest.TestCase):
    def setUp(self):
        self.primary_packet = {
            "birth_meta": {"name": "Primary Native"},
            "D1": {
                "Lagna": {"sign_num": 2, "sign": "Taurus", "longitude": 35.0},
                "Moon": {"sign_num": 2, "sign": "Taurus", "longitude": 41.0},
                "Mars": {"sign_num": 8, "sign": "Scorpio", "longitude": 220.0},
                "Venus": {"sign_num": 1, "sign": "Aries", "longitude": 12.0},
                "Jupiter": {"sign_num": 5, "sign": "Leo", "longitude": 130.0},
            },
            "plugins": {},
            "extra": {},
        }

        self.partner_packet = {
            "birth_meta": {"name": "Partner Native"},
            "D1": {
                "Lagna": {"sign_num": 6, "sign": "Virgo", "longitude": 155.0},
                "Moon": {"sign_num": 5, "sign": "Leo", "longitude": 140.0},
                "Mars": {"sign_num": 9, "sign": "Sagittarius", "longitude": 250.0},
                "Venus": {"sign_num": 7, "sign": "Libra", "longitude": 195.0},
                "Jupiter": {"sign_num": 2, "sign": "Taurus", "longitude": 45.0},
            },
            "plugins": {},
            "extra": {},
        }

    def test_ashtakoota_36_point_evaluation(self):
        res = compatibility.evaluate_compatibility(self.primary_packet, self.partner_packet)
        self.assertEqual(res.get("status"), "ok")
        self.assertEqual(res.get("max_score"), 36.0)
        self.assertGreaterEqual(res.get("total_score", 0.0), 18.0)
        self.assertIn("kootas", res)
        self.assertEqual(res["kootas"]["nadi"]["score"], 8.0)
        self.assertFalse(res["kootas"]["nadi"]["dosha"])

    def test_nadi_dosha_same_rashi_different_nakshatra_cancellation(self):
        partner_same_rashi = {
            "birth_meta": {"name": "Same Rashi Partner"},
            "D1": {
                "Lagna": {"sign_num": 2, "sign": "Taurus", "longitude": 35.0},
                "Moon": {"sign_num": 2, "sign": "Taurus", "longitude": 31.0},
                "Mars": {"sign_num": 3, "sign": "Gemini", "longitude": 70.0},
                "Venus": {"sign_num": 2, "sign": "Taurus", "longitude": 45.0},
                "Jupiter": {"sign_num": 9, "sign": "Sagittarius", "longitude": 250.0},
            },
        }
        res = compatibility.evaluate_compatibility(self.primary_packet, partner_same_rashi)
        nadi_info = res["kootas"]["nadi"]
        self.assertTrue(nadi_info["dosha"])
        self.assertTrue(nadi_info["cancelled"])
        self.assertEqual(nadi_info["score"], 8.0)

    def test_kuja_dosha_detection_and_cancellation(self):
        kuja_p1 = compatibility.evaluate_kuja_dosha(self.primary_packet)
        kuja_p2 = compatibility.evaluate_kuja_dosha(self.partner_packet)
        self.assertFalse(kuja_p1["present"])
        self.assertEqual(kuja_p1["severity"], "Cancelled")
        self.assertTrue(kuja_p2["present"])

    def test_run_hook_standby_and_active(self):
        standby_res = compatibility.run(self.primary_packet)
        self.assertEqual(standby_res.get("status"), "standby")

        active_pkt = dict(self.primary_packet)
        active_pkt["extra"] = {"partner_packet": self.partner_packet}
        active_res = compatibility.run(active_pkt)
        self.assertEqual(active_res.get("status"), "ok")


if __name__ == "__main__":
    unittest.main()
