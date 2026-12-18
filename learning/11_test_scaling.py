import unittest
from importlib import import_module
scale_pressure = import_module("06_functions").scale_pressure

class ScalingTests(unittest.TestCase):
    def test_endpoints(self):
        self.assertEqual(scale_pressure(4), 0)
        self.assertEqual(scale_pressure(12), 5)
        self.assertEqual(scale_pressure(20), 10)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            scale_pressure(22)
        with self.assertRaises(ValueError):
            scale_pressure(float("nan"))

if __name__ == "__main__":
    unittest.main()
