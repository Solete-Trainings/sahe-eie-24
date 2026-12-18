PRESSURE ACQUISITION: IF PIP CANNOT CONNECT TO INTERNET
Python 3.10 or newer is sufficient. No packages are required.
Open the extracted project folder in VS Code, then Terminal > New Terminal.
Run: python offline_pressure_lab.py
It uses the three already-supplied data files and produces outputs_offline/.
The original outputs/ folder and inputs are not modified.
Expected: Frames 60, Good 54, Invalid 6; nominal MAE 0.03484 bar, corrected 0.00868 bar.
Open existing outputs/pressure_calibration_and_trend.png and verification_mae.png for baseline illustrations.
This fallback does not generate fresh data or plots. To regenerate those, install original requirements and follow README.md.
Classroom simulation only; no physical hardware.
