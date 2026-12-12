#!/usr/bin/env python3
"""Build the Linux release package: artifacts/appimage/ScreamerHD-<version>-x86_64.AppImage.

  tools/appimage.py                         # build, test, check, pack
  xvfb-run -a tools/appimage.py             # the same on a machine without a display (gpu tests)
  tools/appimage.py --appdir-only           # stop at artifacts/appimage/AppDir (no appimagetool)
  tools/appimage.py --appimagetool ~/bin/appimagetool-x86_64.AppImage --runtime-file runtime-x86_64

As package.ps1 on Windows: builds the "dist" preset (linux-dist: SDL3 built from the pinned
release and shipped, the C++ runtime linked in, no build machine's paths compiled in), runs the
tests on exactly those binaries (the game's files from SCREAMER/ when they are there), installs
them into an AppDir and checks it before packing:

  - it holds only the files we put there: the programs, their libraries, the desktop file, icons,
    AppStream data, README and licences. Never the original game's files, and never a player's
    (settings, controls, replays, ghosts, track edits, textures): those live in the user's own
    folders, and a package starts from the program's defaults;
  - no binary needs a library the AppImage does not bring, other than the C library and OpenGL,
    nor a newer glibc than --max-glibc;
  - no file has the build machine's source or home folder in it.

appimagetool (--appimagetool or on PATH; https://github.com/AppImage/appimagetool) packs it. Build
releases on an old distribution (CI: Ubuntu 22.04), so that they run on all newer ones.
"""

import argparse
import hashlib
import os
import re
import shutil
import stat
import subprocess
import sys
from pathlib import Path

import common

ROOT = common.ROOT
APP_ID = "io.github.adelpha.ScreamerHD"

# Libraries the system must have; everything else comes in the AppImage.
SYSTEM_LIBS = {
    "libc.so.6", "libm.so.6", "libdl.so.2", "libpthread.so.0", "librt.so.1", "ld-linux-x86-64.so.2",
    "libGL.so.1", "libOpenGL.so.0", "libGLX.so.0",
}
OUR_LIBS = {"libSDL3.so.0", "libopl3.so"}

# Every file the AppDir may hold (paths relative to it)
ALLOWED = [re.compile(p) for p in (
    r"AppRun", r"\.DirIcon", re.escape(APP_ID) + r"\.(desktop|png)",
    r"usr/bin/(screamer|texextract)",
    r"usr/lib(/x86_64-linux-gnu|64)?/screamer-hd/(libopl3\.so|libSDL3\.so\.0(\.[0-9.]+)?)",
    r"usr/share/applications/" + re.escape(APP_ID) + r"\.desktop",
    r"usr/share/metainfo/" + re.escape(APP_ID) + r"\.metainfo\.xml",
    r"usr/share/icons/hicolor/([0-9]+x[0-9]+/apps/" + re.escape(APP_ID) + r"\.png|scalable/apps/" + re.escape(APP_ID) + r"\.svg)",
    r"usr/share/doc/screamer-hd/README\.md",
    r"usr/share/doc/screamer-hd/LICENSES/(SDL3|Nuked-OPL3-fast|dr_libs|stb_vorbis|Ionicons)\.txt",
    r"usr/share/doc/screamer-hd/third_party/Nuked-OPL3-fast/(opl3\.c|opl3\.h|LICENSE|README\.txt)",
)]
# What a player's or the game's files are called: named in the error if one ever turns up
PERSONAL = re.compile(r"(?i)(choice\.dat|controls\.(ini|cfg)|gamedir\.txt|suns\.txt|tints\.txt|\.rpl$|\.atk$|"
                      r"map[0-9]+[hl]?(_pure)?\.txt|(^|/)(textures|textures_original|tracks|replays|screamer|gfx|data|config|music)(/|$)|"
                      r"\.(dat|cue|bin|gog)$)")


def fail(msg: str) -> None:
    sys.exit(f"appimage: {msg}")


def version() -> str:
    m = re.search(r"project\(ScreamerHD VERSION ([0-9.]+)", (ROOT / "CMakeLists.txt").read_text())
    if not m:
        fail("version not found in CMakeLists.txt")
    return re.sub(r"\.0$", "", m.group(1))  # 1.1.0 -> 1.1


