# Python for Instrumentation Engineering

**Solete, Vijayawada**  
**Siddhartha Academy of Higher Education (SAHE) — Department of Electronics and Instrumentation Engineering**  
**2024 B.Tech batch — second-year cohort**  
**Trainer:** Aryan Karthikk · [askk.pro@gmail.com](mailto:askk.pro@gmail.com)

Welcome, future instrumentation engineers! This is your course companion. You do not need previous programming experience or physical instruments to get started. Learn Python, work with simulated sensor data, test the results, and build your own applications.

**Repository:** [github.com/Solete-Trainings/sahe-eie-24](https://github.com/Solete-Trainings/sahe-eie-24) · **[Download complete course ZIP](https://github.com/Solete-Trainings/sahe-eie-24/archive/refs/heads/main.zip)**

You can read and download this public repository without creating a GitHub account. You need a computer to run the projects; you can read the handbook on your phone.

## 1. Where to begin

| If you want to… | Open this |
|---|---|
| Learn Python from the beginning | [Student handbook](handbook/STUDENT_HANDBOOK.md) · [Python examples](learning/README.md) |
| Understand and run the workshop projects | [Temperature Analyzer](projects/temperature-analyzer/README.md) · [Pressure Acquisition](projects/pressure-acquisition/README.md) · [InstruPulse X](projects/instrupulse-x/README.md) |
| Experiment and verify results | [Practical test scenarios](handbook/TEST_SCENARIOS.md) |
| Build your own application | [Mini-projects](mini-projects/README.md) |
| Plan further learning | [Learning roadmap](handbook/FURTHER_LEARNING.md) |
| Prepare your project submission | [Submission guide](handbook/SUBMISSION_GUIDE.md) |

**Read offline:** Download and extract the course ZIP, then open `handbook/STUDENT_HANDBOOK.html` in a browser. GitHub shows the [HTML file](handbook/STUDENT_HANDBOOK.html) as source code; the downloaded file displays the formatted handbook.

## 2. Install the software (one-time setup)

These instructions primarily use Windows and VS Code.

| Software | Purpose | Download |
|---|---|---|
| Python 3.10 or newer (3.11 or 3.12 recommended) | Runs the programs | [python.org/downloads](https://www.python.org/downloads/) |
| Visual Studio Code | Opens and edits project files | [code.visualstudio.com](https://code.visualstudio.com/) |
| Git (optional) | Clones and updates the course | [git-scm.com/downloads](https://git-scm.com/downloads) |
| Chrome, Edge or another browser | Reads HTML notes and opens InstruPulse X | Use an installed browser |

If Python or Git is already installed, do not reinstall unnecessarily. When using the traditional Windows Python installer, select **Add Python to PATH**. After installation, reopen PowerShell or VS Code. In PowerShell, check:

```powershell
python --version
git --version
```

If `python` is not recognised but `py --version` works, use `py` for the initial Python or virtual-environment commands. On macOS/Linux, use `python3` if `python` is unavailable. Git is not required when you use the ZIP method.

In VS Code, you may install the **Python** extension by Microsoft (recommended but not required to run scripts in the terminal). The standard-library projects do not require NumPy, pandas, Jupyter or any other additional packages.

## 3. Get the course onto your computer

Choose **one** of the two methods below.

### Option A — Download ZIP (easiest for beginners)

1. Open [the repository](https://github.com/Solete-Trainings/sahe-eie-24).
2. Click the green **Code** button, then **Download ZIP** (or use the direct ZIP link at the top).
3. In Windows File Explorer, right-click the downloaded ZIP and choose **Extract All**.
4. Choose an easy-to-find folder, such as `Documents`.
5. Open the extracted `sahe-eie-24-main` folder. Check that you can see `README.md`, `handbook`, `learning`, `projects` and `mini-projects`.

Do not try to run Python files from inside an unextracted ZIP.

### Option B — Clone using Git (recommended for continued learning)

Open PowerShell in the folder where you want your course copy. This example uses your Windows home folder:

```powershell
cd $HOME
git clone https://github.com/Solete-Trainings/sahe-eie-24.git
cd sahe-eie-24
```

Git creates the `sahe-eie-24` folder automatically. No GitHub login is required to clone this public repository. You only need internet for the download, not for the basic offline labs themselves.

If the clone folder already exists, open it rather than cloning into it again. If you downloaded the ZIP instead, open the extracted folder; it is not a Git clone.

**Updating a Git clone later:** Open the cloned repository folder and check your changes first.

```powershell
git status
git pull --ff-only
```

Only run the pull if your working copy is clean and you have backed up your own work. If you have experiments or modified files, keep them in a separate personal copy before updating. Alternatively, download a fresh ZIP into a different folder. Never discard your work just to get an update.

## 4. Open the course in VS Code

1. Start VS Code.
2. Select **File → Open Folder**.
3. Select `sahe-eie-24` (Git) or `sahe-eie-24-main` (ZIP).
4. Choose **Terminal → New Terminal**. The terminal should start in the open folder.
5. Open `README.md` in the Explorer to read these instructions again.

Optional: use **Ctrl+Shift+V** while a Markdown file is open to view its formatted preview.

The main folders are:

```text
sahe-eie-24/
├── README.md
├── handbook/         Student notes, test scenarios, roadmap, submission guide
├── learning/         Beginner-friendly runnable Python examples
├── projects/         Three core projects and two advanced projects
└── mini-projects/    Independent practice projects
```

Inside each project, its own README explains its inputs, program logic, outputs and tests. Run commands from the specified project folder, not from the repository root.

## 5. Run your first Python program

From the repository root in the VS Code terminal:

```powershell
cd learning
python 01_first_program.py
```

Expected output:

```text
Hello, instrumentation engineer!
TT-101: 32.0 °C
```

Open `learning/01_first_program.py`. Change `temperature_c = 32.0` to `temperature_c = 45.0`. Press **Ctrl+S**, then run the same command again. Observe the new output. Restore the original value afterwards.

Continue with the [11 Python learning examples](learning/README.md): variables, types, conditions, loops, collections, functions, exceptions, CSV and statistics, classes, SQLite and testing. Read the handbook alongside the programs.

Don't just copy code. For every example: **predict → change one value → save → run → observe → explain.**

## 6. Run the three core projects

Each command block below begins at the **repository root**. To switch projects, open a new terminal rooted at the repository folder, or return to the root before starting the next block.

### Project 1 — Temperature Analyzer

[Project guide](projects/temperature-analyzer/README.md)

```powershell
cd projects/temperature-analyzer
python offline_temperature_lab.py
```

Open `outputs_offline/summary.txt` and `outputs_offline/validated_log.csv`. With the supplied data, expect 120 readings, 118 valid, two invalid and a mean near 31.18°C.

Try the same analysis with different high thresholds:

```powershell
python offline_temperature_lab.py --threshold 34
python offline_temperature_lab.py --threshold 36
```

Compare the number of high readings. Then open `data/temperature_log.csv`, change the first temperature from 24.08 to 45, save and rerun the default command. Try 130 as an invalid reading. Restore 24.08 after the experiment. Close the CSV in Excel before rerunning if it is locked.

### Project 2 — Virtual Pressure Acquisition and Calibration

[Project guide](projects/pressure-acquisition/README.md)

```powershell
cd projects/pressure-acquisition
python offline_pressure_lab.py
```

Open the reports in `outputs_offline/`. With the original data, expect 60 frames, 54 good and six invalid.

Open `data/simulated_serial_frames.txt` and change only the current value in the first line, retaining its timestamp and PT-201 tag. Save and rerun after each change.

| Input | Expected nominal pressure (0–10 bar gauge range) |
|---|---|
| 4 mA | 0.00 bar(g) |
| 12 mA | 5.00 bar(g) |
| 15.2 mA | 7.00 bar(g) |
| 20 mA | 10.00 bar(g) |
| 22 mA | Invalid — outside classroom range |

Compare the nominal and corrected pressure columns; calibration may change the estimate slightly. Restore the original first-line current of 7.302 mA when finished. Do not run the data generator during these experiments, because it replaces the input data.

The two offline scripts above use only standard Python; their new results are CSV/text reports. The existing PNG plots in `outputs/` are baseline illustrations and are not regenerated by the offline scripts.

### Project 3 — InstruPulse X: Smart Industrial Monitoring

[Project guide](projects/instrupulse-x/README.md) · [Downloadable operating guide](projects/instrupulse-x/START_HERE.html)

```powershell
cd projects/instrupulse-x
python app.py
```

Leave the terminal running and open **[http://localhost:8000](http://localhost:8000)** in your computer's browser. Do not open the static index.html directly. This is a local address, not a publicly hosted dashboard; the Python program must be running on your computer.

The five screens are Mission Control, Plant Simulator, Live Dashboard, Analytics and Reports. Try these experiments using the default limits:

1. Plant Simulator → set normal example → save snapshot. Observe all NORMAL and pressure 5.00 bar(g).
2. Change only temperature to 42.5°C → save. Dashboard shows HIGH at the default 40°C limit.
3. Set normal example → change pressure current to 22 mA → save. Pressure is INVALID.
4. Change the temperature high limit to 45°C → save settings → save another 42.5°C reading. Its status becomes NORMAL; the earlier HIGH record remains in history.
5. Generate a rising-temperature scenario with ten snapshots. Compare the trend, statistics and reports. Export CSV.

The SQLite database is created automatically. Stop the server with **Ctrl+C**. Restart and observe how saved history persists. No pip installation or database server is needed.

If port 8000 is occupied, run `python app.py --port 8001` and open `http://localhost:8001` instead.

## 7. Virtual environments and dependencies (full versions / advanced projects)

A virtual environment is an isolated Python installation for a project. It avoids conflicts between packages.

For the basic learning examples, two offline labs, InstruPulse X and tank-level mini-project, package installation is **not** needed. To run the full reference solutions and advanced projects, open the corresponding project folder first and set up its own environment.

Windows PowerShell (no activation needed):

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

If you prefer to activate it, run ` .\.venv\Scripts\Activate.ps1 ` and then use `python` normally. If activation is blocked by your college's PowerShell policy, use the direct `.venv\Scripts\python.exe` commands instead. Do not change institutional security settings.

macOS/Linux:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

With the environment ready, use its Python to run the appropriate script. For example, in the temperature project on Windows:

```powershell
.\.venv\Scripts\python.exe analyze.py
```

In the pressure folder, run `acquire_calibrate.py` instead. Read each project's README for the complete instructions and optional notebook activities. In VS Code, use the Command Palette (**Ctrl+Shift+P**) → **Python: Select Interpreter** to choose the project's `.venv` interpreter when the Python extension is installed.

If pip shows a network or DNS error (for example, `getaddrinfo failed`), the computer may not be able to reach the package repository. Use the zero-dependency alternatives until internet access is available. Do not keep reinstalling Python merely because pip cannot reach the internet.

## 8. Testing, observations and results

Follow the [practical test scenarios](handbook/TEST_SCENARIOS.md) for more detailed steps, expected results and automated tests.

| Project | Standard-library test command (run in its own folder) |
|---|---|
| Temperature Analyzer | `python -m unittest -v test_offline_temperature` |
| Pressure Acquisition | `python -m unittest -v test_offline_pressure` |
| InstruPulse X | `python -m unittest -v` |
| Tank Level Monitor | `python -m unittest -v` |

Record a baseline first. Change one input or condition at a time, save the existing file, rerun and compare. Test normal, boundary and invalid values. Restore the original inputs before running tests; some full reference tests regenerate the supplied datasets. Avoid permanently changing the original files.

| Test | Input / change | Expected | Actual | PASS / FAIL |
|---|---|---|---|---|
| Example | 12 mA | 5 bar(g) | 5.00 bar(g) | PASS |

If a result is unexpected, explain it. Debugging is part of learning.

## 9. Build something on your own

| Stage | Project | What to learn |
|---|---|---|
| Independent mini-project | [Tank Level Monitor](mini-projects/tank-level-monitor/README.md) | Current scaling to percentage, thresholds, CSV report and tests |
| Advanced project | [Vibration Signal Processing](projects/advanced-vibration-dsp/README.md) | Sampling, filters and FFT |
| Advanced project | [Alarm Monitoring](projects/advanced-alarm-monitoring/README.md) | Persistence, hysteresis, data quality and trends |

For the tank project, enter `mini-projects/tank-level-monitor` from the repository root, run `python tank_monitor.py` and inspect the output CSV. Extend it with statistics, SQLite history or a web dashboard.

Explore the [further learning roadmap](handbook/FURTHER_LEARNING.md) after you are comfortable with the basics. Keep a separate personal working copy. For submissions, follow the [submission guide](handbook/SUBMISSION_GUIDE.md) and include your own code, outputs, tests and explanation.

## 10. Common problems

| Problem | What to do |
|---|---|
| `python` is not recognised | Reopen your terminal after installation. Check `py --version` (Windows) or `python3 --version` (macOS/Linux). |
| `git` is not recognised | Install Git or use Download ZIP instead. |
| `can't open file` | Check that you are in the correct folder. Run `dir` on Windows or `ls` on macOS/Linux. |
| `ModuleNotFoundError` | For a package-based project, install that project's requirements using the same interpreter. Or use the offline script where available. |
| pip cannot connect | Check the network with your lab administrator; use the offline routes in the meantime. |
| Dashboard does not open | Ensure that `python app.py` is still running. Try `http://127.0.0.1:8000` or the alternate port instructions above. |
| Changes are not visible | Press Ctrl+S. Rerun the Python command or save a new dashboard snapshot. Check that you edited the correct file. |

## Important

All readings, instrument identifiers, thresholds and plant behaviours are fictional teaching examples. They are not verified industrial control, machinery protection or production monitoring software. Do not connect real hardware, expose the local dashboard to a network or use the sample code to control equipment.

**Have a question?** Share the project name, file name, exact command, expected result, actual result and full error message. Do not publish personal information, passwords, private datasets or local databases in a public repository.

**Happy learning!**  
Aryan Karthikk · Solete, Vijayawada · [askk.pro@gmail.com](mailto:askk.pro@gmail.com)
