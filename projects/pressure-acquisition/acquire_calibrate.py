"""Simulation-only acquisition, data quality checks, and calibration."""
from pathlib import Path
from datetime import datetime
import math
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parent

def nominal_scale(current_ma):
    """Classroom 4–20 mA maps linearly to 0–10 bar gauge."""
    return (current_ma - 4.0) * 10.0 / 16.0

def fit_calibration(points):
    """Fit reference pressure = slope * measured current + intercept."""
    x=points["measured_ma"].to_numpy()
    y=points["reference_bar_g"].to_numpy()
    if len(x)<2 or np.ptp(x)==0:
        raise ValueError("Calibration requires at least two distinct currents")
    m,b=np.polyfit(x,y,1)
    return float(m),float(b)

def parse_frame(raw):
    result={"raw_frame":raw.strip(),"timestamp":None,"sensor_id":None,
            "current_ma":float("nan"),"quality":"BAD_FORMAT"}
    fields=raw.strip().split(",")
    if len(fields)!=3: return result
    ts,tag,signal=fields
    result["sensor_id"]=tag
    try: result["timestamp"]=datetime.fromisoformat(ts)
    except ValueError: result["quality"]="BAD_TIMESTAMP";return result
    if tag!="PT-201": result["quality"]="WRONG_TAG";return result
    try: current=float(signal)
    except ValueError: result["quality"]="MISSING_SIGNAL" if not signal else "NON_NUMERIC";return result
    result["current_ma"]=current
    if not math.isfinite(current): result["quality"]="NON_FINITE";return result
    if not 4.0<=current<=20.0: result["quality"]="OUT_OF_RANGE";return result
    result["quality"]="GOOD"
    return result

def verify_calibration(points,m,b):
    v=points.copy()
    v["nominal_bar_g"]=nominal_scale(v.measured_ma)
    v["corrected_bar_g"]=m*v.measured_ma+b
    for mode in ["nominal","corrected"]:
        v[f"{mode}_error_bar"]=v[f"{mode}_bar_g"]-v.reference_bar_g
    return v

def run(data=ROOT/"data", output=ROOT/"outputs"):
    data,output=Path(data),Path(output);output.mkdir(parents=True,exist_ok=True)
    cal=pd.read_csv(data/"calibration_points.csv")
    check=pd.read_csv(data/"verification_points.csv")
    m,b=fit_calibration(cal)
    verification=verify_calibration(check,m,b)
    nominal_mae=verification.nominal_error_bar.abs().mean()
    calibrated_mae=verification.corrected_error_bar.abs().mean()
    first=[]
    for raw in (data/"simulated_serial_frames.txt").read_text(encoding="utf-8").splitlines():
        first.append(parse_frame(raw))
    df=pd.DataFrame(first)
    valid=df.quality.eq("GOOD")
    df["nominal_bar_g"]=nominal_scale(df.current_ma).where(valid)
    df["corrected_bar_g"]=(m*df.current_ma+b).where(valid)
    # Retain both the raw record and original current. Invalid points remain gaps.
    df["elapsed_s"]=np.arange(len(df)) # known fixed 1 s cadence of the simulated replay
    df.to_csv(output/"acquired_pressure.csv",index=False)
    verification.to_csv(output/"verification_report.csv",index=False)
    report=(f"FICTIONAL PT-201 TRAINING DATA\nFrames: {len(df)}\nGood: {int(valid.sum())}\n"
            f"Invalid: {int((~valid).sum())}\nCalibration slope: {m:.6f} bar/mA\n"
            f"Intercept: {b:.6f} bar gauge\nNominal check MAE: {nominal_mae:.5f} bar\n"
            f"Corrected check MAE: {calibrated_mae:.5f} bar\n"
            +df.quality.value_counts().to_string()+"\n")
    (output/"summary.txt").write_text(report,encoding="utf-8")
    fig,axs=plt.subplots(1,2,figsize=(12,4.7),facecolor="#F4F6F8")
    ax=axs[0]
    ax.plot([4,20],[0,10],color="#A7B2BE",linestyle="--",label="Nominal mapping")
    x=np.linspace(cal.measured_ma.min(),cal.measured_ma.max(),100)
    ax.plot(x,m*x+b,color="#315B7C",lw=2,label="Fitted calibration")
    ax.scatter(cal.measured_ma,cal.reference_bar_g,color="#F2A900",zorder=4,label="Calibration points")
    ax.set(title="Calibration relationship",xlabel="Measured current (mA)",ylabel="Reference pressure (bar gauge)")
    ax.legend(frameon=False,fontsize=8);ax.grid(alpha=.2)
    ax=axs[1]
    ax.plot(df.elapsed_s,df.nominal_bar_g,color="#A7B2BE",linestyle="--",label="Nominal")
    ax.plot(df.elapsed_s,df.corrected_bar_g,color="#315B7C",lw=2,label="Corrected")
    ax.set(title="Acquired pressure (valid frames)",xlabel="Elapsed time (s)",ylabel="Pressure (bar gauge)")
    ax.legend(frameon=False,fontsize=8);ax.grid(alpha=.2)
    fig.tight_layout();fig.savefig(output/"pressure_calibration_and_trend.png",dpi=180);plt.close(fig)
    # Separate MAE chart for verification data, not fitted training residuals.
    fig,ax=plt.subplots(figsize=(7,4),facecolor="#F4F6F8")
    bars=ax.bar(["Nominal","Corrected"],[nominal_mae,calibrated_mae],color=["#A7B2BE","#315B7C"],width=.55)
    ax.bar_label(bars,fmt="%.4f",padding=4)
    ax.set(title="Independent simulated verification points (n=4)",ylabel="Mean absolute error (bar)")
    ax.set_ylim(0,nominal_mae*1.3);ax.grid(axis="y",alpha=.2)
    fig.tight_layout();fig.savefig(output/"verification_mae.png",dpi=180);plt.close(fig)
    print(report)
    return df,verification,m,b

if __name__=="__main__":
    run()
