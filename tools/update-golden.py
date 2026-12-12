#!/usr/bin/env python3
"""Make the render tests' golden images again from the current build. As update-golden.ps1.
Only when a rendering change is intentional: look at the new images (git diff shows them as
changed files) before committing them.
"""

import argparse
import sys

import common

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--preset", default="debug", help="one of: " + ", ".join(common.PRESETS))
a = p.parse_args()
common.build(a.preset)
sys.exit(common.run(["ctest", "--preset", common.preset_name(a.preset), "-L", "render"],
                    env=common.env_with(SCREAMER_UPDATE_GOLDEN="1")))
