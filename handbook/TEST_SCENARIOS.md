# Practical Test Scenarios and Observations

Solete, Vijayawada • SAHE EIE 2024 batch • Aryan Karthikk (askk.pro@gmail.com)

Run tests from their project folder; use the correct package or offline route. Use only simulated readings. Record the input, expected result, actual result and PASS/FAIL. Do not alter an original data file permanently; restore each edited row. Where a CSV is open in Excel, close it before rerunning.

## Temperature Analyzer

Commands: `python offline_temperature_lab.py` (no packages) or `python analyze.py` (full solution). Use the same route throughout. View the generated `summary.txt` and `validated_log.csv` in the corresponding output folder.

| Test | What to do | Expected observation |
|---|---|---|
| T01 | Run the supplied data unchanged | 120 total, 118 valid, 2 invalid; average 31.18 °C, 30 readings ≥35 °C |
| T02 | Run script with `--threshold 34` | Count increases or stays the same; valid count unchanged |
| T03 | Run script with `--threshold 36` | Count decreases or stays the same; valid count unchanged |
| T04 | Edit the first temperature (24.08) to 45; save and run default threshold | Same number of valid rows; mean rises; high count rises by one |
| T05 | Set that first temperature to 130; save and run | 117 valid, 3 invalid; no validated value for first row |
| T06 | Restore original 24.08; run | Original baseline returns |

Explain why threshold changes do not affect validity, why a valid high value differs from bad data, and why invalid values are excluded from statistics. Inspect the sample [temperature trend](../projects/temperature-analyzer/outputs/temperature_trend.png). The offline script does not update PNG graphs.

Automated tests: `python -m unittest -v test_offline_temperature` or, with dependencies, `python -m unittest -v`. Some reference tests regenerate original inputs; finish edits first.

## Virtual Pressure Acquisition

Commands: `python offline_pressure_lab.py` (standard Python), or `python acquire_calibrate.py` (full solution). See `outputs_offline/` or `outputs/`. Do not run the generator while experimenting.

| Test | Edit first line of data/simulated_serial_frames.txt | Expected observation |
|---|---|---|
| P01 | Original: 2026-12-17T11:15:00,PT-201,7.302 | 60 frames, 54 good, 6 invalid; nominal MAE 0.03484, corrected MAE 0.00868 bar |
| P02 | PT-201,12.0 (keep original timestamp) | GOOD; nominal 5.00 bar(g), corrected ≈4.975 |
| P03 | PT-201,15.2 | GOOD; nominal 7.00 bar(g) |
| P04 | PT-201,22.0 | OUT_OF_RANGE; pressure empty; 53 good, 7 invalid |
| P05 | PT-999,12.0 | WRONG_TAG; pressure empty; 53 good, 7 invalid |
| P06 | Restore PT-201,7.302 | Original baseline returns |

Extras: check 4 mA and 20 mA endpoints and blank current. Review [calibration and trend](../projects/pressure-acquisition/outputs/pressure_calibration_and_trend.png) and [verification MAE](../projects/pressure-acquisition/outputs/verification_mae.png). Explain nominal scaling versus fitted correction and why verification uses independent points.

Automated tests: `python -m unittest -v test_offline_pressure` or `python -m unittest -v` with its dependencies.

## InstruPulse X: five core experiments

Run `python app.py`; browse localhost:8000. Assume an untouched six-snapshot demo database with default limits (temperature 40°C, pressure 8 bar gauge, flow 90 L/min, tank level 90%). If already used, counts will differ; do not delete existing results. To start from a fresh history without overwriting one, stop the server, back up/rename its SQLite database and restart.

1. **Normal snapshot:** Plant Simulator → Set normal example → Save snapshot to database. Confirm Temperature 32°C, Pressure 12 mA → 5.00 bar(g), Flow 62 L/min, Level 78%, all NORMAL. Total 7.
2. **Valid high:** Set normal example → change only temperature to 42.5°C → save. Dashboard temperature HIGH, other three NORMAL. Total 8.
3. **Invalid input:** Set normal example → change only current to 22 mA → save. Pressure INVALID / OUT_OF_RANGE, no engineering value. Total 9.
4. **Configure threshold:** Threshold settings → change temperature high limit from 40°C to 45°C → Save high limits. Click Set normal example, set temperature 42.5°C, save. New record NORMAL and earlier record HIGH remains. Total 10.
5. **Scenario:** Generate a scenario → Rising temperature → 10 snapshots → Generate and save. Temperature rises from 33 to 54°C; six of the new temperatures are NORMAL, four HIGH at the 45°C limit. Total 20.

Analytics → Temperature → Latest 20. Expected minimum 28°C, maximum 54°C, average 39.475°C, population SD ≈7.288°C, 20 valid, six HIGH, zero invalid. Select Pressure: 19 valid, one invalid, plot gap on saved snapshot 9. Scenario-generated flow, pressure and level values vary between runs. Do not assume a precise mean for them.

Reports → All instruments → Latest 20 → Generate report. Expected 20 snapshots × 4 instruments = 80 measurement rows, of which 79 are valid and one invalid. Export the measurement CSV, verify the raw value, engineering units, quality and saved thresholds. Print or save PDF if needed. Stop and restart the server; observe retained data. Note: do not save extra snapshots when checking expected totals.

Automated: `python -m unittest -v` (six tests, no dependencies). The database tests use temporary databases rather than the student's application database.

## Tank-level mini-project

Run `python tank_monitor.py`, then `python -m unittest -v`. Examine the CSV report. The supplied values map 4/7.2/12/16.8/20 mA to 0/20/50/80/100%; statuses LOW, LOW, NORMAL, HIGH, HIGH. 22 mA and blank are INVALID. Change 12 mA to 16.8 mA, observe HIGH, restore and rerun. Write a test for just below 4 mA and just above 20 mA.

## Advanced projects

### Vibration DSP
Use `python dsp_lab.py` and `python -m unittest -v` with installed requirements. Compare raw FFT peak near 30 Hz and higher tones 120/220 Hz; run the documented cutoff variant; explain why amplitude changes and why offline filtering is not suitable as a live causal filter. Inspect baseline plots.

### Alarm Monitoring
Run `python monitor.py`, `python -m unittest -v` with installed requirements. Baseline 120 samples, two invalid observations, eight event log entries. Identify the entry and clear thresholds and hysteresis. Explain why invalid data holds the previous alarm state while quality is UNKNOWN. Try the documented test cases and report differences.

## Record evidence

| Test ID | Input or change | Expected | Actual | PASS / FAIL | Explanation |
|---|---|---|---|---|---|
| Example | 12 mA | 5 bar(g) | 5.00 bar(g) | PASS | Linear mapping |
| Your test |  |  |  |  |  |

An incorrect result is useful evidence. Explain your debugging steps rather than changing the expected outcome after the fact.
