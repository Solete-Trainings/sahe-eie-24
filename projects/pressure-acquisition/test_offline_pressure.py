import unittest
from offline_pressure_lab import nominal, parse_frame

class OfflinePressureTests(unittest.TestCase):
    def test_endpoints(self):
        self.assertEqual(nominal(4), 0)
        self.assertEqual(nominal(12), 5)
        self.assertEqual(nominal(20), 10)
        self.assertAlmostEqual(nominal(15.2), 7)

    def test_quality(self):
        stamp = "2026-01-01T00:00:00"
        self.assertEqual(parse_frame(f"{stamp},PT-201,12")[3], "GOOD")
        self.assertEqual(parse_frame(f"{stamp},PT-201,22")[3], "OUT_OF_RANGE")
        self.assertEqual(parse_frame(f"{stamp},PT-999,12")[3], "WRONG_TAG")
        self.assertEqual(parse_frame(f"{stamp},PT-201,")[3], "MISSING_SIGNAL")
        self.assertEqual(parse_frame(f"{stamp},PT-201,nan")[3], "NON_FINITE")

if __name__ == "__main__":
    unittest.main()
