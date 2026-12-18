import unittest,tempfile,csv
from pathlib import Path
from monitor import Channel, numeric, generate, replay, run
class TestMonitor(unittest.TestCase):
    def test_debounce_hysteresis(self):
        c=Channel("pressure",7.5,7.2,"bar")
        self.assertEqual(c.update("a",7.6)[2],"NORMAL")
        self.assertEqual(c.update("b",7.6)[2],"NORMAL")
        self.assertEqual(c.update("c",7.6)[2],"HIGH")
        self.assertEqual(c.update("d",7.3)[2],"HIGH")
        c.update("e",7.1);c.update("f",7.1)
        self.assertEqual(c.update("g",7.1)[2],"NORMAL")
    def test_bad_quality_holds_state(self):
        c=Channel("pressure",7.5,7.2,"bar")
        for _ in range(3): c.update("a",7.6)
        sm,q,a,events=c.update("b",None)
        self.assertIsNone(sm);self.assertEqual(q,"INVALID");self.assertEqual(a,"HIGH")
        self.assertEqual(events[0]["event"],"DATA_INVALID")
        self.assertEqual(c.update("c",7.1)[2],"HIGH")
    def test_invalid_breaks_pending(self):
        c=Channel("pressure",7.5,7.2,"bar")
        c.update("a",8);c.update("b",8);c.update("c",None)
        self.assertEqual(c.update("d",8)[2],"NORMAL")
        self.assertEqual(c.update("e",8)[2],"NORMAL")
        self.assertEqual(c.update("f",8)[2],"HIGH")
        self.assertIsNone(numeric("NaN",4,20));self.assertIsNone(numeric("22.5",4,20))
    def test_simulation_and_logs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);s=run(root)
            self.assertEqual(s,{"records":120,"pressure_invalid":1,"temperature_invalid":1,"high_enter":2,"high_clear":2,"data_invalid":2,"data_recovered":2,"event_count":8})
            with (root/"outputs"/"measurement_log.csv").open() as f:self.assertEqual(len(list(csv.DictReader(f))),120)
            with generate(root).open() as f:rows=list(csv.DictReader(f))
            rows.pop(1)
            with self.assertRaises(ValueError):list(replay(rows))
if __name__=="__main__":unittest.main()