def readelf(args: list, path: Path) -> str:
    return subprocess.run(["readelf", *args, str(path)], check=True, capture_output=True, text=True).stdout


def is_elf(path: Path) -> bool:
    with open(path, "rb") as f:
        return f.read(4) == b"\x7fELF"


def check_files(appdir: Path) -> list:
    files = sorted(p.relative_to(appdir).as_posix() for p in appdir.rglob("*") if not p.is_dir())
    unexpected = [f for f in files if not any(a.fullmatch(f) for a in ALLOWED)]
    if unexpected:
        personal = [f for f in unexpected if PERSONAL.search(f)]
        if personal:
            print("appimage: a player's or the game's files must never be packaged:\n  " + "\n  ".join(personal))
        fail("files that do not belong in the package:\n  " + "\n  ".join(unexpected))
    for need in ("AppRun", "usr/bin/screamer", "usr/bin/texextract", f"usr/share/applications/{APP_ID}.desktop"):
        if need not in files:
            fail(f"{need} is missing")
    if not any(f.endswith("/libopl3.so") for f in files):
        fail("libopl3.so is missing")
    if not any("/libSDL3.so.0" in f for f in files):
        fail("libSDL3.so.0 is missing (the dist preset builds it: SCREAMER_SYSTEM_SDL3=OFF)")
    return files


def check_binaries(appdir: Path, files: list, max_glibc: str | None) -> None:
    newest = (0, 0)
    for f in files:
        path = appdir / f
        if path.is_symlink() or not is_elf(path):
            continue
        dyn = readelf(["-d"], path)
        needed = set(re.findall(r"\(NEEDED\)\s+Shared library: \[([^\]]+)\]", dyn))
        foreign = needed - SYSTEM_LIBS - OUR_LIBS
        if foreign:
            fail(f"{f} needs {', '.join(sorted(foreign))}, which the AppImage does not bring")
        if f.startswith("usr/bin/"):
            runpath = re.search(r"\((?:RUNPATH|RPATH)\)\s+Library r(?:un)?path: \[([^\]]+)\]", dyn)
            if not runpath or not runpath.group(1).startswith("$ORIGIN/"):
                fail(f"{f}: its libraries are not found beside it (RUNPATH {runpath.group(1) if runpath else 'none'})")
        versions = readelf(["-V"], path)
        if "GLIBCXX_" in versions or "CXXABI_" in versions:
            fail(f"{f} needs the system's libstdc++ (the dist preset links it in)")
        for major, minor in re.findall(r"GLIBC_([0-9]+)\.([0-9]+)", versions):
            newest = max(newest, (int(major), int(minor)))
        print(f"  {f}: {', '.join(sorted(needed))}")
    print(f"  needs glibc {newest[0]}.{newest[1]} or newer")
    if max_glibc:
        limit = tuple(int(x) for x in max_glibc.split("."))
        if newest > limit:
            fail(f"needs glibc {newest[0]}.{newest[1]}, newer than --max-glibc {max_glibc}: build on an older system")


def check_no_build_paths(appdir: Path, files: list) -> None:
    secrets = {str(ROOT).encode(), str(Path.home()).encode()}
    secrets.discard(b"/")
    for f in files:
        path = appdir / f
        if path.is_symlink():
            continue
        data = path.read_bytes()
        for s in secrets:
            if s in data:
                fail(f"{f} has the build machine's path {s.decode()} in it")


def validate(appdir: Path) -> None:
    if shutil.which("desktop-file-validate"):
        if common.run(["desktop-file-validate", appdir / f"usr/share/applications/{APP_ID}.desktop"]):
            fail("the desktop file is not valid")
    else:
        print("  (desktop-file-validate not found: desktop file not checked)")
    if shutil.which("appstreamcli"):
        if common.run(["appstreamcli", "validate", "--no-net", appdir / f"usr/share/metainfo/{APP_ID}.metainfo.xml"]):
            fail("the AppStream data is not valid")
    else:
        print("  (appstreamcli not found: AppStream data not checked)")


