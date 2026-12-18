"""Classroom replay of simulated instrumentation data. Not a plant alarm or control system."""
from pathlib import Path
from datetime import datetime, timezone, timedelta
from collections import deque
import csv, json, math, argparse
import numpy as np
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parent
BLUE="#315B7C"; AMBER="#F2A900"; DARK="#18232E"; RED="#C54F40"; GREEN="#287B50"; MUTE="#8597A6"
# Synthetic PT-201 correction inherited from the Pressure Acquisition classroom fit.
M=0.631313; B=-2.601010
FIELDS=["timestamp_utc","pressure_current_mA","temperature_c"]
LOG_FIELDS=FIELDS+["pressure_bar_g","pressure_smooth_bar_g","temperature_smooth_c","pressure_quality","temperature_quality","pressure_alarm","temperature_alarm"]
EVENT_FIELDS=["timestamp_utc","channel","event","value","units"]
CONFIG={"pressure":(7.5,7.2,"bar gauge"),"temperature":(70.0,68.0,"°C")}
ENTER_CLEAR_SAMPLES=3

def generate(root=ROOT):
    """Create reproducible, one-second sampled synthetic input; two deliberate bad readings."""
    root=Path(root); (root/"data").mkdir(parents=True,exist_ok=True)
    start=datetime(2026,12,17,10,0,tzinfo=timezone.utc)
    rng=np.random.default_rng(17)
    t=np.arange(120)
    p=np.interp(t,[0,25,40,56,68,80,119],[5.8,6.8,8.1,8.2,7.0,6.8,6.4])+rng.normal(0,0.035,len(t))
    temp=np.interp(t,[0,35,52,66,80,96,119],[61,65,68,73,73.5,66,64])+rng.normal(0,0.09,len(t))
    path=root/"data"/"sensor_replay.csv"
    with path.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=FIELDS);w.writeheader()
        for i in t:
            w.writerow({"timestamp_utc":(start+timedelta(seconds=int(i))).isoformat(),
                        "pressure_current_mA":"22.5" if i==75 else f"{(p[i]-B)/M:.6f}",
                        "temperature_c":"" if i==90 else f"{temp[i]:.6f}"})
    return path

def numeric(text,lo,hi):
    try: x=float(text)
    except (TypeError,ValueError): return None
    return x if math.isfinite(x) and lo<=x<=hi else None

class Channel:
    """A held two-state alarm with valid-consecutive persistence and separate quality events."""
    def __init__(self,name,high,clear,units):
        self.name=name; self.high=high; self.clear=clear; self.units=units
        self.alarm="NORMAL"; self.streak=0; self.quality="GOOD"; self.history=deque(maxlen=5)
    def update(self,ts,value):
        quality="GOOD" if value is not None else "INVALID"
        events=[]
        def emit(kind):
            events.append(dict(timestamp_utc=ts,channel=self.name,event=kind,
                               value="" if value is None else f"{value:.6f}",units=self.units))
        if quality!=self.quality:
            emit("DATA_INVALID" if quality=="INVALID" else "DATA_RECOVERED")
        self.quality=quality
        if value is None:
            self.history.clear(); self.streak=0
            return None,quality,self.alarm,events
        self.history.append(value)
        self.streak=self.streak+1 if (value>=self.high if self.alarm=="NORMAL" else value<=self.clear) else 0
        if self.streak>=ENTER_CLEAR_SAMPLES:
            self.alarm="HIGH" if self.alarm=="NORMAL" else "NORMAL"
            emit("HIGH_ENTER" if self.alarm=="HIGH" else "HIGH_CLEAR"); self.streak=0
        smooth=float(np.mean(self.history)) if len(self.history)==self.history.maxlen else None
        return smooth,quality,self.alarm,events

