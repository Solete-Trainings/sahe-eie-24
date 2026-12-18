"""Pressure acquisition classroom fallback: replay supplied data with standard Python only."""
import csv
import math
from statistics import linear_regression, mean
from datetime import datetime
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
OUTPUT = ROOT / "outputs_offline"

def nominal(current):
    return (current - 4.0) * 10.0 / 16.0

def read_csv(name):
    with (DATA / name).open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))

def parse_frame(raw):
    parts = raw.strip().split(",")
    if len(parts) != 3:
        return "", "", None, "BAD_FORMAT"
    timestamp, tag, signal = parts
    try:
        timestamp = datetime.fromisoformat(timestamp).isoformat(sep=" ")
    except ValueError:
        return "", tag, None, "BAD_TIMESTAMP"
    if tag != "PT-201":
        return timestamp, tag, None, "WRONG_TAG"
    try:
        current = float(signal)
    except ValueError:
        return timestamp, tag, None, "MISSING_SIGNAL" if not signal else "NON_NUMERIC"
    if not math.isfinite(current):
        return timestamp, tag, None, "NON_FINITE"
    if not 4 <= current <= 20:
        return timestamp, tag, current, "OUT_OF_RANGE"
    return timestamp, tag, current, "GOOD"

def write_csv(name, rows):
    with (OUTPUT / name).open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

def main():
    OUTPUT.mkdir(exist_ok=True)
    calibration = read_csv("calibration_points.csv")
    slope, intercept = linear_regression(
        [float(row["measured_ma"]) for row in calibration],
        [float(row["reference_bar_g"]) for row in calibration],
    )
    records = []
    for second, raw in enumerate((DATA / "simulated_serial_frames.txt").read_text(encoding="utf-8").splitlines()):
        timestamp, tag, current, quality = parse_frame(raw)
        records.append({
            "raw_frame": raw, "timestamp": timestamp, "sensor_id": tag,
            "current_ma": current, "quality": quality,
            "nominal_bar_g": nominal(current) if quality == "GOOD" else None,
            "corrected_bar_g": slope * current + intercept if quality == "GOOD" else None,
            "elapsed_s": second,
        })
    checks = []
    for row in read_csv("verification_points.csv"):
        reference, current = float(row["reference_bar_g"]), float(row["measured_ma"])
        n, c = nominal(current), slope * current + intercept
        checks.append({"reference_bar_g": reference, "measured_ma": current,
                       "nominal_bar_g": n, "corrected_bar_g": c,
                       "nominal_error_bar": n-reference, "corrected_error_bar": c-reference})
    counts = Counter(row["quality"] for row in records)
    text = (f"FICTIONAL PT-201 TRAINING DATA (STANDARD PYTHON FALLBACK)\n"
            f"Frames: {len(records)}\nGood: {counts['GOOD']}\n"
            f"Invalid: {len(records)-counts['GOOD']}\n"
            f"Calibration slope: {slope:.6f} bar/mA\n"
            f"Intercept: {intercept:.6f} bar gauge\n"
            f"Nominal check MAE: {mean(abs(row['nominal_error_bar']) for row in checks):.5f} bar\n"
            f"Corrected check MAE: {mean(abs(row['corrected_error_bar']) for row in checks):.5f} bar\n"
            + "\n".join(f"{key}: {value}" for key, value in counts.most_common()) + "\n")
    write_csv("acquired_pressure.csv", records)
    write_csv("verification_report.csv", checks)
    (OUTPUT / "summary.txt").write_text(text, encoding="utf-8")
    print(text)
    print("Results saved in:", OUTPUT)
    print("For the original baseline graphs, open the existing outputs/ PNG images.")

if __name__ == "__main__":
    main()
