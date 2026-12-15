import tempfile
import unittest
from pathlib import Path

from api_server import ChartRequest, create_chart_packet
from plugins.tier2_life_pdf import build_tier2_narrative_payload, generate_tier2_life_pdf


class TestTier2LifePDF(unittest.TestCase):
    def test_build_payload_and_generate_pdf(self):
        req = ChartRequest(
            name="Raja Tiwari",
            datetime="1981-07-20T00:55:00",
            timezone="Asia/Kolkata",
            latitude=23.2667,
            longitude=77.4000,
            lang="hi",
            generate_pdf=False,
        )
        pkt = create_chart_packet(req)
        pkt["dasha"] = {
            "current": {"mahadasha": "Saturn", "antardasha": "Sun", "period": "2026-06 to 2027-06"},
            "upcoming": [
                {"mahadasha": "Saturn", "antardasha": "Moon", "period": "2027-06 to 2029-01", "note": "Next sub-period"}
            ],
        }
        questions = [
            "Dhan aur savings kab aur kaise stable honge?",
            "Karma/career mein kab bada shift aayega?",
            "Marriage ke kya yog hain?",
            "Videsh kab aur kaise jaane ke chances hain?",
        ]
        payload = build_tier2_narrative_payload(
            packet=pkt,
            questions=questions,
            problem_context="Building Ardhnarishwar Astromedical Solutions while balancing career & family.",
        )
        self.assertEqual(len(payload["modulated_qa"]), 4)
        self.assertEqual(payload["modulated_qa"][0]["domain"], "Dhan & Wealth")
        self.assertEqual(payload["modulated_qa"][1]["domain"], "Karma & Career")
        self.assertEqual(payload["modulated_qa"][2]["domain"], "Marriage & Bonds")
        self.assertEqual(payload["modulated_qa"][3]["domain"], "Videsh (Kab & Kaise)")
        self.assertEqual(len(payload["md_ad_timeline"]), 2)

        with tempfile.TemporaryDirectory() as tmpdir:
            out_file = Path(tmpdir) / "raja_tier2.pdf"
            created = generate_tier2_life_pdf(
                packet=pkt,
                out_path=out_file,
                questions=questions,
                problem_context="Building Ardhnarishwar Astromedical Solutions while balancing career & family.",
            )
            self.assertTrue(created.exists())
            self.assertGreater(created.stat().st_size, 1500)


if __name__ == "__main__":
    unittest.main()
