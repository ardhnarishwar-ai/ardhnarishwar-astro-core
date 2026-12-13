import unittest
from core.chart_packet import build_chart_packet
from core.dasha_engine import run_dashas
from core.vedic_toolkit import analysis
from plugins import kp_system, medical_astro, numerology, svg_renderer
from bphs_houses.twelfth_house_bphs import evaluate_twelfth_house


class TestCorePipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.payload = {
            "datetime": "1990-03-15T10:30:00",
            "timezone": "Asia/Kolkata",
            "latitude": 28.6139,
            "longitude": 77.2090,
        }
        raw = analysis.chart(cls.payload)
        cls.packet = build_chart_packet(raw, birth_meta={"name": "Test Client", **cls.payload})
        cls.packet["plugins"]["kp"] = kp_system.run(cls.packet)
        cls.packet["plugins"]["numerology"] = numerology.run(cls.packet)
        cls.packet["plugins"]["medical"] = medical_astro.run(cls.packet)
        cls.packet["plugins"]["svg"] = svg_renderer.run(cls.packet)
        cls.packet["dasha"] = run_dashas(cls.packet)

    def test_core_packet(self):
        self.assertEqual(self.packet["D1"]["Lagna"]["sign"], "Taurus")
        self.assertEqual(len(self.packet["vargas"]), 20)
        self.assertEqual(self.packet["karakamsa"]["atmakaraka"], "Saturn")

    def test_plugins(self):
        self.assertEqual(len(self.packet["plugins"]["kp"]["cusps"]), 12)
        self.assertEqual(self.packet["plugins"]["numerology"]["psychic_number"], 6)
        self.assertIn("amsa_ayu_years", self.packet["plugins"]["medical"]["ayu_estimates"])
        self.assertIn("<svg", self.packet["plugins"]["svg"]["svg_north_indian"])

    def test_dasha_and_bphs(self):
        self.assertEqual(self.packet["dasha"]["status"], "ok")
        h12 = evaluate_twelfth_house(self.packet)
        self.assertEqual(h12["status"], "ok")
        self.assertEqual(h12["sign"], "Aries")


if __name__ == "__main__":
    unittest.main()
