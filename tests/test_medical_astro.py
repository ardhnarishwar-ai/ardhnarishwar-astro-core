import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "vendors" / "vedic-astrology-toolkit"))

from vedic_toolkit import analysis
from core.chart_packet import build_chart_packet
from core.dasha_engine import run_dashas
from plugins import medical_astro


class TestMedicalAstroV2(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        payload = {
            "datetime": "1970-05-24T22:45:00",
            "timezone": "Asia/Kolkata",
            "latitude": 29.9667,
            "longitude": 78.1667,
        }
        raw = analysis.chart(payload)
        cls.pkt = build_chart_packet(raw, birth_meta={"name": "Client Meena", **payload})
        cls.pkt["dasha"] = run_dashas(cls.pkt)
        cls.med = medical_astro.run(cls.pkt)

    def test_vargottama_trio_detected(self):
        varg = self.med["vargottama"]
        self.assertTrue(varg["diagnostic_masking"])
        for body in ("Rahu", "Ketu", "Moon"):
            self.assertIn(body, varg["planets"])

    def test_parashari_drishti_clinical_yogas_and_d9_cluster(self):
        ay = self.med["aspects_and_yogas"]
        yoga_names = [y["name"] for y in ay["clinical_yogas"]]
        self.assertTrue(any("Guru-Chandal" in name for name in yoga_names))
        self.assertTrue(any("Angarak" in name for name in yoga_names))
        self.assertTrue(any(c.get("libra_venusian_polarity") for c in ay["d9_clusters"]))

    def test_endocrine_gland_audit_thyroid_and_adrenal(self):
        glands = self.med["endocrine_glands"]
        houses = {g["house"]: g for g in glands}
        self.assertIn(2, houses)
        self.assertEqual(houses[2]["severity"], "High")
        self.assertIn(8, houses)
        self.assertEqual(houses[8]["severity"], "High")

    def test_kapha_prakriti_and_seasonal_alert(self):
        prak = self.med["prakriti_dosha"]
        self.assertEqual(prak["dominant"], "Kapha")
        self.assertIn("current_ritu", prak)
        self.assertIn("seasonal_alert", prak)


if __name__ == "__main__":
    unittest.main()
