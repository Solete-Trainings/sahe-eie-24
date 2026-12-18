# Advanced Project: Vibration Signal Processing
## Digital Signal Processing, Filters & FFT
**Lab:** offline vibration investigation on synthetic acceleration data (m/s²).
No connection to machinery is needed. Nothing in this package validates a real alarm, fault diagnosis, or safety controller.

### Setup
Extract the ZIP. Open a terminal in the project folder.
```shell
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python dsp_lab.py
python -m unittest -v
python -m jupyter lab
```
Open `student_lab.ipynb`. All input and baseline outputs are included, so you can inspect them even before installation.
The CLI regenerates the deterministic dataset and replaces outputs in the project folder. Copy results first if you want to compare runs.

### Lab design
- 2,000 uniformly sampled acceleration measurements over a 2 s record (sample rate 1,000 Hz).
- Target: 30 Hz sine, 0.8 m/s² peak. Additional tones: 120 Hz (0.30 m/s² peak) and 220 Hz (0.22 m/s² peak), with seeded Gaussian noise (0.12 m/s² standard deviation).
- The 30 Hz reference is known only because this is a simulation.
- Validate timestamps; compare a 9-sample trailing moving average with an offline 4th-order Butterworth low-pass at 80 Hz. The forward/backward operation uses future samples and squares the one-pass magnitude response; it is unsuitable for live streaming.
- Use a Hann window and a one-sided peak-amplitude FFT. The 0.5 Hz bin spacing is not a guarantee of ability to separate nearby tones.
- Preserve raw data and do the FFT before and after filtering. 120 Hz may contain meaningful diagnostic information in a different investigation.

### Files
- `dsp_lab.py`: simulation, timestamp validation, filtering, FFT, plots and result export.
- `student_lab.ipynb`: stepwise exercises with code and questions.
- `test_dsp.py`: four automated unit tests.
- `data/vibration_1000hz.csv`: deterministic input plus clean simulated reference.
- `outputs/`: filtered time series, FFT table, metrics and three diagrams.

### Exercises and submission
1. Calculate Nyquist frequency and FFT bin spacing; explain the difference.
2. Find the nearest bins to 30, 120 and 220 Hz in the raw spectrum.
3. Run `python dsp_lab.py --cutoff 150`. Compare amplitudes at 30, 120 and 220 Hz with baseline. Which useful or unwanted components survive?
4. Change the moving average to 25 samples in the notebook. Compare lag and amplitude. Why can smoothing hide a transient?
5. Explain why a 70 Hz cosine can appear as 30 Hz when sampled at 100 Hz.
6. Submit notebook, the comparison plots, metrics JSON and a short engineering interpretation.

### Baseline checks
Expect approximately 0.290 m/s² raw RMSE and 0.049 m/s² filtered RMSE against the synthetic 30 Hz reference, calculated only in the central 0.1–1.9 s interval (upper bound excluded). The raw peaks are approximately 0.802, 0.308 and 0.216 m/s².
These are simulation results, not measured equipment performance. No independent machine condition conclusions follow.

---
**Solete, Vijayawada · SAHE EIE 2024 batch · Aryan Karthikk · askk.pro@gmail.com**
