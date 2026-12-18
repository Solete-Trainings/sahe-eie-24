"""Classroom reference solution: validate, summarize and plot a simulated temperature log."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import linregress
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent

def analyze(path, output, alarm_c=35.0):
    df = pd.read_csv(path, parse_dates=["timestamp"])
    required = {"timestamp", "sensor_id", "temperature_c"}
    if not required.issubset(df.columns):
        raise ValueError(f"Missing columns: {required - set(df.columns)}")
    if df.empty or df["sensor_id"].nunique() != 1:
        raise ValueError("Expected a non-empty, single-sensor log")
    df = df.sort_values("timestamp").reset_index(drop=True)
    df["temperature_c"] = pd.to_numeric(df["temperature_c"], errors="coerce")
    df["elapsed_s"] = (df["timestamp"] - df["timestamp"].iloc[0]).dt.total_seconds()
    df["valid"] = (df["timestamp"].notna() & np.isfinite(df["temperature_c"])
                   & df["temperature_c"].between(0, 100))
    df["temperature_valid_c"] = df["temperature_c"].where(df["valid"])
    df["alarm"] = df["valid"] & (df["temperature_c"] >= alarm_c)
    valid = df.loc[df["valid"]]
    if len(valid) < 2 or valid["elapsed_s"].nunique() < 2:
        raise ValueError("Need at least two valid readings at different times")
    stats = valid["temperature_c"].agg(["count", "min", "max", "mean", "std"])
    slope = linregress(valid["elapsed_s"], valid["temperature_c"]).slope
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    df.to_csv(output / "validated_log.csv", index=False)
    report = (f"SIMULATED DATA — classroom only\nTotal rows: {len(df)}\nValid rows: {len(valid)}\n"
              f"Invalid rows: {len(df)-len(valid)}\nMinimum: {stats['min']:.2f} °C\n"
              f"Maximum: {stats['max']:.2f} °C\nMean: {stats['mean']:.2f} °C\n"
              f"Sample SD: {stats['std']:.2f} °C\nTrend slope: {slope:.3f} °C/s\n"
              f"Readings at or above {alarm_c:g} °C: {int(df['alarm'].sum())}\n")
    (output / "summary.txt").write_text(report, encoding="utf-8")
    fig, ax = plt.subplots(figsize=(10.5, 4.7), facecolor="#F4F6F8")
    ax.set_facecolor("#FFFFFF")
    ax.plot(df["elapsed_s"], df["temperature_valid_c"], color="#315B7C", lw=2, label="Valid temperature")
    ax.axhline(alarm_c, color="#F2A900", linestyle="--", lw=2, label=f"Illustrative threshold ({alarm_c:g} °C)")
    flagged = df[df["alarm"]]
    ax.scatter(flagged["elapsed_s"], flagged["temperature_c"], color="#C77A00", s=15, zorder=4)
    ax.set(xlabel="Elapsed time (s)", ylabel="Temperature (°C)", title="TT-101 | Simulated temperature trend")
    ax.legend(loc="upper left", frameon=False)
    ax.grid(alpha=0.2)
    fig.tight_layout()
    fig.savefig(output / "temperature_trend.png", dpi=180)
    plt.close(fig)
    print(report)
    return df, stats, slope

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=ROOT / "data" / "temperature_log.csv")
    parser.add_argument("--output", type=Path, default=ROOT / "outputs")
    parser.add_argument("--threshold", type=float, default=35.0)
    args = parser.parse_args()
    analyze(args.input, args.output, args.threshold)
