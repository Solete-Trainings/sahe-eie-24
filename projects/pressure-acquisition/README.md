# Virtual Pressure Acquisition
## Sensor Data Acquisition, Calibration, Scaling and Processing

### Lab: Virtual pressure transmitter PT-201
Use a fictional 4–20 mA, 0–10 bar gauge pressure transmitter. No physical device is needed. The simulated current is already digitized and received as text; this project provides no wiring instructions and cannot be used for production or safety control.

### Project structure
- `data/simulated_serial_frames.txt`: 60 timestamped simulated frames with six intentionally invalid records.
- `data/calibration_points.csv`: five calibration reference points.
- `data/verification_points.csv`: four independent fictional reference checks, not used to fit the model.
- `acquire_calibrate.py`: complete acquisition, scaling, calibration, and reporting code.
- `generate_data.py`: recreates the synthetic input data.
- `student_lab.ipynb`: guided notebook, using the supplied functions.
- `serial_read_example.py`: optional receive-only PySerial example for instructor-approved equipment (not required, not hardware-tested).
- `outputs/`: baseline results, pressure trend, and independent verification comparison.
- `test_acquire.py`: automated tests.

### Run the offline lab
Python 3.10+ recommended. Extract the ZIP and open a terminal in the extracted project folder.
```bash
python -m venv .venv
```
Activate (Windows PowerShell: `.venv\Scripts\Activate.ps1`; macOS/Linux: `source .venv/bin/activate`).
```bash
python -m pip install -r requirements.txt
python generate_data.py
python acquire_calibrate.py
python -m jupyter lab
```
Open `student_lab.ipynb`; the data files are already supplied so generation is optional.

### Engineering method
Nominal linear scaling: P = (I − 4) × 10/16 bar gauge. At 4, 12 and 20 mA, the nominal readings are 0, 5 and 10 bar gauge. The fictional instrument is slightly biased. Fit reference pressure versus measured current with five calibration points; evaluate the fitted line on four separate verification points.

Classroom validity policy: the frame must have three fields, a parseable timestamp, tag PT-201 and a finite numeric current in 4–20 mA inclusive. Do not silently clamp invalid currents. Real equipment fault thresholds and electrical requirements depend on the specifications. The replay uses a known one-second interval; real acquisitions should use actual timestamps and explicit duplicate/gap handling.

### Expected baseline
- 60 frames, 54 GOOD, six invalid: 2 OUT_OF_RANGE, 1 MISSING_SIGNAL, 1 NON_NUMERIC, 1 WRONG_TAG, 1 BAD_FORMAT.
- Fit: pressure = approximately 0.631313 × current − 2.601010.
- Independent verification MAE: nominal 0.03484 bar, corrected 0.00868 bar.
- The improvement belongs only to these synthetic check points. A real calibration requires traceable standards, uncertainty, repeatability and applicable acceptance criteria.

### Student challenges
1. Calculate nominal pressure at 7.2 and 15.2 mA; show the equation and units.
2. Add another out-of-range frame and an invalid timestamp. Verify the quality classification.
3. Compare the nominal and calibrated pressure at 12.0 mA; explain the difference.
4. Calculate independent verification errors and identify the check point with the largest absolute corrected error.
5. Optional: extend the software to a distinct level tag with its own configured input and engineering ranges. Do not apply the pressure calibration to the level sensor.

### Submission
Submit notebook, generated CSVs, trend and MAE figures, and a paragraph explaining calibration vs. scaling and limitations of the verification.
```bash
python -m unittest discover -s . -p "test_*.py"
```

---
**Solete, Vijayawada · SAHE EIE 2024 batch · Aryan Karthikk · askk.pro@gmail.com**

### No internet? Standard-Python alternative
Run `python offline_pressure_lab.py` with the existing three source files. Results appear in `outputs_offline/`. The original graph images remain baseline illustrations; the offline script does not generate new images. Test the alternative using `python -m unittest -v test_offline_pressure`.
