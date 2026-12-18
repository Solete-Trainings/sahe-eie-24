"""Standard-library alternative for the supplied fictional TT-101 log."""
import argparse
import csv
from datetime import datetime
from pathlib import Path
import math
from statistics import mean, stdev, linear_regression

ROOT = Path(__file__).resolve().parent

def parse_temperature(raw):
    """Return a valid classroom temperature, or None."""
    try:
        value = float(raw)
    except (ValueError, TypeError):
        return None
    return value if math.isfinite(value) and 0 <= value <= 100 else None

def analyze(path, output, threshold=35.0):
    with Path(path).open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows or len({row["sensor_id"] for row in rows}) != 1:
        raise ValueError("Expected a nonempty single-sensor CSV")
    readings = []
    for row in rows:
        try:
            timestamp = datetime.fromisoformat(row["timestamp"])
        except ValueError:
            timestamp = None
        value = parse_temperature(row["temperature_c"]) if timestamp is not None else None
        readings.append((timestamp, row, value))
    readings.sort(key=lambda item: (item[0] is None, item[0]))
    valid = [(stamp, value) for stamp, _, value in readings if value is not None]
    if len(valid) < 2:
        raise ValueError("At least two valid readings required")
    start = next(stamp for stamp, _, _ in readings if stamp is not None)
    elapsed = [(stamp - start).total_seconds() for stamp, _ in valid]
    values = [value for _, value in valid]
    slope, _ = linear_regression(elapsed, values)
    count = sum(value >= threshold for value in values)
    report = (f"SIMULATED DATA — classroom only\nTotal rows: {len(rows)}\nValid rows: {len(valid)}\n"
              f"Invalid rows: {len(rows)-len(valid)}\nMinimum: {min(values):.2f} °C\n"
              f"Maximum: {max(values):.2f} °C\nMean: {mean(values):.2f} °C\n"
              f"Sample SD: {stdev(values):.2f} °C\nTrend slope: {slope:.3f} °C/s\n"
              f"Readings at or above {threshold:g} °C: {count}\n")
    output = Path(output)
    output.mkdir(exist_ok=True, parents=True)
    (output / "summary.txt").write_text(report, encoding="utf-8")
    with (output / "validated_log.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp", "sensor_id", "raw_temperature_c", "valid", "temperature_valid_c", "alarm", "elapsed_s"])
        for stamp, row, value in readings:
            writer.writerow([row["timestamp"], row["sensor_id"], row["temperature_c"],
                             value is not None, value, value is not None and value >= threshold,
                             (stamp-start).total_seconds() if stamp else None])
    print(report)
    return {"total":len(rows), "valid":len(valid), "mean":mean(values), "high":count, "slope":slope}

if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=ROOT/"data"/"temperature_log.csv")
    parser.add_argument("--output", type=Path, default=ROOT/"outputs_offline")
    parser.add_argument("--threshold", type=float, default=35.0)
    args=parser.parse_args()
    analyze(args.input,args.output,args.threshold)
