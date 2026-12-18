# Temperature Analyzer
**Python for Instrumentation Engineering | Solete, Vijayawada**

## Lab: Virtual temperature measurement analyzer
The data and alarm threshold are simulated for classroom use. No hardware, network, PLC or live plant is needed. Do not use this demo to control or protect equipment.

### Files
- `data/temperature_log.csv`: 120 synthetic, timestamped TT-101 readings (one per second).
- `generate_data.py`: reproduce the dataset with a fixed random seed.
- `student_lab.ipynb`: guided hands-on notebook with runnable steps and challenge prompts.
- `analyze.py`: reference command-line solution.
- `test_analyze.py`: automated check.
- `outputs/`: example generated report, validated log and trend figure.

### Setup in a local Python environment
Python 3.10 or later is recommended. From the extracted folder:
```bash
python -m venv .venv
```
Activate the environment: Windows PowerShell: `.venv\Scripts\Activate.ps1`; macOS/Linux: `source .venv/bin/activate`.
```bash
python -m pip install -r requirements.txt
python generate_data.py
python analyze.py
python -m jupyter lab
```
Open `student_lab.ipynb` and run each cell from top to bottom. If a lab machine already has the packages, the CSV and notebook run without internet.

### Student task
1. Inspect the schema, units, timestamps, sample spacing and raw readings.
2. Flag missing or non-finite values and values outside the assumed 0–100 °C range.
3. Preserve raw observations and calculate statistics using valid readings.
4. Plot the temperature over elapsed seconds, leaving gaps for bad observations.
5. Count valid samples at or above the classroom threshold of 35 °C.
6. Export a validated CSV and a written summary.

### Check your work
120 total, 118 valid, 2 invalid, minimum 23.94 °C, maximum 38.06 °C, mean 31.18 °C, sample SD 4.14 °C, slope about +0.118 °C/s, 30 valid readings at or above 35 °C.
These numbers are valid for the bundled dataset and default range/threshold only.

### Extension challenges
- Change the illustrative threshold to 34 °C, then 36 °C. Explain the changed count.
- Find the first valid reading at or above 35 °C and return its timestamp. Does every later reading remain above threshold?
- Add a rolling mean of five valid samples, discuss why smoothing may delay a response, and plot it as a separate series.
- Add a second simulated sensor with a distinct tag and calculate statistics per sensor. The reference CLI intentionally accepts one tag; use grouped analysis in a new notebook.

### Submit
Share your notebook, validated CSV, plot and a short paragraph explaining two invalid observations, trend direction and threshold interpretation. Do not claim the fictional threshold is an actual engineering safety limit.

Run the automated check:
```bash
python -m unittest discover -s . -p "test_*.py"
```

---
**Solete, Vijayawada · SAHE EIE 2024 batch · Aryan Karthikk · askk.pro@gmail.com**

### No internet? Standard-Python alternative
Run `python offline_temperature_lab.py` with only Python 3.10+. It reads the supplied CSV and writes `outputs_offline/summary.txt` and `validated_log.csv`. It does not generate a new graph; the original baseline PNG remains in `outputs/`. Run `python offline_temperature_lab.py --threshold 34` to compare the new count. Test with `python -m unittest -v test_offline_temperature`. No installation is needed for the alternative.
