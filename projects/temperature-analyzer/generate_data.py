"""Create a reproducible SIMULATED temperature log; no physical equipment."""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
def generate():
    rng = np.random.default_rng(42)
    seconds = np.arange(120)
    temp = 24 + 0.12 * seconds + 0.55 * np.sin(seconds / 7) + rng.normal(0, 0.25, len(seconds))
    temp[35] = np.nan
    temp[78] = 180.0  # deliberately implausible for this hypothetical 0–100 °C sensor
    df = pd.DataFrame({"timestamp": pd.date_range("2026-12-17 09:30:00", periods=len(seconds), freq="s"),
                       "sensor_id": "TT-101", "temperature_c": np.round(temp, 2)})
    target = ROOT / "data" / "temperature_log.csv"
    target.parent.mkdir(exist_ok=True)
    df.to_csv(target, index=False)
    return target

if __name__ == "__main__":
    print("Saved", generate())
