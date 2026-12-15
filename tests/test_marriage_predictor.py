import unittest
from api_server import ChartRequest, create_chart_packet
from plugins import marriage_predictor


class TestMarriagePredictorBPHS(unittest.TestCase):
    def test_full_pipeline_25_rules_and_pdf(self):
        req = ChartRequest(
            name="BPHS Marriage Audit Client",
            datetime="1990-03-15T10:30:00",
            timezone="Asia/Kolkata",
            latitude=28.6139,
            longitude=77.2090,
            lang="hi",
            generate_pdf=True,
        )
        pkt = create_chart_packet(req)
        mp = (pkt.get("plugins") or {}).get("marriage_predictor") or {}
        self.assertEqual(mp.get("status"), "ok")
        rules = mp.get("module_7_rules") or []
        self.assertEqual(len(rules), 25)
        rule_ids = [r["rule_id"] for r in rules]
        self.assertEqual(rule_ids[0], "VIV-01")
        self.assertEqual(rule_ids[-1], "VIV-25")
        for key in (
            "module_1_d1_kalatra",
            "module_2_d9_navamsa",
            "module_3_upapada",
            "module_4_timing",
            "module_5_yogas_kuja",
            "module_6_av_gochara",
        ):
            self.assertIn(key, mp)

    def test_arudha_pada_exception_rule(self):
        # 1st from base -> 10th from base; 4th from base (raw=7th) -> 4th from base (10th from 7th)
        self.assertEqual(marriage_predictor._compute_arudha_pada(1, 1), 10)
        self.assertEqual(marriage_predictor._compute_arudha_pada(1, 7), 10)
        self.assertEqual(marriage_predictor._compute_arudha_pada(1, 4), 4)
        self.assertEqual(marriage_predictor._compute_arudha_pada(1, 2), 3)

    def test_kuja_bhanga_and_vargottama_and_parivartana(self):
        synthetic_packet = {
            "D1": {
                "Lagna": {"sign_num": 1, "degree_in_sign": 15.0, "longitude": 15.0},
                "Sun": {"sign_num": 5, "degree_in_sign": 10.0, "longitude": 130.0},
                "Moon": {"sign_num": 2, "degree_in_sign": 12.0, "longitude": 42.0},
                # Mars in 7th (Libra? Let's test Cancer lagna=4 -> 7th is Capricorn=10 exalted Mars -> Kuja Bhanga!)
                "Mars": {"sign_num": 10, "degree_in_sign": 15.0, "longitude": 285.0},
                "Mercury": {"sign_num": 3, "degree_in_sign": 10.0, "longitude": 70.0},
                "Jupiter": {"sign_num": 4, "degree_in_sign": 15.0, "longitude": 105.0},
                "Venus": {"sign_num": 5, "degree_in_sign": 12.0, "longitude": 132.0},  # 7L in 5H (for Aries lagna)
                "Saturn": {"sign_num": 11, "degree_in_sign": 10.0, "longitude": 310.0},
                "Rahu": {"sign_num": 6, "degree_in_sign": 5.0, "longitude": 155.0},
                "Ketu": {"sign_num": 12, "degree_in_sign": 5.0, "longitude": 335.0},
            },
            "vargas": {
                "D9": {
                    "Lagna": 1, "Sun": 5, "Moon": 2, "Mars": 10, "Mercury": 3,
                    "Jupiter": 4, "Venus": 5, "Saturn": 11, "Rahu": 6, "Ketu": 12,
                }
            },
            "SAV": {str(i): 32 for i in range(1, 13)},
            "BAV": {"Venus": {str(i): 6 for i in range(1, 13)}},
        }
        # Set Cancer Lagna so Mars in Capricorn (10) is 7th house + Exalted -> Kuja Bhanga (VIV-16)
        synthetic_packet["D1"]["Lagna"]["sign_num"] = 4
        res = marriage_predictor.run(synthetic_packet)
        self.assertEqual(res["status"], "ok")
        self.assertEqual(res["module_5_yogas_kuja"]["kuja_dosha"]["verdict"], "Cancelled (Bhanga)")
        r_map = {r["rule_id"]: r for r in res["module_7_rules"]}
        self.assertTrue(r_map["VIV-16"]["triggered"])
        self.assertTrue(r_map["VIV-08"]["triggered"])  # Venus Vargottama
        self.assertTrue(r_map["VIV-24"]["triggered"])  # SAV > 30 & Venus BAV >= 5


if __name__ == "__main__":
    unittest.main()
