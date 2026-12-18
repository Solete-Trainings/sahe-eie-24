"""Reproducible fictional PT-201 pressure transmitter data."""
from pathlib import Path
from datetime import datetime, timedelta
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent

def generate():
    data = ROOT / "data"
    data.mkdir(exist_ok=True)
    # Deliberately biased transmitter: I = 4.12 + 1.584 * P + small noise.
    training = np.array([0, 2.5, 5, 7.5, 10])
    train_current = np.array([4.12, 8.08, 12.04, 16.0, 19.96])
    pd.DataFrame({"reference_bar_g":training,"measured_ma":train_current}).to_csv(data/"calibration_points.csv",index=False)
    # Independent fictional check points are never used to fit the curve.
    checks = np.array([1, 4, 6, 9])
    check_current = 4.12 + 1.584*checks + np.array([.01,-.02,.01,-.015])
    pd.DataFrame({"reference_bar_g":checks,"measured_ma":np.round(check_current,3)}).to_csv(data/"verification_points.csv",index=False)
    rng=np.random.default_rng(23)
    sec = np.arange(60)
    pressure = 2 + 5.5*sec/59 + .25*np.sin(sec/5)
    currents = 4.12 + 1.584*pressure + rng.normal(0,.025,len(sec))
    base=datetime(2026,12,17,11,15)
    lines=[]
    for i, current in enumerate(currents):
        timestamp=(base+timedelta(seconds=i)).isoformat(timespec="seconds")
        row=f"{timestamp},PT-201,{current:.3f}"
        if i==8: row=f"{timestamp},PT-201,"
        if i==16: row=f"{timestamp},PT-201,3.500"
        if i==24: row=f"{timestamp},PT-201,21.200"
        if i==32: row=f"{timestamp},PT-201,not_numeric"
        if i==40: row=f"{timestamp},FT-201,12.000"
        if i==48: row=f"{timestamp},PT-201"
        lines.append(row)
    (data/"simulated_serial_frames.txt").write_text("\n".join(lines)+"\n",encoding="utf-8")
    return data

if __name__=="__main__":
    print("Generated fictional data:",generate())
