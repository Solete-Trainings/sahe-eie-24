# Python for Instrumentation Engineering

**Solete, Vijayawada**  
**Siddhartha Academy of Higher Education (SAHE), Department of Electronics and Instrumentation Engineering**  
**2024 B.Tech batch — second-year cohort**  
**Trainer:** Aryan Karthikk · [askk.pro@gmail.com](mailto:askk.pro@gmail.com)

Welcome! This repository is your course companion: start from zero Python experience, learn to work with instrumentation data, run the supplied projects, test your observations, and gradually build your own applications.

## Start here

1. On this repository page, select **Code → Download ZIP**. Extract it before opening in VS Code. Alternatively, run `git clone https://github.com/Solete-Trainings/sahe-eie-24.git` if Git is installed.
2. Read the [student handbook](handbook/STUDENT_HANDBOOK.md) ([downloadable offline HTML](handbook/STUDENT_HANDBOOK.html)).
3. Work through the [Python learning examples](learning/README.md) in sequence.
4. Complete the three core projects below; follow each project's README and [test scenarios](handbook/TEST_SCENARIOS.md).
5. Choose a [mini-project](mini-projects/README.md) and plan your [next learning steps](handbook/FURTHER_LEARNING.md).

## Course learning path

| Stage | Material | What you learn |
|---|---|---|
| Foundations | [Student handbook](handbook/STUDENT_HANDBOOK.md) and [runnable examples](learning/) | Python setup, variables, conditions, loops, functions, lists, dictionaries, CSV, errors, testing, SQLite |
| Core project 1 | [Temperature Analyzer](projects/temperature-analyzer/) | Read sensor data, validate values, calculate statistics and observe trends |
| Core project 2 | [Virtual Pressure Acquisition](projects/pressure-acquisition/) | 4–20 mA scaling, input validation, calibration, independent verification |
| Core project 3 | [InstruPulse X](projects/instrupulse-x/) | Local web application, simulated measurements, SQLite, dashboard, history and reports |
| Practice mini-project | [Tank Level Monitor](mini-projects/tank-level-monitor/) | Reuse functions, thresholds, test cases and CSV logging |
| Further project | [Vibration DSP](projects/advanced-vibration-dsp/) | Sampling, filters and FFT |
| Further project | [Alarm Monitoring](projects/advanced-alarm-monitoring/) | Persistence, hysteresis, quality events and trends |

## Quick start: zero-dependency route

Install Python 3.10 or newer. Open the selected project folder in VS Code, select **Terminal → New Terminal**, and run:

| Project | Command |
|---|---|
| Temperature | `python offline_temperature_lab.py` |
| Pressure | `python offline_pressure_lab.py` |
| InstruPulse X | `python app.py` then open `http://localhost:8000` |
| Tank level | `python tank_monitor.py` |

No pip installation is required for these routes. The full temperature/pressure reference solutions and advanced examples use additional packages; their README files explain installation. Do not run commands from the repository root unless instructed.

## Tests and student submissions

Use the [test scenarios](handbook/TEST_SCENARIOS.md) as a practical checklist. For each exercise, record the input, expected result, actual result and PASS/FAIL. Keep your own working copy and restore baseline input data after experiments. Refer to the [submission guide](handbook/SUBMISSION_GUIDE.md).

All readings, equipment identifiers, thresholds, and plant behaviours here are fictional teaching examples. This is not verified industrial control, machinery protection or production monitoring software. Do not connect real hardware or use the sample code to control any equipment.

**Contact for course questions:** Aryan Karthikk, Solete, Vijayawada — askk.pro@gmail.com.
