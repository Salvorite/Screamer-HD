#!/usr/bin/env python3
"""Times the drawing of a fixed headless race (--perf) and prints the best and the median of
several runs for each part of the loop. As render-bench.ps1. Several --exe values are run turn
by turn, so a busy moment of the PC hits all of them alike.

  tools/render-bench.py                                    # the release build
  tools/render-bench.py --exe artifacts/perf/base_bin/screamer build/linux-release/bin/screamer
  tools/render-bench.py --size 1600x1000 -- --threads 1    # arguments after -- go to every run
  tools/render-bench.py --hidden                           # on the graphics card
  tools/render-bench.py --exe a b --per-exe-args "--fill sse2" "--fill avx2"

Headless, the "texture upload" and "present" lines are SDL's software renderer, not the
graphics card of a real run; --hidden gives those.
"""

import argparse
import re
import subprocess
import sys
from pathlib import Path

import common

SECTIONS = ["3D geometry", "3D fill", "HUD/overlays", "texture upload", "present+vsync", "render3d", "frame"]
LABELS = {"render3d": "3D total (geometry + fill)", "frame": "whole frame", "present+vsync": "present (no vsync)"}


def pattern(section: str) -> re.Pattern:
    # the last report covers the frames since the one before; the whole-run line for render3d
    if section == "render3d":
        return re.compile(r"render3d: ([\d.]+) ms average")
    if section == "frame":
        return re.compile(r"frame ([\d.]+) ms average")
    return re.compile(re.escape(section) + r"\s+([\d.]+) ms/frame")


def main() -> int:
    argv = sys.argv[1:]
    extra = []
    if "--" in argv:
        i = argv.index("--")
        argv, extra = argv[:i], argv[i + 1:]
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--exe", nargs="+", help="programs to time (default: the release build's)")
    p.add_argument("--size", default="1600x1000")
    p.add_argument("--track", default="MAP1")
    p.add_argument("--frames", type=int, default=400)
    p.add_argument("--runs", type=int, default=5)
    p.add_argument("--hidden", action="store_true",
                   help="the real video driver and renderer (graphics card) on a window that is never shown")
    p.add_argument("--per-exe-args", nargs="+", default=[], metavar="ARGS",
                   help="one string of extra arguments per --exe (split at spaces), to compare options of one build")
    a = p.parse_args(argv)

    exes = [Path(e) if Path(e).is_absolute() else common.ROOT / e for e in a.exe] if a.exe else [common.exe_path("release")]
    for e in exes:
        if not e.exists():
            sys.exit(f"not found: {e}")
    results: dict = {}
    for _ in range(a.runs):
        for i, exe in enumerate(exes):
            cmd = [str(exe), "--hidden" if a.hidden else "--headless", "--mute", "--scene", "drive", "--track", a.track,
                   "--hold", "accel", "--frames", str(a.frames), "--render-size", a.size, "--perf", *extra]
            if i < len(a.per_exe_args) and a.per_exe_args[i]:
                cmd += a.per_exe_args[i].split()
            log = subprocess.run(cmd, cwd=common.ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                                 errors="replace").stdout
            for s in SECTIONS:
                vals = [float(m.group(1)) for m in pattern(s).finditer(log)]
                if vals:
                    results.setdefault((i, s), []).append(sum(vals) / len(vals))
    for i, exe in enumerate(exes):
        more = f" {a.per_exe_args[i]}" if i < len(a.per_exe_args) else ""
        print(f"{exe}{more}  ({a.size}, {a.track}, {a.frames} frames, {a.runs} runs; ms per frame: best / median)")
        for s in SECTIONS:
            v = sorted(results.get((i, s), []))
            if v:
                print(f"  {LABELS.get(s, s):<28} {v[0]:7.3f} / {v[(len(v) - 1) // 2]:7.3f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
