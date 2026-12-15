import unittest
from api_server import ChartRequest, create_chart_packet
from plugins import rahu_ketu_root


class TestRahuKetuRootBPHS(unittest.TestCase):
    def test_full_pipeline_25_rules_and_pdf(self):
        req = ChartRequest(
            name="BPHS Rahu-Ketu Root Audit Client",
            datetime="1990-03-15T10:30:00",
            timezone="Asia/Kolkata",
            latitude=28.6139,
            longitude=77.2090,
            lang="hi",
            generate_pdf=True,
        )
        pkt = create_chart_packet(req)
        rk = (pkt.get("plugins") or {}).get("rahu_ketu_root") or {}
        self.assertEqual(rk.get("status"), "ok")
        rules = rk.get("module_7_rules") or []
        self.assertEqual(len(rules), 25)
        self.assertEqual(rules[0]["rule_id"], "NOD-01")
        self.assertEqual(rules[-1]["rule_id"], "NOD-25")
        for key in (
            "module_1_core_polarity",
            "module_2_axis_organ_reactions",
            "module_3_vargas_d9_d12",
            "module_4_timing_gochara",
            "module_5_yogas_shanti",
            "module_6_astromedical_human",
        ):
            self.assertIn(key, rk)
        self.assertTrue(bool(rk["module_6_astromedical_human"]["human_narrative"]))

    def test_6_12_power_axis_vargottama_rahu_jup_and_chara(self):
        # Aries Lagna (1): Rahu in 6H Virgo (6, Vargottama), Ketu in 12H Pisces (12) + Jupiter in 12H Own Sign
        # Jupiter aspects Rahu via 7th aspect -> Upachaya + Benefic (NOD-03), 6/12 Axis (NOD-04),
        # D9 Shubha/Mitra (NOD-09), Vargottama (NOD-10), Rahu/Jupiter waxing growth (NOD-13),
        # Chara Swakshetra (Aries=1 in Rahu domain -> NOD-21) & Punyatirthatanam (NOD-23)
        pkt = {
            "D1": {
                "Lagna": {"sign_num": 1, "degree_in_sign": 10.0, "longitude": 10.0},
                "Sun": {"sign_num": 5, "degree_in_sign": 10.0, "longitude": 130.0},
                "Moon": {"sign_num": 10, "degree_in_sign": 10.0, "longitude": 280.0},
                "Mars": {"sign_num": 2, "degree_in_sign": 10.0, "longitude": 40.0},
                "Mercury": {"sign_num": 5, "degree_in_sign": 15.0, "longitude": 135.0},
                "Jupiter": {"sign_num": 12, "degree_in_sign": 12.0, "longitude": 342.0},
                "Venus": {"sign_num": 7, "degree_in_sign": 10.0, "longitude": 190.0},
                "Saturn": {"sign_num": 10, "degree_in_sign": 15.0, "longitude": 285.0},
                "Rahu": {"sign_num": 6, "degree_in_sign": 8.0, "longitude": 158.0},
                "Ketu": {"sign_num": 12, "degree_in_sign": 8.0, "longitude": 338.0},
            },
            "vargas": {"D9": {"Lagna": 1, "Rahu": 6, "Ketu": 12}},
            "dasha": {"mahadasha": "Rahu", "antardasha": "Jupiter"},
        }
        res = rahu_ketu_root.run(pkt)
        r_map = {r["rule_id"]: r for r in res["module_7_rules"]}
        self.assertTrue(r_map["NOD-03"]["triggered"])
        self.assertTrue(r_map["NOD-04"]["triggered"])
        self.assertTrue(r_map["NOD-09"]["triggered"])
        self.assertTrue(r_map["NOD-10"]["triggered"])
        self.assertTrue(r_map["NOD-13"]["triggered"])
        self.assertTrue(r_map["NOD-21"]["triggered"])
        self.assertTrue(r_map["NOD-23"]["triggered"])
        self.assertIn("Maharaja Prasada", res["module_5_yogas_shanti"]["guru_chandala_nuanced_verdict"])

    def test_4_10_axis_raja_yoga_grahana_d12_sun_rahu_and_gochara(self):
        # Aries Lagna (1): Sun (5L Trikona) + Rahu in 4H Cancer (4 Kendra) -> NOD-01, NOD-06, NOD-07
        # Ketu in 10H Capricorn (10 -> in Ketu Chara domain -> NOD-22)
        # D9 Rahu in Taurus (2 Exalted -> NOD-09 & Sun/Rahu NOD-17)
        # D12 Rahu on D12 Lagna without Jupiter -> NOD-11
        # Gochara Rahu on Natal Moon (Aquarius 11) -> NOD-25
        pkt = {
            "D1": {
                "Lagna": {"sign_num": 1, "degree_in_sign": 22.0, "longitude": 22.0},
                "Sun": {"sign_num": 4, "degree_in_sign": 3.0, "longitude": 93.0},
                "Moon": {"sign_num": 11, "degree_in_sign": 4.0, "longitude": 304.0},
                "Mars": {"sign_num": 2, "degree_in_sign": 7.0, "longitude": 37.0},
                "Mercury": {"sign_num": 3, "degree_in_sign": 13.0, "longitude": 73.0},
                "Jupiter": {"sign_num": 6, "degree_in_sign": 10.0, "longitude": 160.0},
                "Venus": {"sign_num": 5, "degree_in_sign": 1.0, "longitude": 121.0},
                "Saturn": {"sign_num": 6, "degree_in_sign": 11.0, "longitude": 161.0},
                "Rahu": {"sign_num": 4, "degree_in_sign": 8.0, "longitude": 98.0},
                "Ketu": {"sign_num": 10, "degree_in_sign": 8.0, "longitude": 278.0},
            },
            "vargas": {
                "D9": {"Lagna": 7, "Rahu": 2, "Ketu": 8},
                "D12": {"Lagna": 7, "Rahu": 7, "Ketu": 1, "Jupiter": 4, "Sun": 5, "Moon": 2},
            },
            "dasha": {"mahadasha": "Sun", "antardasha": "Rahu"},
            "extra": {"transits": {"Rahu": {"sign_num": 11}, "Ketu": {"sign_num": 5}}},
        }
        res = rahu_ketu_root.run(pkt)
        r_map = {r["rule_id"]: r for r in res["module_7_rules"]}
        self.assertTrue(r_map["NOD-01"]["triggered"])
        self.assertTrue(r_map["NOD-06"]["triggered"])
        self.assertTrue(r_map["NOD-07"]["triggered"])
        self.assertTrue(r_map["NOD-11"]["triggered"])
        self.assertTrue(r_map["NOD-17"]["triggered"])
        self.assertTrue(r_map["NOD-22"]["triggered"])
        self.assertTrue(r_map["NOD-25"]["triggered"])
        organ_planets = [o["planet"] for o in res["module_2_axis_organ_reactions"]["magnetic_organ_reaction_map"]]
        self.assertIn("Sun", organ_planets)

    def test_maraka_chhidra_prameha_and_saturn_rahu_gajanta(self):
        # Aries Lagna (1): Rahu in 7H Libra (7 -> Maraka NOD-08, 1/7 axis NOD-05)
        # Venus in Taurus (2 -> 8th from Rahu -> Prameha NOD-16 in Rahu/Venus)
        pkt = {
            "D1": {
                "Lagna": {"sign_num": 1, "degree_in_sign": 10.0, "longitude": 10.0},
                "Sun": {"sign_num": 3, "degree_in_sign": 10.0, "longitude": 70.0},
                "Moon": {"sign_num": 4, "degree_in_sign": 10.0, "longitude": 100.0},
                "Mars": {"sign_num": 5, "degree_in_sign": 10.0, "longitude": 130.0},
                "Mercury": {"sign_num": 3, "degree_in_sign": 14.0, "longitude": 74.0},
                "Jupiter": {"sign_num": 8, "degree_in_sign": 10.0, "longitude": 220.0},
                "Venus": {"sign_num": 2, "degree_in_sign": 10.0, "longitude": 40.0},
                "Saturn": {"sign_num": 12, "degree_in_sign": 10.0, "longitude": 340.0},  # 6th from Rahu (7)
                "Rahu": {"sign_num": 7, "degree_in_sign": 8.0, "longitude": 188.0},
                "Ketu": {"sign_num": 1, "degree_in_sign": 8.0, "longitude": 8.0},
            },
            "vargas": {"D9": {"Lagna": 1, "Rahu": 7, "Ketu": 1}},
            "dasha": {"mahadasha": "Rahu", "antardasha": "Venus"},
        }
        res_ven = rahu_ketu_root.run(pkt)
        rm_ven = {r["rule_id"]: r for r in res_ven["module_7_rules"]}
        self.assertTrue(rm_ven["NOD-05"]["triggered"])
        self.assertTrue(rm_ven["NOD-08"]["triggered"])
        self.assertTrue(rm_ven["NOD-16"]["triggered"])

        pkt["dasha"] = {"mahadasha": "Rahu", "antardasha": "Saturn"}
        res_sat = rahu_ketu_root.run(pkt)
        self.assertTrue({r["rule_id"]: r for r in res_sat["module_7_rules"]}["NOD-14"]["triggered"])

        pkt["dasha"] = {"mahadasha": "Rahu", "antardasha": "Ketu"}
        res_ket = rahu_ketu_root.run(pkt)
        self.assertTrue({r["rule_id"]: r for r in res_ket["module_7_rules"]}["NOD-15"]["triggered"])


if __name__ == "__main__":
    unittest.main()
