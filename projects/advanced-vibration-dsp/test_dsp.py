import unittest
import numpy as np
from dsp_lab import simulate, validate_time, moving_average, lowpass, spectrum, amplitude_at, rmse

class DSPTests(unittest.TestCase):
    def test_uniform_sampling(self):
        t, ref, x = simulate()
        self.assertAlmostEqual(validate_time(t,x),1000)
        with self.assertRaises(ValueError):
            validate_time(t[1:],x)
        bad=t.copy(); bad[100]+=0.0002
        with self.assertRaises(ValueError):
            validate_time(bad,x)
    def test_fft_amplitude(self):
        t=np.arange(2000)/1000
        f,a=spectrum(0.8*np.sin(2*np.pi*30*t),1000)
        self.assertAlmostEqual(amplitude_at(f,a,30),0.8,places=8)
        self.assertAlmostEqual(f[1]-f[0],0.5)
    def test_filter(self):
        t,ref,x=simulate()
        y,_=lowpass(x,1000,80)
        self.assertLess(rmse(y[100:-100],ref[100:-100]),rmse(x[100:-100],ref[100:-100]))
        f,a=spectrum(x,1000)
        _,b=spectrum(y,1000)
        self.assertLess(amplitude_at(f,b,220),0.1*amplitude_at(f,a,220))
        with self.assertRaises(ValueError):
            lowpass(x,1000,500)
    def test_moving_average(self):
        y=moving_average(np.arange(10,dtype=float),3)
        self.assertTrue(np.isnan(y[:2]).all())
        np.testing.assert_allclose(y[2:],np.arange(1,9))
if __name__=="__main__":
    unittest.main()
