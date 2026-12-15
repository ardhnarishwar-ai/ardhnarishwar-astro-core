import unittest
from api_server import ChartRequest, create_chart_packet


class TestYogasPlugin(unittest.TestCase):
    def test_170_yogas_evaluated_and_attached(self):
        req = ChartRequest(
            name="Yoga Audit Client",
            datetime="1990-03-15T10:30:00",
            timezone="Asia/Kolkata",
            latitude=28.6139,
            longitude=77.2090,
            lang="hi",
            generate_pdf=True,
        )
        pkt = create_chart_packet(req)
        y_plug = pkt.get("plugins", {}).get("yogas") or {}
        self.assertEqual(y_plug.get("status"), "ok")
        self.assertEqual(y_plug.get("rules_checked"), 170)
        self.assertGreater(y_plug.get("active_count", 0), 0)


if __name__ == "__main__":
    unittest.main()
