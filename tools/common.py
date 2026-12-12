"""Shared helpers for the cross-platform tool scripts (build.py, test.py, run.py, ...).

The scripts take short preset names (debug, release, dist, and on Linux also clang-debug,
clang-release, asan, v3) and map them to CMakePresets.json's names for the system they run on:
"release" is "release" on Windows and "linux-release" on Linux. On Windows run them from a
Visual Studio developer prompt (cl.exe on PATH), or use the .ps1 scripts, which set that up.
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WINDOWS = sys.platform == "win32"

# short name -> CMakePresets.json name
PRESETS = (
    {"debug": "debug", "release": "release", "dist": "dist"}
    if WINDOWS
    else {
        "debug": "linux-debug",
        "release": "linux-release",
        "dist": "linux-dist",
        "clang-debug": "linux-clang-debug",
        "clang-release": "linux-clang-release",
        "asan": "linux-asan",
        "v3": "linux-v3",
    }
)


def preset_name(short: str) -> str:
    if short in PRESETS.values():
        return short
    if short not in PRESETS:
        sys.exit(f"unknown preset {short!r}: one of {', '.join(PRESETS)}")
    return PRESETS[short]


def build_dir(short: str) -> Path:
    return ROOT / "build" / preset_name(short)


def exe_path(short: str, name: str = "screamer") -> Path:
    return build_dir(short) / "bin" / (name + (".exe" if WINDOWS else ""))


def check_tools() -> None:
    missing = [t for t in ("cmake", "ctest", "ninja") if not shutil.which(t)]
    if WINDOWS and not shutil.which("cl"):
        missing.append("cl (run from a Visual Studio developer prompt, or use the .ps1 scripts)")
    if missing:
        sys.exit("not found: " + ", ".join(missing))


def run(cmd: list, **kw) -> int:
    """Runs a command in the repository root, echoing it; returns its exit code."""
    print("+", " ".join(str(c) for c in cmd), flush=True)
    return subprocess.call([str(c) for c in cmd], cwd=kw.pop("cwd", ROOT), **kw)


def build(short: str, clean: bool = False, target: str | None = None, data: str | None = None) -> None:
    """Configures (when needed, or when data is given) and builds; exits on failure."""
    check_tools()
    preset = preset_name(short)
    bdir = build_dir(short)
    if clean and bdir.exists():
        shutil.rmtree(bdir)
    if data or not (bdir / "build.ninja").exists():
        cfg = ["cmake", "--preset", preset]
        if data:
            cfg.append(f"-DSCREAMER_DATA_DIR={Path(data).resolve()}")
        if run(cfg):
            sys.exit("configure failed")
    cmd = ["cmake", "--build", "--preset", preset]
    if target:
        cmd += ["--target", target]
    if run(cmd):
        sys.exit("build failed")
    print(f"Built: {bdir / 'bin'}")


def env_with(**extra: str) -> dict:
    env = dict(os.environ)
    env.update(extra)
    return env
