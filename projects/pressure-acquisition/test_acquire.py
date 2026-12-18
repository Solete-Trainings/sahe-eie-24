import tempfile,unittest
from pathlib import Path
from generate_data import generate
from acquire_calibrate import run,nominal_scale,parse_frame

class TestAcquisition(unittest.TestCase):
    def test_scale_endpoints(self):
        self.assertEqual(nominal_scale(4),0)
        self.assertEqual(nominal_scale(12),5)
        self.assertEqual(nominal_scale(20),10)
    def test_quality(self):
        self.assertEqual(parse_frame("bad")["quality"],"BAD_FORMAT")
        self.assertEqual(parse_frame("2026-12-17T11:15:00,PT-201,nan")["quality"],"NON_FINITE")
    def test_pipeline(self):
        data=generate()
        with tempfile.TemporaryDirectory() as temp:
            df,v,m,b=run(data,Path(temp))
            self.assertEqual(len(df),60)
            self.assertEqual(df.quality.eq("GOOD").sum(),54)
            self.assertTrue(df.loc[df.quality.ne("GOOD"),"corrected_bar_g"].isna().all())
            self.assertLess(v.corrected_error_bar.abs().mean(),v.nominal_error_bar.abs().mean())
            self.assertTrue((Path(temp)/"pressure_calibration_and_trend.png").is_file())

if __name__=="__main__":
    unittest.main()
