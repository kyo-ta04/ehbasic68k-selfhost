#!/usr/bin/env python3
"""Run ASMX.BAS on the Musashi SIM: shaped EhBASIC input in slot 6,
EHBASIC.X out of slot 5.  Long run (order of 10^11 cycles); the
simulator prints progress, ASMX.BAS itself is mostly silent.

  python3 sim/run_asmx.py [maxcycles] [--image ehbasic.bin]
      [--input ehbasic-x68-send.txt] [--output EHBASIC.X]
      [--bas basic/ASMX.BAS]

--image is a user-supplied EhBASIC binary for the board memory map
(not shipped); --input is the shaped source text (SEIKEI-SIM.BAS
output, slot 6).  Defaults are relative to this repo layout.
"""
import argparse, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument("maxcycles", nargs="?", default="400000000000")
ap.add_argument("--image", default=str(HERE / "ehbasic.bin"),
                help="EhBASIC binary image (user-supplied)")
ap.add_argument("--input", default=str(HERE / "ehbasic-x68-send.txt"),
                help="shaped source text for slot 6")
ap.add_argument("--output", default=str(HERE / "EHBASIC.X"),
                help="slot 5 dump destination")
ap.add_argument("--bas", default=str(ROOT / "basic/ASMX.BAS"))
args = ap.parse_args()

for p, what in [(HERE / "emu", "simulator (build: make -C sim emu)"),
                (Path(args.image), "EhBASIC image (--image)"),
                (Path(args.input), "shaped input (--input)"),
                (Path(args.bas), "ASMX.BAS (--bas)")]:
    if not p.exists():
        sys.exit(f"missing {what}: {p}")

script = HERE / "asmx.script"
script.write_bytes(Path(args.bas).read_bytes() + b"\nRUN\n")
cmd = [str(HERE / "emu"), "--image", args.image,
       "--script", str(script), "--out", str(HERE / "asmx.out"),
       "--until", "\r\nASMX DONE",
       "--maxcycles", args.maxcycles,
       "--preload", f"6={args.input}",
       "--dump", f"5={args.output}"]
t0 = time.time()
r = subprocess.run(cmd, capture_output=True, text=True)
print("wall", round(time.time() - t0, 1), "rc", r.returncode)
print(r.stdout.strip()[-500:])
print(r.stderr.strip()[-500:])
sys.exit(r.returncode)
