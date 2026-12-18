import tempfile
import unittest
from pathlib import Path
from generate_data import generate
from analyze import analyze

class TestTemperatureAnalysis(unittest.TestCase):
    def test_default_dataset(self):
        source = generate()
        with tempfile.TemporaryDirectory() as tmp:
            df, stats, slope = analyze(source, Path(tmp))
            self.assertEqual(len(df), 120)
            self.assertEqual(int(df.valid.sum()), 118)
            self.assertFalse(df.loc[~df.valid, "alarm"].any())
            self.assertGreater(slope, 0)
            self.assertEqual(int(stats["count"]), 118)
            self.assertTrue((Path(tmp) / "temperature_trend.png").is_file())
if __name__ == "__main__":
    unittest.main()
