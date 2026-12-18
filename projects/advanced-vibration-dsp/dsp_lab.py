"""Synthetic vibration lab. Offline analysis only; not a machinery alarm system."""
from pathlib import Path
import csv
import json
import numpy as np
from scipy import signal
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
FS = 1000.0
SECONDS = 2.0
CUTOFF = 80.0
SEED = 42
BLUE, AMBER, DARK, MUTE, GREEN = "#315B7C", "#E49D00", "#18232E", "#8294A3", "#287B50"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.labelcolor": DARK,
                     "axes.titlecolor": DARK, "axes.spines.top": False, "axes.spines.right": False,
                     "grid.color": "#D8E0E7", "axes.grid": True, "axes.axisbelow": True})

def simulate(fs=FS, seconds=SECONDS, seed=SEED):
    """Acceleration in m/s²; three exact tones plus random noise."""
    t = np.arange(round(fs * seconds)) / fs
    useful = 0.8*np.sin(2*np.pi*30*t)
    component_120 = 0.30*np.sin(2*np.pi*120*t + 0.4)
    interference = 0.22*np.sin(2*np.pi*220*t + 0.2)
    noise = np.random.default_rng(seed).normal(0, 0.12, len(t))
    return t, useful, useful+component_120+interference+noise

def validate_time(t, x):
    if len(t) != len(x) or len(t)<64 or not np.isfinite(t).all() or not np.isfinite(x).all():
        raise ValueError("Need matching finite arrays with at least 64 samples")
    dt = np.diff(t)
    if not np.all(dt > 0) or not np.allclose(dt, dt[0], rtol=1e-5, atol=1e-10):
        raise ValueError("Expected a complete, uniformly sampled record")
    return 1.0/dt[0]

def moving_average(x, n=9):
    """Causal trailing average; first n-1 values lack a full window."""
    if not 1 <= n <= len(x):
        raise ValueError("Invalid window")
    out = np.full(len(x), np.nan)
    out[n-1:] = np.convolve(x, np.ones(n)/n, mode="valid")
    return out

def lowpass(x, fs, cutoff=CUTOFF, order=4):
    if not 0<cutoff<fs/2:
        raise ValueError("Cutoff must be strictly below Nyquist and positive")
    sos = signal.butter(order, cutoff, fs=fs, btype="lowpass", output="sos")
    return signal.sosfiltfilt(sos, x), sos

def spectrum(x, fs):
    """One-sided peak-amplitude estimate, Hann window, mean removed."""
    x = np.asarray(x, dtype=float)
    w = signal.windows.hann(len(x), sym=False)
    a = np.abs(np.fft.rfft((x-x.mean())*w))/w.sum()
    if len(x)%2 == 0:
        a[1:-1] *= 2
    else:
        a[1:] *= 2
    return np.fft.rfftfreq(len(x), 1/fs), a

def amplitude_at(f, a, target):
    return float(a[np.argmin(abs(f-target))])

def rmse(x, reference):
    return float(np.sqrt(np.mean((x-reference)**2)))

def generate(out=ROOT):
    (out/"data").mkdir(parents=True, exist_ok=True)
    t, ref, raw = simulate()
    np.savetxt(out/"data"/"vibration_1000hz.csv", np.column_stack((t,raw,ref)),
               delimiter=",", header="time_s,acceleration_raw_m_s2,reference_30hz_m_s2", comments="", fmt="%.9f")

