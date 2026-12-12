#!/usr/bin/env python3
"""Run the built game; every argument after the optional --preset goes to the game. As run.ps1.
It runs in the repository's root folder, so relative paths are from there.

  tools/run.py                                         # windowed
  tools/run.py --headless --frames 140 --screenshot artifacts/shot.png
  tools/run.py --preset release --fullscreen
"""

import subprocess
import sys

import common

args = sys.argv[1:]
preset = "debug"
if args[:1] == ["--preset"] and len(args) >= 2:
    preset, args = args[1], args[2:]
elif args[:1] in (["-h"], ["--help"]):
    sys.exit(print(__doc__.strip()) or 0)
exe = common.exe_path(preset)
if not exe.exists():
    sys.exit(f"Not built: run tools/build.py --preset {preset}")
try:
    sys.exit(subprocess.call([str(exe), *args], cwd=common.ROOT))
except KeyboardInterrupt:
    sys.exit(130)
