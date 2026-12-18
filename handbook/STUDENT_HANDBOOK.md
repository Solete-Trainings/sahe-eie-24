# Student Handbook — Python for Instrumentation Engineering

**Training offered by Solete, Vijayawada**  
**Siddhartha Academy of Higher Education, Electronics and Instrumentation Engineering, 2024 batch**  
**Trainer: Aryan Karthikk | askk.pro@gmail.com**  
Code repository: [github.com/Solete-Trainings/sahe-eie-24](https://github.com/Solete-Trainings/sahe-eie-24)

## 1. Why learn Python as an instrumentation engineer?

Imagine a factory with a tank, motor, pipeline and temperature sensor. An engineer wants to know the current measurements, whether they are trustworthy, whether a value is outside a configured range, how it is changing and what happened earlier. A computer application can help answer these questions.

A sensor detects a quantity; a transmitter converts or communicates a measurement; acquisition brings recorded measurements into a computer; software validates, scales, analyzes, stores and visualizes them. Engineering decisions still depend on correct units, equipment specifications, calibrated reference instruments and safety requirements. Software is not a substitute for those requirements.

Our three core projects use fictional data: temperature logs, current-to-pressure acquisition and a simulated plant dashboard. The purpose is to learn programming through examples you understand, not to operate real industrial equipment.

**Learning outcome:** you should be able to read existing code, change input values, predict output, execute and test a program, explain data quality and build a small application independently.

## 2. Prepare your computer

### Install Python and open the project
Install Python 3.10 or later from [python.org](https://www.python.org/downloads/) if not already installed. On Windows, choose the installer option that adds Python to PATH. VS Code is a convenient text editor; its Python extension helps choose the interpreter. Python can also run without the extension.

Download the repository using GitHub's **Code → Download ZIP**, extract it to a writable folder and open the desired project folder with **File → Open Folder**. Do not run code from inside the ZIP. In VS Code, choose **Terminal → New Terminal**.

```powershell
python --version
dir
```

The first command identifies your Python version. The second lists the files in the terminal's current folder; verify that the script you plan to run is present. If `python` is unrecognized on Windows, try `py --version` and use `py` in place of `python`. If neither works, install Python, reopen VS Code, and check again.

### Virtual environments and packages

A virtual environment isolates a project's installed libraries. Create one **inside the folder you are working on**:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip --version
```

If PowerShell blocks activation, do not change computer security policies. Instead invoke `.\.venv\Scripts\python.exe` directly in every command. On macOS/Linux, activate with `source .venv/bin/activate`. If only the Windows launcher works, use `py -m venv .venv`.

A module is a Python file or library that supplies reusable definitions. Standard-library modules (csv, math, statistics, sqlite3, unittest) ship with Python. Third-party packages (NumPy, pandas, Matplotlib, SciPy, JupyterLab) are installed separately.

```powershell
python -m pip install -r requirements.txt
```

Run this only in a project folder that requires those packages. If college internet is unavailable or pip reports a connection failure, use the standard-Python version supplied with the temperature and pressure projects. InstruPulse X, the mini-project, and the foundation examples need no third-party installation. If a program is running a server, stop it with Ctrl+C before closing the terminal.

## 3. First program: values, variables and units

Open [01_first_program.py](../learning/01_first_program.py). A variable names a value; assignment uses one equals sign. The function print displays text and numbers.

```python
sensor = "TT-101"
temperature_c = 32.0
print(f"{sensor}: {temperature_c:.1f} °C")
```

Output: TT-101: 32.0 °C. Strings are text, integers are whole numbers, float values represent real-valued measurements, and Boolean values are True or False. A missing value may be represented by None; it is not the number zero. Python is case-sensitive. The f-string formats a value to one decimal place without changing the underlying number.

Try changing 32.0 to 42.5; save (Ctrl+S), then run `python 01_first_program.py`. Predict the result before running.

### Arithmetic

Python uses +, -, *, /; ** raises to a power; % returns remainder; // is floor division. Parentheses specify calculation order. Always include units in displayed engineering values. Do not confuse pressure with current.

```python
current_ma = 12.0
pressure_bar_g = (current_ma - 4) * 10 / 16
print(f"Pressure: {pressure_bar_g:.2f} bar gauge")
```

The result is 5.00 bar gauge. A pressure transmitter configured for 0–10 bar gauge uses a current span of 16 mA. 4 mA maps to 0 bar gauge (live zero), 20 mA maps to 10 bar gauge. At 8, 12 and 16 mA the values are 2.5, 5.0 and 7.5 bar gauge. The general mapping is lower engineering range + (current − lower current)/(upper current − lower current) × engineering range span. Use the correct configured engineering range for each instrument.

## 4. Decisions: if, elif, else

Conditions compare values. Equality uses ==; != tests inequality; <, <=, > and >= compare numbers. The operators and, or and not combine conditions. Indentation is part of Python syntax: use four spaces consistently.

```python
temperature_c = 42.5
limit = 40.0
if not 0 <= temperature_c <= 100:
    print("INVALID")
elif temperature_c >= limit:
    print("HIGH")
else:
    print("NORMAL")
```

Input validity must be checked first. A 120 °C reading may be outside this classroom example's stated range, although other instruments can validly measure it. HIGH is a valid reading at or above this configured threshold; INVALID means no acceptable engineering measurement. A status in this educational program is not a safety interlock.

In [03_conditions.py](../learning/03_conditions.py), try 32, 40, 42.5 and 150. Expect NORMAL, HIGH, HIGH and INVALID. The threshold boundary is inclusive.

## 5. Repetition and collections

A list stores multiple items in order. Python indexing begins at zero. A dictionary maps a key to a value; its names make a record easier to understand. A tuple is an ordered collection that cannot be changed in place. A set stores distinct hashable values.

```python
readings = [30, 35, 42, 40]
high_count = 0
for reading in readings:
    if reading >= 40:
        high_count += 1
print(high_count)
```

Output: 2. A for loop reads each item in turn. A while loop repeats while a condition remains true; ensure it can eventually stop. Use `range(5)` when you want the integers 0–4. Avoid mixing different physical units in a numerical average.

```python
record = {"tag": "PT-201", "current_ma": 12, "pressure_bar_g": 5}
print(record["tag"], record["pressure_bar_g"])
```

Try [04_loops.py](../learning/04_loops.py) and [05_collections.py](../learning/05_collections.py). Add a new measurement record and inspect its fields.

## 6. Functions, modules and errors

A function performs a task and can return a result. Parameters are the inputs. Isolate validation and scaling into functions so the same logic can be tested and reused.

```python
from math import isfinite

def scale_pressure(current_ma):
    if not isfinite(current_ma) or not 4 <= current_ma <= 20:
        raise ValueError("Invalid classroom signal")
    return (current_ma - 4) * 10 / 16

print(scale_pressure(12.0))
```

`return` passes a result back to the caller; print merely displays something. An exception indicates a problem. Try converting text with float and catch expected exceptions rather than letting malformed data stop the entire application.

```python
raw = "12"
try:
    current = float(raw)
    result = scale_pressure(current)
except ValueError:
    print("INVALID")
else:
    print(result)
```

Run [06_functions.py](../learning/06_functions.py) and [07_exceptions.py](../learning/07_exceptions.py). Try empty text, 22, 4, 20 and nonfinite values. In real acquisition, missing, invalid, overrange and diagnostic information may require different policies. Never silently convert invalid data to zero or clamp it without a documented reason.

`if __name__ == "__main__":` means the block runs only when the file is executed directly. Functions above it can be imported and tested independently. This pattern appears throughout the project code.

## 7. Work with data files, statistics and plots

A CSV is a text table: its first row usually names columns; every later row is a record. Use Python's standard csv module to read fields rather than manually splitting a general CSV by commas (quoted fields can contain commas). pathlib helps locate files relative to a script rather than assuming a particular working directory.

```python
from pathlib import Path
import csv
path = Path("data/temperature.csv")
with path.open(encoding="utf-8", newline="") as file:
    for row in csv.DictReader(file):
        print(row)
```

Open the learning folder when running this example. The with statement automatically closes the file. DictReader produces dictionaries; data initially arrives as text, so conversion and validation matter.

Statistics turn measurements into useful summaries: count, minimum, maximum, mean, standard deviation. Mean is sum divided by count. Sample standard deviation estimates spread from a sample; population standard deviation describes spread of the selected full collection. Temperature Analyzer reports sample SD; InstruPulse X reports population SD. Do not compare their SD values without checking the definition. Invalid readings are excluded from numerical summaries but counted in quality summaries.

Run [08_csv_and_statistics.py](../learning/08_csv_and_statistics.py). Its source data contains four valid values 30, 35, 42, 40, plus two invalid entries; expect mean 36.75 °C. Change an existing value (save and rerun), then restore it. In a trend plot, x is time or sample order and y is measurement with its unit. Missing data should be a gap; zero is a meaningful measurement, not a placeholder.

NumPy works efficiently with arrays, pandas works with tables, Matplotlib draws charts, SciPy provides scientific algorithms. Use these tools after mastering the standard-library examples. The supplied notebooks are optional; open JupyterLab from the appropriate project directory using `python -m jupyter lab` after installing the project requirements.

## 8. Core project: Temperature Analyzer

[Open project files](../projects/temperature-analyzer/README.md). The supplied dataset contains 120 timestamped TT-101 measurements. The CLI validates the classroom 0–100 °C range, computes statistics, counts observations at or above 35 °C and saves a report. 

No internet: `python offline_temperature_lab.py`. With dependencies installed: `python analyze.py`. Compare `outputs_offline/` or `outputs/` as appropriate. The offline alternative prints and writes statistics but does not regenerate charts.

Baseline: 120 rows, 118 valid, 2 invalid, 23.94–38.06 °C, mean 31.18 °C, sample SD 4.14 °C and 30 readings at or above 35 °C. Change the threshold from the command line using `--threshold 34` and `--threshold 36`. A lower threshold cannot reduce the count for unchanged valid input. Open the supplied chart to interpret the increasing trend. Change a valid temperature in the CSV, run again and explain the changed result. Keep baseline or restore the changed input after testing.

## 9. Core project: Virtual Pressure Acquisition

[Open project files](../projects/pressure-acquisition/README.md). A simulated text frame contains timestamp, instrument tag and measured current. The application reads 60 frames, checks their format, identity and range, then calculates pressure. It also fits a linear correction using five fictional reference pairs and evaluates it using four separate check points. Scaling maps one range to another; calibration relates a measured response to reference readings. A fitted correction is not a real calibration certificate.

Run `python offline_pressure_lab.py` without dependencies or `python acquire_calibrate.py` when packages are installed. Inspect the correct output directory. The original dataset has 54 good frames and six invalid frames. Nominal verification MAE is 0.03484 bar; fitted verification MAE is 0.00868 bar. MAE is the average absolute error on the check points. The improvement is specific to the fictional data.

Try the supplied first line `2026-12-17T11:15:00,PT-201,7.302`. Change only current to 12.0 and rerun: nominal 5.00 bar gauge, corrected approximately 4.975. Change to 22.0: OUT_OF_RANGE and no calculated pressure. Change tag to PT-999 with 12 mA: WRONG_TAG. Restore original first line and rerun. Do not regenerate data until manual edits are finished.

## 10. Core project: InstruPulse X

[Open project files](../projects/instrupulse-x/README.md). This is a complete local web application with Python server, SQLite database, HTML, CSS and JavaScript. The UI sends values to the Python backend. Python checks raw inputs, applies pressure scaling and stores each snapshot — four instrument readings — in SQLite. The other pages query the data and display graphs, summaries and reports.

Open its own project folder. Run `python app.py` and keep terminal running. Visit `http://localhost:8000` in the browser. Do not open index.html directly. If 8000 is busy, use `python app.py --port 8001` at a new terminal and visit localhost:8001. No pip install is needed.

Five pages: Mission Control introduces the project; Plant Simulator edits values and thresholds; Live Dashboard shows latest saved readings; Analytics shows statistics and history; Reports builds a summary and exports a CSV.

A fresh database contains six demo snapshots. Use five core tests in [test scenarios](TEST_SCENARIOS.md). Baseline 32 °C, 12 mA, 62 L/min, 78%; raise temperature to 42.5 °C; try pressure 22 mA; update temperature high limit to 45 °C and save 42.5 °C again; generate ten Rising temperature snapshots. Each manual test uses the Set normal example button first and changes one value. Existing historical statuses retain the limit saved with that record. Stop and reopen the app to verify saved readings persist. The database is generated locally in data/instrupulse.sqlite3; do not share personal or production sensor data.

## 11. Think like a developer: classes, testing and debugging

A class combines state (attributes) and behaviour (methods). Example: [09_sensor_class.py](../learning/09_sensor_class.py) stores a sensor tag and a high limit. An object is a specific instance. Not every script needs classes: begin with functions, use classes when they help organize several related responsibilities.

A database stores structured information beyond the lifetime of a program. SQLite is a database file and is part of standard Python. Insert parameterized values with question-mark placeholders instead of building SQL strings. The example [10_sqlite_history.py](../learning/10_sqlite_history.py) creates a local learning_history.sqlite3 file; running twice adds two rows.

Testing is checking observed results against expected results. Begin with known inputs (4, 12, 20 mA), boundaries (3.9, 20.1 mA), invalid data and repeatability. Unit tests isolate a function; integration tests verify components together; manual scenario tests verify a user workflow. Assertions compare actual and expected. Run `python 11_test_scaling.py` in the learning folder. Temporarily change the formula, run tests, then restore it.

Debug using the error message and traceback: read the last line, locate the referenced file and line, check variables with print or a breakpoint, and make one change at a time. Typical issues: wrong terminal folder, forgotten save, indentation, variable name typo, missing library, incorrect interpreter, output file locked by Excel, port already occupied. Do not repeatedly install packages when there is no internet; choose the offline route.

## 12. Continue learning and build a portfolio

Take the [Tank Level Monitor mini-project](../mini-projects/tank-level-monitor/README.md) and extend it from one sensor to two. Keep units explicit. Make lower and upper limits configurable and test boundary equality. Use CSV and then SQLite. Build a small dashboard only after the calculations and data quality tests work.

When comfortable, learn sampling rate, Nyquist frequency, moving averages, filters, FFT and signal interpretation using the [vibration DSP project](../projects/advanced-vibration-dsp/README.md). Next learn persistence, hysteresis and separate quality events using the [alarm monitoring project](../projects/advanced-alarm-monitoring/README.md). Future topics include simulated serial protocols, APIs, embedded systems, time-series databases, web dashboards, anomaly detection and predictive maintenance. Real instrumentation work requires supervision and equipment-specific validation.

Follow [Further learning](FURTHER_LEARNING.md) and [Submission guide](SUBMISSION_GUIDE.md). Keep your own experiments; use fictional data, avoid committing credentials or local databases, document limitations and show repeatable test evidence.

**Remember:** read → predict → edit → save → run → observe → explain. A good engineer understands not just what a program prints, but why.
