import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from offline_temperature_lab import parse_temperature, analyze

class TemperatureTests(unittest.TestCase):
    def test_quality(self):
        for raw in ("", "bad", "nan", "inf", "-1", "101"):
            self.assertIsNone(parse_temperature(raw))
        self.assertEqual(parse_temperature("0"), 0)
        self.assertEqual(parse_temperature("100"), 100)

    def test_baseline(self):
        path = Path(__file__).parent / "data" / "temperature_log.csv"
        with TemporaryDirectory() as out:
            result = analyze(path, out)
            self.assertEqual(result["total"], 120)
            self.assertEqual(result["valid"], 118)
            self.assertEqual(result["high"], 30)
            self.assertAlmostEqual(result["mean"], 31.18, places=2)
            self.assertTrue((Path(out)/"validated_log.csv").exists())

if __name__ == "__main__":
    unittest.main()