def replay(rows):
    """Validate timestamps and process independently; missing/gap resets require handling, so fail fast."""
    pchan=Channel("pressure",*CONFIG["pressure"])
    tchan=Channel("temperature",*CONFIG["temperature"])
    previous=None
    for row in rows:
        ts=datetime.fromisoformat(row["timestamp_utc"])
        if ts.tzinfo is None: raise ValueError("Timestamps must be timezone-aware")
        if previous is not None and (ts-previous).total_seconds()!=1:
            raise ValueError("Expected complete 1-second replay cadence")
        previous=ts
        current=numeric(row["pressure_current_mA"],4,20)
        pressure=None if current is None else M*current+B
        temp=numeric(row["temperature_c"],0,100)
        ps,pq,pa,pe=pchan.update(row["timestamp_utc"],pressure)
        vs,vq,va,ve=tchan.update(row["timestamp_utc"],temp)
        log={**row,"pressure_bar_g":pressure,"pressure_smooth_bar_g":ps,"temperature_smooth_c":vs,
             "pressure_quality":pq,"temperature_quality":vq,"pressure_alarm":pa,"temperature_alarm":va}
        yield log,pe+ve

def arrays(records,field,quality=None):
    return np.array([float(r[field]) if r[field] not in ("",None) and (quality is None or r[quality]=="GOOD") else np.nan for r in records])

def plots(records,events,root):
    t=np.arange(len(records)); colors=[BLUE,AMBER]
    p=arrays(records,"pressure_bar_g","pressure_quality")
    temp=arrays(records,"temperature_c","temperature_quality")
    fig,axes=plt.subplots(2,1,figsize=(12,6.8),sharex=True,layout="constrained")
    for ax,raw,smooth,channel,unit in zip(axes,[p,temp],[arrays(records,"pressure_smooth_bar_g"),arrays(records,"temperature_smooth_c")],["pressure","temperature"],["bar gauge","°C"]):
        h,c,_=CONFIG[channel]
        ax.plot(t,raw,color=MUTE,lw=1,label="Validated reading")
        ax.plot(t,smooth,color=BLUE,lw=2,label="5-sample trailing mean (display)")
        ax.axhline(h,color=RED,ls="--",label="High threshold")
        ax.axhline(c,color=AMBER,ls=":",label="Clear threshold")
        for ev in events:
            if ev["channel"]==channel and ev["event"]=="HIGH_ENTER":
                i=next(j for j,r in enumerate(records) if r["timestamp_utc"]==ev["timestamp_utc"])
                ax.scatter(i,raw[i],color=RED,s=45,marker="^",zorder=5)
                ax.annotate("HIGH enters",(i,raw[i]),xytext=(i+3,raw[i]+.1),fontsize=9,color=RED)
            if ev["channel"]==channel and ev["event"]=="HIGH_CLEAR":
                i=next(j for j,r in enumerate(records) if r["timestamp_utc"]==ev["timestamp_utc"])
                ax.scatter(i,raw[i],color=GREEN,s=42,marker="v",zorder=5)
                ax.annotate("HIGH clears",(i,raw[i]),xytext=(i+3,raw[i]-.15),fontsize=9,color=GREEN)
        ax.set_ylabel(unit);ax.set_title(channel.capitalize()+" — separate engineering units",loc="left",weight="bold")
        ax.grid(alpha=.23);ax.legend(ncol=2,loc="upper left",fontsize=9)
    axes[-1].set_xlabel("Replay elapsed time (s)")
    fig.savefig(root/"outputs"/"multi_parameter_trends.png",dpi=175,facecolor="white");plt.close(fig)
    # Status history: held alarm state and quality are independent.
    fig,ax=plt.subplots(figsize=(12,4.4),layout="constrained")
    for j,ch in enumerate(("pressure","temperature")):
        states=np.array([r[ch+"_alarm"]=="HIGH" for r in records])
        invalid=np.array([r[ch+"_quality"]=="INVALID" for r in records])
        ax.scatter(t[~states&~invalid],np.full(sum(~states&~invalid),j),s=22,color=GREEN,marker="s",label="NORMAL" if j==0 else None)
        ax.scatter(t[states&~invalid],np.full(sum(states&~invalid),j),s=22,color=RED,marker="s",label="HIGH" if j==0 else None)
        ax.scatter(t[invalid],np.full(sum(invalid),j),s=65,color=AMBER,marker="x",label="INVALID (state held)" if j==0 else None)
    ax.set(yticks=[0,1],yticklabels=["PT-201 pressure","TT-101 temperature"],ylim=(-.6,1.6),xlabel="Replay elapsed time (s)",xlim=(-2,len(records)+1))
    ax.set_title("Alarm and data-quality history",loc="left",weight="bold");ax.legend(loc="upper center",ncol=3)
    ax.grid(axis="x",alpha=.25)
    fig.savefig(root/"outputs"/"alarm_timeline.png",dpi=175,facecolor="white");plt.close(fig)

