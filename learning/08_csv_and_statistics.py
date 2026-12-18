import csv
from pathlib import Path
from statistics import mean, stdev
from math import isfinite

path = Path(__file__).resolve().parent / "data" / "temperature.csv"
valid, invalid = [], 0
with path.open(encoding="utf-8", newline="") as file:
    for row in csv.DictReader(file):
        try:
            value = float(row["temperature_c"])
            if not isfinite(value) or not 0 <= value <= 100:
                raise ValueError("Out of range")
        except ValueError:
            invalid += 1
        else:
            valid.append(value)
print("Valid:", len(valid), "Invalid:", invalid)
if valid:
    print("Minimum:", min(valid), "Maximum:", max(valid), "Average:", mean(valid))
if len(valid) >= 2:
    print("Sample standard deviation:", stdev(valid))
