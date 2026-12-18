"""Run the classroom project's standard-library test suite: python -m unittest -v."""
import tempfile
import unittest
from pathlib import Path
from database import PlantDB
from instrumentation import scale_pressure, evaluate, summarize

class EngineeringTests(unittest.TestCase):
    def test_pressure_scaling(self):
        self.assertEqual(scale_pressure(4), 0)
        self.assertEqual(scale_pressure(12), 5)
        self.assertEqual(scale_pressure(20), 10)
        self.assertAlmostEqual(scale_pressure(12.32), 5.2)

    def test_data_quality(self):
        self.assertEqual(evaluate("pressure", 22, 8)["quality"], "OUT_OF_RANGE")
        self.assertIsNone(evaluate("pressure", 22, 8)["value"])
        self.assertEqual(evaluate("temperature", None, 40)["quality"], "MISSING")
        self.assertEqual(evaluate("temperature", float("nan"), 40)["quality"], "NON_NUMERIC")
        self.assertEqual(evaluate("temperature", 40, 40)["status"], "HIGH")
        self.assertEqual(evaluate("temperature", 32, 40)["status"], "NORMAL")

    def test_statistics(self):
        rows = [evaluate("temperature", x, 40) for x in (30, 40, None)]
        s = summarize(rows)
        self.assertEqual(s["mean"], 35)
        self.assertEqual(s["std"], 5)
        self.assertEqual(s["valid"], 2)
        self.assertEqual(s["high"], 1)
        self.assertEqual(s["invalid"], 1)

class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name)/"test.sqlite3"
        self.db = PlantDB(self.path)

    def tearDown(self):
        self.temp.cleanup()

    def test_seed_and_persistence(self):
        state = self.db.state()
        self.assertEqual(state["total_snapshots"], 6)
        self.assertEqual(len(state["rows"]), 24)
        self.assertAlmostEqual(state["summary"]["temperature"]["mean"], 34.25)
        self.assertEqual(PlantDB(self.path).state()["total_snapshots"], 6)

    def test_save_and_configuration_history(self):
        values = {"temperature":42.5, "pressure":12.32,"flow":62,"level":78}
        self.db.save(values)
        limits = self.db.state()["limits"]
        limits["temperature"]=45
        self.db.configure(limits)
        self.db.save(values)
        rows = [r for r in self.db.state()["rows"] if r["sensor"]=="temperature"]
        self.assertEqual(rows[-2]["status"], "HIGH")
        self.assertEqual(rows[-2]["limit_at_save"], 40)
        self.assertEqual(rows[-1]["status"], "NORMAL")
        self.assertEqual(rows[-1]["limit_at_save"], 45)
        self.assertEqual(PlantDB(self.path).state()["total_snapshots"], 8)

    def test_scenarios_and_window(self):
        self.db.generate("fault", 4)
        state=self.db.state(4)
        self.assertEqual(state["window_snapshots"],4)
        self.assertEqual(state["summary"]["pressure"]["invalid"],2)
        self.assertEqual(state["total_snapshots"],10)
        with self.assertRaises(ValueError): self.db.generate("normal",0)
        with self.assertRaises(ValueError): self.db.configure({"temperature":999})

if __name__ == "__main__":
    unittest.main()
