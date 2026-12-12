#!/usr/bin/env python3
"""Configure (if needed) and build. The same as build.ps1, on Linux and Windows.

  tools/build.py                      # debug build -> build/linux-debug/bin (Windows: build/debug/bin)
  tools/build.py --preset release
  tools/build.py --preset clang-release --clean
  tools/build.py --data ~/Games/Screamer   # also (re)configure with that game folder for the tests

On Windows run it from a Visual Studio developer prompt, or use build.ps1, which sets one up.
"""

import argparse

import common

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("--preset", default="debug", help="one of: " + ", ".join(common.PRESETS))
p.add_argument("--clean", action="store_true", help="delete the build folder first")
p.add_argument("--target", help="build only this target (e.g. screamer, unit_tests)")
p.add_argument("--data", help="the original game's folder, for the tests that need it (SCREAMER_DATA_DIR)")
a = p.parse_args()
common.build(a.preset, clean=a.clean, target=a.target, data=a.data)