def make_appdir(appdir: Path) -> None:
    if appdir.exists():
        shutil.rmtree(appdir)
    appdir.mkdir(parents=True)
    bdir = common.build_dir("dist")
    if common.run(["cmake", "--install", bdir, "--strip"], env=common.env_with(DESTDIR=str(appdir))):
        fail("cmake --install failed")
    apprun = appdir / "AppRun"
    shutil.copyfile(ROOT / "packaging/linux/AppRun", apprun)
    apprun.chmod(apprun.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    shutil.copyfile(appdir / f"usr/share/applications/{APP_ID}.desktop", appdir / f"{APP_ID}.desktop")
    shutil.copyfile(appdir / f"usr/share/icons/hicolor/256x256/apps/{APP_ID}.png", appdir / f"{APP_ID}.png")
    (appdir / ".DirIcon").symlink_to(f"{APP_ID}.png")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--clean", action="store_true", help="build from scratch")
    p.add_argument("--skip-tests", action="store_true", help="do not run the tests")
    p.add_argument("--appdir-only", action="store_true", help="make and check the AppDir, do not pack it")
    p.add_argument("--appimagetool", help="appimagetool to pack with (default: on PATH)")
    p.add_argument("--runtime-file", help="the AppImage runtime to use (default: appimagetool's own choice)")
    p.add_argument("--max-glibc", help="fail when a binary needs a newer glibc than this, e.g. 2.35")
    a = p.parse_args()
    if common.WINDOWS:
        fail("this makes the Linux package; on Windows use tools\\package.ps1")

    common.build("dist", clean=a.clean)
    if not a.skip_tests:
        env = dict(os.environ)
        if (ROOT / "SCREAMER").is_dir():
            env["SCREAMER_DATA"] = str(ROOT / "SCREAMER")  # (the package has no game path of its own)
        if common.run(["ctest", "--preset", common.preset_name("dist")], env=env):
            fail("tests failed")

    out = ROOT / "artifacts" / "appimage"
    appdir = out / "AppDir"
    make_appdir(appdir)
    print("Checking the AppDir:")
    files = check_files(appdir)
    check_binaries(appdir, files, a.max_glibc)
    check_no_build_paths(appdir, files)
    validate(appdir)
    print(f"  {len(files)} files, nothing else: no game data, no player's settings")
    if a.appdir_only:
        print(f"AppDir: {appdir}")
        return

    tool = a.appimagetool or shutil.which("appimagetool") or shutil.which("appimagetool-x86_64.AppImage")
    if not tool:
        fail(f"appimagetool not found (--appimagetool PATH, or put it on PATH); the AppDir is ready in {appdir}")
    image = out / f"ScreamerHD-{version()}-x86_64.AppImage"
    image.unlink(missing_ok=True)
    cmd = [tool]
    if a.runtime_file:
        cmd += ["--runtime-file", a.runtime_file]
    cmd += [appdir, image]
    # (APPIMAGE_EXTRACT_AND_RUN: appimagetool is an AppImage itself, and containers have no FUSE)
    if common.run(cmd, env=common.env_with(ARCH="x86_64", APPIMAGE_EXTRACT_AND_RUN="1")):
        fail("appimagetool failed")

    # The packed program starts and draws (headless: no window, no sound device, no saves)
    env = common.env_with(APPIMAGE_EXTRACT_AND_RUN="1")
    got = subprocess.run([image, "--version"], capture_output=True, text=True, env=env, cwd=out)
    if got.returncode or not got.stdout.startswith("screamer "):
        fail(f"the AppImage does not start: {got.stdout}{got.stderr}")
    run = subprocess.run([image, "--headless", "--scene", "testpattern", "--frames", "3"],
                         capture_output=True, text=True, env=env, cwd=out)
    if run.returncode or "frames=3" not in run.stdout + run.stderr:
        fail(f"the AppImage does not run headless: {run.stdout}{run.stderr}")
    digest = hashlib.sha256(image.read_bytes()).hexdigest()
    (out / (image.name + ".sha256")).write_text(f"{digest}  {image.name}\n")
    print(f"AppImage: {image} ({image.stat().st_size / 1e6:.1f} MB)\nsha256: {digest}")


if __name__ == "__main__":
    main()
