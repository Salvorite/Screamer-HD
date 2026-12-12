#!/usr/bin/env python3
"""Checks that a change to the renderer leaves every picture exactly as it was. As render-compare.ps1.

Runs a set of headless scenes (races on every track, odd sizes, the options that change how
pixels are filled, a replay, the intro demo, the menu) and saves frames from each; with
--against, compares them file by file with the frames of an earlier run.

  tools/render-compare.py --exe artifacts/perf/base_bin/screamer --out artifacts/perf/base   # before
  tools/render-compare.py --out artifacts/perf/new --against artifacts/perf/base               # after
  tools/render-compare.py --out artifacts/perf/t1 --against artifacts/perf/base -- --threads 1

Arguments after -- are added to every run. Needs the original game files (found as the game
finds them, or give -- --data DIR). Everything runs headless (no window). The frames are our
output from the game's data, so keep them under artifacts/ (git-ignored).
"""

import argparse
import hashlib
import re
import shutil
import subprocess
import sys
from pathlib import Path

import common


def scenes(replay: Path | None) -> dict:
    big = "1600x1000"
    s = {}
    for n in range(1, 7):
        s[f"race_map{n}"] = ["--scene", "drive", "--track", f"MAP{n}", "--hold", "accel", "--frames", "500",
                             "--render-size", big, "--capture-every", "20"]
    s["reversed_odd_size"] = ["--scene", "drive", "--track", "MAP2", "--reversed", "--hold", "accel,left", "--frames", "300",
                              "--render-size", "1283x801", "--capture-every", "15"]
    s["original_size"] = ["--scene", "drive", "--track", "MAP3", "--hold", "accel", "--frames", "300", "--capture-every", "10"]
    s["no_view_limit"] = ["--scene", "drive", "--track", "MAP4", "--hold", "accel", "--frames", "200", "--render-size", big,
                          "--view-distance", "0", "--capture-every", "20"]
    s["near_view_lod"] = ["--scene", "drive", "--track", "MAP5", "--hold", "accel", "--frames", "300", "--render-size", "801x500",
                          "--view-distance", "1", "--lod", "--capture-every", "15"]
    s["flat"] = ["--scene", "drive", "--track", "MAP6", "--hold", "accel", "--frames", "200", "--render-size", "640x400",
                 "--flat", "--capture-every", "20"]
    s["low_detail"] = ["--scene", "drive", "--track", "MAP1", "--detail", "low", "--hold", "accel", "--frames", "200",
                       "--render-size", "1001x626", "--capture-every", "20"]
    s["mirror_updown"] = ["--scene", "drive", "--track", "MAP1", "--hold", "accel,right", "--frames", "200",
                          "--render-size", "802x501", "--race-options", "0x30", "--capture-every", "20"]
    for v in (0, 1, 3):
        s[f"view{v}"] = ["--scene", "drive", "--track", "MAP2", "--view", str(v), "--hold", "accel", "--frames", "300",
                         "--render-size", "1283x802", "--capture-every", "25"]
    s["between_steps"] = ["--scene", "drive", "--track", "MAP1", "--hold", "accel", "--frames", "150", "--render-size", "803x502",
                          "--tween-test", "--capture-every", "10"]
    s["time_attack"] = ["--scene", "drive", "--track", "MAP3", "--game-mode", "4", "--hold", "accel", "--frames", "300",
                        "--render-size", "900x563", "--capture-every", "25"]
    s["cones"] = ["--scene", "drive", "--track", "MAP1", "--game-mode", "0x20", "--hold", "accel", "--frames", "400",
                  "--render-size", "900x563", "--capture-every", "25"]
    s["attract"] = ["--scene", "attract", "--frames", "700", "--render-size", "1283x801", "--capture-every", "35"]
    s["menu"] = ["--scene", "menu", "--frames", "260", "--menu-keys", "40:enter,80:enter,120:right,160:enter,200:enter",
                 "--capture-every", "20"]
    s["still_cars"] = ["--scene", "track", "--track", "MAP1", "--car", "AUTO00", "--car", "AUTO03,0,0,0,300,8000",
                       "--frames", "3", "--render-size", big, "--capture-every", "1"]
    if replay:
        s["replay"] = ["--replay", str(replay), "--track", "MAP1", "--frames", "5600", "--render-size", "1283x801",
                       "--capture-every", "100"]
    return s


def file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def from_root(path: str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else common.ROOT / p


def main() -> int:
    argv = sys.argv[1:]
    extra = []
    if "--" in argv:
        i = argv.index("--")
        argv, extra = argv[:i], argv[i + 1:]
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--exe", help="the program to run (default: the release build's)")
    p.add_argument("--out", required=True, help="folder for the frames (relative: to the repository's root)")
    p.add_argument("--against", help="compare with the frames of this earlier run")
    p.add_argument("--filter", help="only scenes whose name matches this regex")
    p.add_argument("--replay", help="the replay scene's .RPL (default: SCREAMER/REPLAYS/REPLAY01.RPL, if there)")
    a = p.parse_args(argv)

    exe = from_root(a.exe) if a.exe else common.exe_path("release")
    if not exe.exists():
        sys.exit(f"not found: {exe}")
    out = from_root(a.out)
    against = from_root(a.against) if a.against else None
    replay = from_root(a.replay) if a.replay else common.ROOT / "SCREAMER" / "REPLAYS" / "REPLAY01.RPL"
    if not replay.exists():
        if a.replay:
            sys.exit(f"not found: {replay}")
        replay = None

    out.mkdir(parents=True, exist_ok=True)
    failed = 0
    for name, scene in scenes(replay).items():
        if a.filter and not re.search(a.filter, name):
            continue
        d = out / name
        if d.exists():
            shutil.rmtree(d)
        d.mkdir(parents=True)
        cmd = [str(exe), "--headless", "--mute", *scene, "--capture-dir", str(d), "--dump-fb", str(d / "last.png"), *extra]
        r = subprocess.run(cmd, cwd=common.ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
        # the state of the game at the end (must not depend on how the picture is drawn)
        state = [ln for ln in r.stdout.splitlines() if re.match(r"^(car:|frames=|replay:)", ln)]
        (d / "state.txt").write_text("".join(ln + "\n" for ln in state))
        count = len(list(d.glob("*.png")))
        if r.returncode != 0:
            print(f"FAIL  {name} (exit code {r.returncode})", flush=True)
            failed += 1
            continue
        if not against:
            print(f"saved {name} ({count} frames)", flush=True)
            continue
        ref = against / name
        if not ref.exists():
            print(f"FAIL  {name} (not in {against})", flush=True)
            failed += 1
            continue
        names = sorted({f.name for f in ref.iterdir() if f.is_file()} | {f.name for f in d.iterdir() if f.is_file()})
        diff = [f for f in names
                if not (ref / f).exists() or not (d / f).exists() or file_hash(ref / f) != file_hash(d / f)]
        if diff:
            print(f"FAIL  {name} differs: {', '.join(diff)}", flush=True)
            failed += 1
        else:
            print(f"same  {name} ({count} frames)", flush=True)
    if failed:
        print(f"{failed} scene(s) failed")
        return 1
    if against:
        print("all scenes identical")
    return 0


if __name__ == "__main__":
    sys.exit(main())