def run(root=ROOT, cutoff=CUTOFF):
    root = Path(root)
    (root/"outputs").mkdir(parents=True, exist_ok=True)
    data = np.genfromtxt(root/"data"/"vibration_1000hz.csv", delimiter=",", names=True)
    t, x, ref = (data[n] for n in data.dtype.names)
    fs = validate_time(t, x)
    ma = moving_average(x, 9)
    y, sos = lowpass(x, fs, cutoff)
    f, a = spectrum(x, fs)
    _, b = spectrum(y, fs)
    # Exclude the first and last 0.1 s for RMSE to reduce endpoint bias.
    interior = (t>=0.1)&(t<1.9)
    result = {"sample_rate_hz":fs, "samples":len(x), "duration_s":len(x)/fs,
              "nyquist_hz":fs/2, "fft_bin_hz":fs/len(x), "cutoff_hz":cutoff,
              "raw_rmse_m_s2":rmse(x[interior],ref[interior]),
              "filtered_rmse_m_s2":rmse(y[interior],ref[interior]),
              "raw_30hz":amplitude_at(f,a,30), "filtered_30hz":amplitude_at(f,b,30),
              "raw_120hz":amplitude_at(f,a,120), "filtered_120hz":amplitude_at(f,b,120),
              "raw_220hz":amplitude_at(f,a,220), "filtered_220hz":amplitude_at(f,b,220)}
    (root/"outputs"/"metrics.json").write_text(json.dumps(result,indent=2))
    np.savetxt(root/"outputs"/"filtered_signal.csv",np.column_stack((t,x,ma,y,ref)),delimiter=",",
               header="time_s,raw_m_s2,moving_avg_m_s2,lowpass_m_s2,reference_m_s2",comments="",fmt="%.9f")
    np.savetxt(root/"outputs"/"spectrum.csv",np.column_stack((f,a,b)),delimiter=",",
               header="frequency_hz,raw_peak_m_s2,filtered_peak_m_s2",comments="",fmt="%.9f")
    # Time-domain comparison over 200 ms; preserve raw data in CSV.
    fig,ax=plt.subplots(2,1,figsize=(12,5.8),sharex=True,layout="constrained")
    view=t<0.2
    ax[0].plot(t[view],x[view],color=MUTE,lw=1.2,label="Raw acceleration")
    ax[0].plot(t[view],ref[view], color=DARK,lw=2,label="30 Hz reference")
    ax[0].set_title("Raw signal and target component",loc="left",fontweight="bold")
    ax[1].plot(t[view],ref[view],color=DARK,lw=1.7,ls="--",label="30 Hz reference")
    ax[1].plot(t[view],ma[view],color=AMBER,lw=1.7,label="Trailing mean (9 samples)")
    ax[1].plot(t[view],y[view],color=BLUE,lw=2,label=f"Offline low-pass ({cutoff:g} Hz)")
    ax[1].set_title("Compare smoothing, lag and waveform preservation",loc="left",fontweight="bold")
    for aa in ax:
        aa.set_ylabel("Acceleration (m/s²)")
        aa.legend(loc="upper right",ncol=2,fontsize=9)
    ax[1].set_xlabel("Time (s)")
    fig.savefig(root/"outputs"/"filter_comparison.png",dpi=175,facecolor="white")
    plt.close(fig)
    fig,ax=plt.subplots(figsize=(12,5.8),layout="constrained")
    ax.plot(f,a,color=MUTE,lw=1.3,label="Raw")
    ax.plot(f,b,color=BLUE,lw=2,label=f"Offline low-pass ({cutoff:g} Hz)")
    ax.axvline(cutoff,ls="--",color=AMBER,lw=1.5,label="Cutoff")
    for target in (30,120,220):
        amp=amplitude_at(f,a,target)
        ax.annotate(f"{target} Hz",xy=(target,amp),xytext=(target+13,amp+0.045),
                    color=DARK,arrowprops={"arrowstyle":"-","color":DARK},fontweight="bold")
    ax.set(xlim=(0,300),ylim=(0,max(a)*1.22),xlabel="Frequency (Hz)",ylabel="Peak amplitude (m/s²)")
    ax.set_title("One-sided FFT amplitude spectrum",loc="left",fontweight="bold")
    ax.legend(loc="upper right")
    fig.savefig(root/"outputs"/"fft_spectrum.png",dpi=175,facecolor="white")
    plt.close(fig)
    fig,ax=plt.subplots(figsize=(12,5),layout="constrained")
    dense=np.arange(0,0.101,0.00005)
    sample=np.arange(0,0.101,0.01)
    ax.plot(dense,np.cos(2*np.pi*70*dense),color=MUTE,lw=1.4,label="True 70 Hz wave")
    ax.plot(dense,np.cos(2*np.pi*30*dense),color=BLUE,lw=1.9,ls="--",label="Apparent 30 Hz wave")
    ax.scatter(sample,np.cos(2*np.pi*70*sample),color=AMBER,s=37,zorder=4,label="Samples at 100 Hz")
    ax.set(xlabel="Time (s)",ylabel="Normalized amplitude",ylim=(-1.25,1.25))
    ax.set_title("Aliasing: 70 Hz and 30 Hz produce identical 100 Hz samples",loc="left",fontweight="bold")
    ax.legend(loc="upper right")
    fig.savefig(root/"outputs"/"aliasing_demo.png",dpi=175,facecolor="white")
    plt.close(fig)
    return result

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cutoff",type=float,default=CUTOFF)
    args=p.parse_args()
    generate()
    print(json.dumps(run(cutoff=args.cutoff),indent=2))
