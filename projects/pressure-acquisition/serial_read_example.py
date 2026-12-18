"""Optional receive-only example; not required by the offline exercise.
Use only an instructor-approved low-voltage device already configured to emit
CSV frames. Never attach industrial current loops directly to a USB/serial port.
The example assumes the device emits newline-terminated UTF-8 messages at 9600 baud.
"""
from argparse import ArgumentParser
from pathlib import Path
import time

def main():
    p=ArgumentParser()
    p.add_argument("--port",required=True,help="Instructor-verified serial port")
    p.add_argument("--baud",type=int,default=9600)
    args=p.parse_args()
    try:
        import serial
    except ImportError:
        raise SystemExit("Optional dependency: python -m pip install pyserial")
    out=Path("outputs")/"optional_received_frames.txt";out.parent.mkdir(exist_ok=True)
    deadline=time.monotonic()+15
    count=0
    # Receive only. No commands are transmitted and no plant controls are changed.
    with serial.Serial(args.port,baudrate=args.baud,timeout=1) as link, out.open("w",encoding="utf-8") as f:
        while count<20 and time.monotonic()<deadline:
            data=link.read_until(b"\n",size=256)
            if data.endswith(b"\n"):
                line=data.decode("utf-8",errors="replace").strip()
                print(line);f.write(line+"\n");count+=1
    print(f"Captured {count} complete frames into {out}")

if __name__=="__main__":
    main()
