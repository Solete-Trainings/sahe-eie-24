# InstruPulse X
## Smart Industrial Monitoring & Virtual Plant Operations

A complete, zero-dependency Python + SQLite + HTML/CSS/JavaScript classroom project.

## Quick start (Windows / macOS / Linux)

1. Extract the ZIP. In VS Code, use **File → Open Folder** and select the extracted `InstruPulse_X` folder.
2. Open **Terminal → New Terminal**. Run `python --version`. Python 3.10+ is required (3.11 or 3.12 recommended). On Windows, `py --version` is an alternative; macOS/Linux may use `python3 --version`.
3. Run:

       python app.py

4. Keep the terminal running. Open **http://localhost:8000** in Chrome or Edge.
   Use `http://127.0.0.1:8000` if localhost does not resolve. If port 8000 is already in use, run `python app.py --port 8001` and use the new address.
5. Use **Ctrl+C** in the terminal to stop the server.

**No pip install. No internet. No real instrument connection.** The SQLite database and six demonstration snapshots are created automatically on the first launch. The application server listens only on the local computer. Do not open the static index.html directly; use the local server address.

A virtual environment is optional because this project uses only the Python standard library. To use one:
    
    python -m venv .venv
    .\.venv\Scripts\python.exe app.py

On macOS/Linux use `.venv/bin/python app.py`. No activation or package installation is required. If VS Code Python extension is available, select the interpreter through the Command Palette; the extension is not required to run the command.

## Five pages

- **Mission Control:** project purpose, four instruments, how to operate.
- **Plant Simulator:** edit temperature, mA current, flow and level; preview pressure conversion and quality; save snapshots; configure high thresholds; generate batches of normal/heating/pressure/fault data.
- **Live Dashboard:** latest saved measurements, status, input/limit, recent trend and counts. It refreshes from SQLite periodically while visible; this is not live hardware telemetry.
- **Analytics:** select an instrument and snapshot window. View min, max, average, population standard deviation, valid/invalid counts, high counts, a line chart and raw/processed records.
- **Reports:** filter instruments and window, generate summary and observations, export matching detailed CSV, print/save PDF with browser print.

## Student exercises

| Experiment | Enter | Observe |
|---|---|---|
| Baseline | Temp 32°C, current 12 mA, flow 62 L/min, level 78% | 5.00 bar(g), all NORMAL at default limits |
| Temperature rise | Change only temperature to 42.5°C, save | HIGH with default 40°C threshold |
| Sensor fault | Change pressure current to 22 mA, save | INVALID; no converted pressure; chart gap |
| Threshold change | Save temperature limit 45°C, save 42.5°C again | NORMAL on new snapshot; old HIGH record stays |
| Trend | Generate Rising temperature, 10 snapshots | Rising trend and summaries |
| Report | Select Pressure or All instruments; export CSV | Raw value, engineering value, quality, status, timestamp, limit |

Default high thresholds: temperature 40°C, pressure 8 bar(g), flow 90 L/min, level 90%. A valid value at or above its saved limit is HIGH. This classification is for training only, not an actual protective alarm. Input range: temperature −20 to 120°C, pressure current 4–20 mA, flow 0–200 L/min, level 0–100%. The app stores invalid inputs and excludes invalid values from numerical statistics. Missing entries are marked invalid, not treated as zero.

Pressure uses nominal linear scaling: pressure (bar gauge) = (current − 4) × 10 ÷ 16. This project does not apply the calibration correction from Pressure Acquisition; no actual instrument calibration or physical model is represented.

## File map

- `app.py`: entry point, local HTTP server, JSON APIs, CSV export, static files.
- `instrumentation.py`: instrument metadata, pressure scaling, validity checks, high-limit decisions, descriptive statistics.
- `database.py`: SQLite tables, seed data, saving, reading, scenario generation, statistics.
- `static/index.html`: five web views.
- `static/style.css`: responsive industrial theme and print styles.
- `static/app.js`: navigation, form handling, API calls, canvas charts, reports.
- `static/assets/`: illustrative industrial photographs generated for the workshop.
- `static/favicon.svg`: local application icon.
- `test_project.py`: standard-library automated tests.
- `START_HERE.html`: mobile-friendly student operating guide.
- `START_WINDOWS.bat`: optional Windows launcher.
- `requirements.txt`: intentionally no third-party dependencies.
- `data/instrupulse.sqlite3`: created when first run. Stores settings, snapshots, readings, and a seed marker; persists between restarts.

## Verify the project

    python -m unittest -v

## Database note
Only if the server is stopped: copy `data/instrupulse.sqlite3` to back up your experiment. If you need a clean classroom dataset, rename the database file to a backup name and restart (a new six-snapshot demo database is created). This is a local learning application, not a production industrial control or cybersecurity-hardened system. Do not expose it to a network or connect actual equipment.

---
**Solete, Vijayawada · SAHE EIE 2024 batch · Aryan Karthikk · askk.pro@gmail.com**