class LivePlot:
    """Update a rolling window using the same replay generator as the offline report."""
    def __init__(self,delay):
        self.delay=delay;plt.ion()
        self.fig,self.axes=plt.subplots(2,1,figsize=(11,7),sharex=True,layout="constrained")
    def update(self,records):
        t=np.arange(max(0,len(records)-30),len(records)); recent=records[-30:]
        self.fig.suptitle("Simulated replay | "+recent[-1]["timestamp_utc"],color=DARK,fontsize=12)
        for ax,ch,key,unit in zip(self.axes,["pressure","temperature"],["pressure_bar_g","temperature_c"],["bar gauge","°C"]):
            ax.clear()
            raw=arrays(recent,key,ch+"_quality"); smooth=arrays(recent,{"pressure":"pressure_smooth_bar_g","temperature":"temperature_smooth_c"}[ch])
            ax.plot(t,raw,color=MUTE,label="Validated raw"); ax.plot(t,smooth,color=BLUE,label="Trailing mean")
            h,c,_=CONFIG[ch];ax.axhline(h,color=RED,ls="--");ax.axhline(c,color=AMBER,ls=":")
            r=recent[-1]; status=r[ch+"_alarm"] if r[ch+"_quality"]=="GOOD" else "UNKNOWN — held "+r[ch+"_alarm"]
            ax.set_title(ch.capitalize()+" | "+status,loc="left",color=RED if status=="HIGH" else (AMBER if status.startswith("UNKNOWN") else DARK))
            ax.set_ylabel(unit); ax.grid(alpha=.2); ax.legend(loc="upper left")
        self.axes[-1].set_xlabel("Replay elapsed time (s)");self.fig.canvas.draw_idle();plt.pause(self.delay)
    def close(self):
        plt.ioff();plt.show()

def run(root=ROOT,live=False,delay=0.15):
    root=Path(root);(root/"outputs").mkdir(parents=True,exist_ok=True)
    rows=generate(root)
    records=[];events=[]; viewer=LivePlot(delay) if live else None
    with rows.open(encoding="utf-8") as f, (root/"outputs"/"measurement_log.csv").open("w",newline="",encoding="utf-8") as logf, (root/"outputs"/"alarm_events.csv").open("w",newline="",encoding="utf-8") as eventf:
        lw=csv.DictWriter(logf,fieldnames=LOG_FIELDS); ew=csv.DictWriter(eventf,fieldnames=EVENT_FIELDS)
        lw.writeheader();ew.writeheader()
        for log,new in replay(csv.DictReader(f)):
            lw.writerow(log);ew.writerows(new);logf.flush();eventf.flush()
            records.append(log);events.extend(new)
            if viewer: viewer.update(records)
    summary={"records":len(records),"pressure_invalid":sum(r["pressure_quality"]=="INVALID" for r in records),"temperature_invalid":sum(r["temperature_quality"]=="INVALID" for r in records),"high_enter":sum(e["event"]=="HIGH_ENTER" for e in events),"high_clear":sum(e["event"]=="HIGH_CLEAR" for e in events),"data_invalid":sum(e["event"]=="DATA_INVALID" for e in events),"data_recovered":sum(e["event"]=="DATA_RECOVERED" for e in events),"event_count":len(events)}
    (root/"outputs"/"summary.json").write_text(json.dumps(summary,indent=2))
    plots(records,events,root)
    if viewer: viewer.close()
    return summary
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--live",action="store_true");p.add_argument("--delay",type=float,default=.15,help="Wall-clock replay pause in seconds, not source sampling interval.")
    args=p.parse_args()
    if args.delay<=0:p.error("--delay must be positive")
    print(json.dumps(run(live=args.live,delay=args.delay),indent=2))
