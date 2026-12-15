import unittest
from api_server import ChartRequest, create_chart_packet
from plugins import twelfth_house


class TestTwelfthHouseBPHS(unittest.TestCase):
    def test_full_pipeline_25_rules_and_pdf(self):
        req = ChartRequest(
            name="BPHS 12th House Audit Client",
            datetime="1990-03-15T10:30:00",
            timezone="Asia/Kolkata",
            latitude=28.6139,
            longitude=77.2090,
            lang="hi",
            generate_pdf=True,
        )
        pkt = create_chart_packet(req)
        vy = (pkt.get("plugins") or {}).get("twelfth_house") or {}
        self.assertEqual(vy.get("status"), "ok")
        rules = vy.get("module_7_rules") or []
        self.assertEqual(len(rules), 25)
        self.assertEqual(rules[0]["rule_id"], "VYA-01")
        self.assertEqual(rules[-1]["rule_id"], "VYA-25")
        for key in (
            "module_1_d1_vyaya",
            "module_2_vargas_d9_d12",
            "module_3_padas_al_a12",
            "module_4_timing",
            "module_5_yogas_bhanga",
            "module_6_av_gochara",
        ):
            self.assertIn(key, vy)

    def test_arudha_al_and_a12_6th_8th_relation(self):
        # Aries Lagna (1), 1L Mars in Taurus (2) -> AL = Gemini (3)
        # 12H Pisces (12), 12L Jupiter in Cancer (4) -> A12 = Scorpio (8) -> 6th from AL (3)!
        # Saturn in Scorpio (8) -> VYA-14; Venus in Sagittarius (9, 2nd from A12) -> VYA-15
        pkt = {
            "D1": {
                "Lagna": {"sign_num": 1, "degree_in_sign": 10.0, "longitude": 10.0},
                "Sun": {"sign_num": 5, "degree_in_sign": 10.0, "longitude": 130.0},
                "Moon": {"sign_num": 7, "degree_in_sign": 10.0, "longitude": 190.0},
                "Mars": {"sign_num": 2, "degree_in_sign": 10.0, "longitude": 40.0},
                "Mercury": {"sign_num": 5, "degree_in_sign": 15.0, "longitude": 135.0},
                "Jupiter": {"sign_num": 4, "degree_in_sign": 10.0, "longitude": 100.0},
                "Venus": {"sign_num": 9, "degree_in_sign": 10.0, "longitude": 250.0},
                "Saturn": {"sign_num": 8, "degree_in_sign": 10.0, "longitude": 220.0},
                "Rahu": {"sign_num": 3, "degree_in_sign": 5.0, "longitude": 65.0},
                "Ketu": {"sign_num": 9, "degree_in_sign": 5.0, "longitude": 245.0},
            },
            "vargas": {"D9": {"Lagna": 1, "Jupiter": 4, "Moon": 5}},
        }
        res = twelfth_house.run(pkt)
        r_map = {r["rule_id"]: r for r in res["module_7_rules"]}
        self.assertEqual(res["module_3_padas_al_a12"]["arudha_lagna_al_sign"], "Gemini")
        self.assertEqual(res["module_3_padas_al_a12"]["vyaya_pada_a12_ul_sign"], "Scorpio")
        self.assertEqual(res["module_3_padas_al_a12"]["a12_house_from_al"], 6)
        self.assertTrue(r_map["VYA-14"]["triggered"])
        self.assertTrue(r_map["VYA-15"]["triggered"])
        self.assertTrue(r_map["VYA-02"]["triggered"])  # 12L Jupiter in 4H
        self.assertTrue(r_map["VYA-21"]["triggered"])  # Moon D9 in Leo -> Pisces Dirgha Yatra

    def test_vry_venus12_vargottama_sav_and_double_transit(self):
        # Aries Lagna (1): 12H=Pisces(12), 12L=Jupiter in Scorpio(8, D9=8 Vargottama) -> Pure VRY (VYA-03)
        # Venus in Pisces(12) Exalted & unafflicted -> VYA-07
        pkt = {
            "D1": {
                "Lagna": {"sign_num": 1, "degree_in_sign": 12.0, "longitude": 12.0},
                "Sun": {"sign_num": 3, "degree_in_sign": 10.0, "longitude": 70.0},
                "Moon": {"sign_num": 4, "degree_in_sign": 10.0, "longitude": 100.0},
                "Mars": {"sign_num": 7, "degree_in_sign": 10.0, "longitude": 190.0},
                "Mercury": {"sign_num": 3, "degree_in_sign": 14.0, "longitude": 74.0},
                "Jupiter": {"sign_num": 8, "degree_in_sign": 15.0, "longitude": 225.0},
                "Venus": {"sign_num": 12, "degree_in_sign": 15.0, "longitude": 345.0},
                "Saturn": {"sign_num": 9, "degree_in_sign": 10.0, "longitude": 250.0},
                "Rahu": {"sign_num": 3, "degree_in_sign": 5.0, "longitude": 65.0},
                "Ketu": {"sign_num": 9, "degree_in_sign": 5.0, "longitude": 245.0},
            },
            "vargas": {"D9": {"Lagna": 1, "Jupiter": 8, "Venus": 12, "Moon": 4}},
            "SAV": {"1": 26, "11": 34, "12": 30},
            "BAV": {"Venus": {"12": 6}, "Jupiter": {"12": 5}},
            "extra": {
                "transits": {
                    "Jupiter": {"sign_num": 12, "degree_in_sign": 8.0},
                    "Saturn": {"sign_num": 3, "degree_in_sign": 12.0},  # 10th aspect on Pisces (12)
                }
            },
        }
        res = twelfth_house.run(pkt)
        r_map = {r["rule_id"]: r for r in res["module_7_rules"]}
        self.assertTrue(r_map["VYA-03"]["triggered"])
        self.assertTrue(r_map["VYA-07"]["triggered"])
        self.assertTrue(r_map["VYA-12"]["triggered"])
        self.assertTrue(r_map["VYA-23"]["triggered"])
        self.assertTrue(r_map["VYA-24"]["triggered"])
        self.assertTrue(r_map["VYA-25"]["triggered"])

    def test_bandhana_moksha_sav_drain_and_sun_rahu_confinement(self):
        # Aries Lagna (1): Saturn in 2H (Taurus 2) & Ketu in 12H (Pisces 12) -> Bandhana Yoga (VYA-10)
        # Jupiter in 4H (Cancer 4) 9th aspect on Ketu in 12H -> Moksha Yoga (VYA-08)
        # Sun in Libra (7), Rahu in Virgo (6, 12th from Sun!) with Sun MD / Rahu AD -> VYA-17
        pkt = {
            "D1": {
                "Lagna": {"sign_num": 1, "degree_in_sign": 10.0, "longitude": 10.0},
                "Sun": {"sign_num": 7, "degree_in_sign": 10.0, "longitude": 190.0},
                "Moon": {"sign_num": 3, "degree_in_sign": 10.0, "longitude": 70.0},
                "Mars": {"sign_num": 5, "degree_in_sign": 10.0, "longitude": 130.0},
                "Mercury": {"sign_num": 7, "degree_in_sign": 14.0, "longitude": 194.0},
                "Jupiter": {"sign_num": 4, "degree_in_sign": 12.0, "longitude": 102.0},
                "Venus": {"sign_num": 8, "degree_in_sign": 10.0, "longitude": 220.0},
                "Saturn": {"sign_num": 2, "degree_in_sign": 10.0, "longitude": 40.0},
                "Rahu": {"sign_num": 6, "degree_in_sign": 5.0, "longitude": 155.0},
                "Ketu": {"sign_num": 12, "degree_in_sign": 5.0, "longitude": 335.0},
            },
            "vargas": {"D9": {"Lagna": 1, "Jupiter": 10, "Moon": 3}},  # 12L Jupiter in Neecha Navamsa (10) -> VYA-13
            "SAV": {"1": 28, "11": 25, "12": 34},
            "dasha": {"mahadasha": "Sun", "antardasha": "Rahu"},
        }
        res = twelfth_house.run(pkt)
        r_map = {r["rule_id"]: r for r in res["module_7_rules"]}
        self.assertTrue(r_map["VYA-08"]["triggered"])
        self.assertTrue(r_map["VYA-10"]["triggered"])
        self.assertTrue(r_map["VYA-13"]["triggered"])
        self.assertTrue(r_map["VYA-17"]["triggered"])
        self.assertTrue(r_map["VYA-22"]["triggered"])


if __name__ == "__main__":
    unittest.main()
