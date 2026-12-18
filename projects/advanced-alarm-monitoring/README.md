# Advanced Project: Alarm Monitoring
## Engineering Data Visualization — Sensor Monitoring Mini-Project

Offline/accelerated playback of synthetic pressure and temperature measurements, with an optional local GUI demonstration. This is educational code, not a live plant alarm, an interlock, or validated machinery protection.

### Start here
Extract the ZIP, open a terminal in the project folder, and run:
```sh
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python monitor.py
python -m unittest -v
python -m jupyter lab
```
Open `student_lab.ipynb`. The default CLI regenerates the deterministic input and replaces outputs. Save a copy of baseline results before making changes. If the GUI is supported, run `python monitor.py --live --delay 0.15` for accelerated replay with a rolling 30-sample display. This pause controls playback speed, not the acquisition interval. The final plot window stays open until closed. The offline report and tests were verified; an actual graphical display was not tested. If needed, use the standard non-GUI command. No hardware needed.

### Measurement chain and rules
- PT-201: simulated 4–20 mA pressure transmitter; 0–10 bar gauge nominal span. The same illustrative calibration from Pressure Acquisition is applied: P = 0.631313 × I − 2.601010. Reject nonfinite or outside 4–20 mA before converting. The generator creates currents using the inverse of this classroom calibration.
- TT-101: already-converted temperature in °C, classroom valid range 0–100. Reject blank/nonfinite/out-of-range values.
- Exactly 120 records at 1 Hz with timezone-aware UTC source timestamps. The replay validates continuity. A duplicate or missing timestamp stops the replay; a production system needs explicit gap policy and recovery.
- Separate axes and units. The five-sample trailing mean is for display only; it starts after five consecutive good observations and resets following invalid quality.
- Pressure HIGH enters at ≥7.5 bar gauge for three consecutive good records; clears at ≤7.2 for three consecutive good records. Temperature HIGH enters at ≥70°C for three consecutive good records; clears at ≤68°C for three consecutive good records. The raw validated engineering measurement drives each alarm.
- Invalid readings reset pending streaks and smooth history, and hold the last alarm state. The live status reads UNKNOWN with the held state; never treat invalid as normal. The event log records transitions and separate data-quality changes. All thresholds and persistence rules are illustrative.

### Expected baseline
120 measurement rows; one deliberate invalid pressure current (22.5 mA at elapsed time 75 s) and one missing temperature (90 s). Eight events: two HIGH_ENTER, two HIGH_CLEAR, two DATA_INVALID and two DATA_RECOVERED. Pressure enters at 36 s, clears at 68 s; temperature enters at 60 s, clears at 94 s. Source time begins at 10:00 UTC (15:30 IST on December 17).

### Files and exercises
- `monitor.py` generator, monitoring state, rolling plotting, CSV and summary output.
- `data/sensor_replay.csv`: source records.
- `outputs/measurement_log.csv`: raw data, engineering values, display values, quality and held alarm states.
- `outputs/alarm_events.csv`: change-only event journal, source timestamp, channel, type, value and units.
- `outputs/summary.json` and two trend diagrams.
- `student_lab.ipynb`: inspection, replay, plots and challenges.

1. Locate two bad records in the input and verify their raw data and quality in the measurement log.
2. List HIGH_ENTER and HIGH_CLEAR events. Relate each timestamp to three consecutive threshold checks.
3. In a notebook toy Channel instance, send two above-threshold values then an invalid value. Confirm HIGH does not enter. Inject three valid high values, then three at or below the clear value.
4. Use a Channel instance with a smaller hysteresis gap; explain how that could increase repeated transitions.
5. Report both alarms and quality events; explain why a smoothed trace may be inappropriate for real-time alarm decisions.
6. Change a copy of the timestamp sequence and confirm the replay rejects it.

Submit the measurement CSV, event CSV, trend plot and a one-paragraph interpretation. Explain the simulation and what would need validation before production use.

---
**Solete, Vijayawada · SAHE EIE 2024 batch · Aryan Karthikk · askk.pro@gmail.com**
