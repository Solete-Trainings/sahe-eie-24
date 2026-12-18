"""Fictional tank-level monitor: input validation, scaling, and a CSV report."""
import csv
from pathlib import Path
from math import isfinite

ROOT = Path(__file__).resolve().parent
LOW, HIGH = 20.0, 80.0

def classify(raw):
    try:
        current = float(raw)
    except (ValueError, TypeError):
        return None, "INVALID"
    if not isfinite(current) or not 4 <= current <= 20:
        return None, "INVALID"
    level = (current - 4) * 100 / 16
    if level <= LOW:
        return level, "LOW"
    if level >= HIGH:
        return level, "HIGH"
    return level, "NORMAL"

def run(path, output):
    with Path(path).open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    output = Path(output)
    output.parent.mkdir(exist_ok=True, parents=True)
    with output.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp", "raw_ma", "level_percent", "status"])
        for row in rows:
            level, status = classify(row["current_ma"])
            writer.writerow([row["timestamp"], row["current_ma"], level, status])
            print(row["current_ma"], "mA →", level if level is not None else "no value", status)

if __name__ == "__main__":
    run(ROOT/"data"/"readings.csv", ROOT/"outputs"/"tank_report.csv")
