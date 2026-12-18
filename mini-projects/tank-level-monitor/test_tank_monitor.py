import unittest
from tank_monitor import classify

class TankTests(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(classify("4"), (0, "LOW"))
        level, status = classify("7.2")
        self.assertAlmostEqual(level, 20)
        self.assertEqual(status, "LOW")
        self.assertEqual(classify("12"), (50, "NORMAL"))
        level, status = classify("16.8")
        self.assertAlmostEqual(level, 80)
        self.assertEqual(status, "HIGH")
        self.assertEqual(classify("20"), (100, "HIGH"))

    def test_invalid(self):
        for bad in ("22", "", "nan", "3.9", "text"):
            self.assertEqual(classify(bad), (None, "INVALID"))

if __name__ == "__main__":
    unittest.main()
