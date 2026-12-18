# Mini-project: Tank Level Monitor

Build a fictional tank-level application using Python, CSV input and status classification. No hardware or third-party packages are needed.

Open this folder in VS Code. Run:

```powershell
python tank_monitor.py
python -m unittest -v
```

Open `outputs/tank_report.csv`. Change only the current in an existing line of `data/readings.csv`, save, run, and inspect the report.

| Input | Level | Expected status |
|---|---:|---|
| 4 mA | 0% | LOW |
| 7.2 mA | 20% | LOW |
| 12 mA | 50% | NORMAL |
| 16.8 mA | 80% | HIGH |
| 20 mA | 100% | HIGH |
| 22 mA | blank | INVALID |

The illustrative signal range is 4–20 mA, engineering range 0–100%, LOW ≤20%, HIGH ≥80%. The pressure formula's 10-bar span does not apply. Never interpret invalid readings as zero.

Extend it: count status values, add configurable thresholds, plot trends using Matplotlib, store a history in SQLite, then build a local HTML dashboard. Submit the code, report, at least six tests and a brief explanation of your design. Do not implement or connect actual pump controls.

Solete, Vijayawada — SAHE EIE 2024 batch — Trainer: Aryan Karthikk, askk.pro@gmail.com.
