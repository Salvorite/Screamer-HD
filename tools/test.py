#!/usr/bin/env python3
"""Build, then run the CTest suite. The exit code is non-zero if anything fails. As test.ps1.

  tools/test.py                        # everything
  tools/test.py --label render         # one label: unit, render, smoke, gpu, physics, gamedata
  tools/test.py --filter testpattern   # ctest -R regex
  tools/test.py --preset asan -j 8

Tests needing the original game skip themselves without it (configure with build.py --data).
The gpu tests need a display: a desktop session, or xvfb-run on a machine without one.
"""

import argparse
import sys

import common

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("--preset", default="debug", help="one of: " + ", ".join(common.PRESETS))
p.add_argument("--label", "-L", help="only tests with this label")
p.add_argument("--filter", "-R", help="only tests whose name matches this regex")
p.add_argument("--jobs", "-j", type=int, help="run this many tests at once")
p.add_argument("--no-build", action="store_true", help="test what is built")
a = p.parse_args()
if not a.no_build:
    common.build(a.preset)
cmd = ["ctest", "--preset", common.preset_name(a.preset)]
if a.label:
    cmd += ["-L", a.label]
if a.filter:
    cmd += ["-R", a.filter]
if a.jobs:
    cmd += ["-j", str(a.jobs)]
sys.exit(common.run(cmd))
