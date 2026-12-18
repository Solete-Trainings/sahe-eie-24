# Further Learning Roadmap

This is a suggested progression, not a deadline. Complete a stage when you can explain and test its concepts.

| Stage | Learn | Build and demonstrate |
|---|---|---|
| 1 | Python syntax, conditionals, loops, lists, functions, errors | Small sensor converter and tests |
| 2 | CSV, timestamps, paths, data quality, statistics | Temperature log analyzer, report and trend |
| 3 | Linear scaling, reference measurements, accuracy, verification | Pressure acquisition project; show invalid data and fitted vs nominal |
| 4 | Classes, modules, SQLite, HTML/CSS/JS, API requests | Extend InstruPulse X with a new fictional instrument |
| 5 | NumPy, pandas, Matplotlib, SciPy, sampling, filters, FFT | Vibration DSP project and explanation of signal/noise |
| 6 | Hysteresis, time-series history, data-quality events | Multi-sensor alarm monitoring simulation |
| 7 | JSON, REST APIs, simulated serial data, networking basics | Simulated acquisition with a documented message schema |
| 8 | Data science fundamentals, feature engineering, supervised vs unsupervised learning | Offline anomaly-detection experiment with labeled synthetic test data |
| 9 | Hardware and embedded development under supervision | Prototype with instructor-approved equipment; document isolation and specifications |

## Recommended resources

- [Official Python tutorial](https://docs.python.org/3/tutorial/): language fundamentals.
- [Python standard library](https://docs.python.org/3/library/): csv, pathlib, statistics, sqlite3, unittest.
- [NumPy user guide](https://numpy.org/doc/stable/user/), [pandas getting started](https://pandas.pydata.org/docs/getting_started/), [Matplotlib tutorials](https://matplotlib.org/stable/tutorials/index.html), [SciPy user guide](https://docs.scipy.org/doc/scipy/tutorial/index.html): scientific tooling.
- [Git documentation](https://git-scm.com/doc): commits, branches and working copies.
- [SQLite documentation](https://sqlite.org/docs.html): local relational database basics.

## Beyond the supplied projects

Try a moving average with a documented window, validation that distinguishes missing vs out-of-range, per-sensor summary statistics, CSV export filtered by date, configurable engineering ranges, unit tests for boundary values, SQLite history and a simple dashboard. Draw the data flow before coding. Start with a simulation; never attach the classroom code to real transmitters, PLCs, pumps or safety-critical equipment.

For an AI mini-project, define a measurable problem, begin with a transparent rule-based baseline, create separate training and test data, report false positives/negatives, and avoid inferring actual equipment health from fictional records. Do not use unverified model output for safety decisions.
