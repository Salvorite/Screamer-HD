# Screamer HD for Linux

A native Linux version of [Screamer HD](https://github.com/adelpha/Screamer-HD), the rebuild of
**Screamer**, the 1995 DOS arcade racer by Graffiti / Virgin Interactive, from a full reverse
engineering of the original program. It runs the original game's data at any resolution, in
widescreen, with gamepads and modern sound, on Wayland or X11, and drives exactly like the
original. Car physics, collisions, CPU cars and input timing are reproduced bit for bit, so the
original's replay files play back identically, and races, replays, pictures and sound come out
the same as with the Windows version of Screamer HD.

> **No game data is included.** You need your own copy of Screamer (the DOS CD, or the GOG
> or Steam release). This is an unofficial fan project, not affiliated with or endorsed by the
> owners of Screamer. No licence is granted; see the [disclaimer](#disclaimer).

Version **1.1** · Linux on 64-bit x86 (x86-64) · one AppImage for every distribution · Wayland and X11 · built on [SDL3](https://libsdl.org)

**[Download the AppImage](https://github.com/Salvorite/Screamer-HD/releases/latest)**

# Screenshots
<p align="center">
<img src="screenshots/screamer_20261127_162319.png" alt="Screenshot1" width="300"> <img src="screenshots/screamer_20261127_162531.png" alt="Screenshot2" width="300"> <img src="screenshots/screamer_20261127_162611.png" alt="Screenshot3" width="300">
<img src="screenshots/screamer_20261127_162751.png" alt="Screenshot4" width="300"> <img src="screenshots/screamer_20261127_162822.png" alt="Screenshot5" width="300"> <img src="screenshots/screamer_20261127_162955.png" alt="Screenshot6" width="300">
</p>

---

## Contents

- [Features](#features)
- [System requirements](#system-requirements)
- [Installing](#installing)
- [Default controls](#default-controls)
- [The game](#the-game)
- [Systems in detail](#systems-in-detail)
  - [Simulation and timing](#simulation-and-timing)
  - [Renderer](#renderer)
  - [Display, resolution and widescreen](#display-resolution-and-widescreen)
  - [Sound and music](#sound-and-music)
  - [Controls and controllers](#controls-and-controllers)
  - [Replays, ghosts and records](#replays-ghosts-and-records)
  - [Menus and options](#menus-and-options)
  - [Saved files](#saved-files)
- [Command-line switches](#command-line-switches)
- [Untested and known limitations](#untested-and-known-limitations)
- [Troubleshooting](#troubleshooting)
- [Building from source](#building-from-source)
- [FAQ](#faq)
- [Disclaimer](#disclaimer)
- [Credits and third-party licences](#credits-and-third-party-licences)

---

## Features

- **The whole game**: every track forwards and reversed (12), all cars including the secret
  one, single races, the championship with its four leagues and unlocks, Time Attack with
  ghosts, Cone Carnage and Slalom, the intro demo, records, replays, the cheats, the P
  "car stereo" panel and the announcer.
- **Identical driving**: physics, collisions, CPU cars and the original's 100 Hz frame clock
  are reproduced bit for bit and checked against recordings of the DOS game. Original `.RPL`
  replays play back exactly, and a replay plays out the same on Linux and on Windows.
- **A native Linux program**: one AppImage that runs on any distribution from 2022 on, nothing to
  install. Wayland or X11, PipeWire, PulseAudio or ALSA, settings in `~/.local/share`, and it finds
  your copy of Screamer by itself in Steam libraries, Wine, Heroic, Lutris and Bottles prefixes
  and `~/Games`.
- **Any resolution**: from the original 320x200 up to 8K, or the window's own size, with the
  original's high-resolution (640x400) menus and HUD from 400 lines up.
- **Widescreen**: 16:10, 16:9, 21:9, 32:9 and anything in between. Races show more to the
  sides, the HUD keeps to the screen edges, and menus stay 4:3 with a blurred backdrop.
- **Smooth motion**: the game still runs at its original 50 steps a second, but pictures are
  drawn at your display's rate (60, 144, 240 Hz...), blended between steps.
- **Longer view distance**: 1x to 8x the original's draw distance, or no limit, fading out
  softly at the edge, so the designers' shortcuts and scenery show from far away.
- **Cleaner picture**: mipmapped textures (steady road lines in the distance), welded road
  joints, no cracks between road pieces, the sky follows the camera's roll, obstacles stand on
  the road, smooth turning at high resolutions. Each one can be switched back to the original
  look.
- **Two renderers**: a fast multi-core software renderer (SSE2 and AVX2 builds of its pixel
  filler), or the graphics card through OpenGL, with filtering, anti-aliasing, fog, replacement
  textures, reflections and shadows.
- **Sound**: the original's sound effects and announcer, CD music played straight from the CD
  image or from the CD's tracks ripped to MP3/FLAC/OGG/WAV, or the original's MIDI music through
  an emulated OPL3 (Sound Blaster 16) chip and a port of HMI's own MIDI driver. Separate volumes
  for announcer, engine, effects and music.
- **Controllers**: gamepads, wheels, pedals and joysticks, hot-plugging, rumble, analog or
  digital axes, and a rebinding screen for keyboard and controller. Your old `CONTROLS.CFG`
  keys are imported.
- **Fullscreen or windowed**, vsync, frame limiter, all switchable live from OPTIONS > VIDEO.
- **Screenshots** (F12) and a **photo mode** with a free camera (F8).

## System requirements

| | Minimum | Notes |
|---|---|---|
| OS | **64-bit x86 Linux** with glibc 2.35 or newer and a Wayland or X11 desktop | Ubuntu 22.04, Linux Mint 21, Debian 12, Fedora 36 and anything newer, Arch and its relatives. Made on CachyOS (Arch-based) with KDE Plasma on Wayland; see [untested](#untested-and-known-limitations) for what else has been tried. ARM (Raspberry Pi, Apple Silicon with Asahi, Snapdragon) is not supported: the renderer is written for x86's SSE2 and AVX2. |
| CPU | **Any x86-64 (64-bit) processor** | Every 64-bit x86 CPU has **SSE2**, which is all the game needs. |
| CPU extensions | **AVX2 optional** | With AVX2 (Intel Haswell / 2013 and later, AMD Excavator / Zen and later) the renderer's pixel filler processes 8 pixels at a time instead of 4, which makes high resolutions noticeably faster. The picture is exactly the same either way; AVX2 is detected at start-up. |
| Cores | 2 or more recommended | The 3D view is drawn on every CPU thread. The game logic itself is tiny. |
| Graphics | Any graphics driver with OpenGL or Vulkan (Mesa, or NVIDIA's) | With the software renderer (default) the CPU draws the 3D scene and the graphics card only scales and shows it. The hardware renderer and the OPENGL picture path need OpenGL 3.3. |
| Sound | PipeWire, PulseAudio or ALSA | Through SDL3, whichever your system runs. Optional (`--mute`). |
| Libraries | None to install | The AppImage brings SDL3 and the rest; OpenGL comes with every desktop. Starting an AppImage needs FUSE, which most distributions have (see [Troubleshooting](#troubleshooting) if not). To build from source: SDL 3.4 or newer, from your distribution or built with the game. |
| Disk | About 4 MB (the AppImage) | Plus your Screamer install, and its CD image or ripped music tracks if you want CD music. Building from source takes about 300 MB. |
| Game | **Your own copy of Screamer** | DOS CD (full install), GOG or Steam. |

As a rough guide, 1080p at 60+ fps works on any recent quad-core CPU; 4K at high refresh rates
wants a modern 6- to 8-core CPU with AVX2, or the hardware renderer. Lower the resolution or
view distance in OPTIONS > VIDEO if it does not keep up. The driving is unaffected either way,
because the game always steps at its own fixed rate.

## Installing

1. **Download the AppImage**, `ScreamerHD-1.1-x86_64.AppImage`, from the
   [releases page](https://github.com/Salvorite/Screamer-HD/releases/latest), and put it anywhere, for example in
   `~/Applications`. Make it executable: in the file manager, Properties > Permissions >
   "Allow executing file as program", or in a terminal:

   ```bash
   chmod +x ScreamerHD-1.1-x86_64.AppImage
   ```

   Each release lists the AppImage's SHA-256 checksum (also in the `.sha256` file beside it),
   which `sha256sum ScreamerHD-1.1-x86_64.AppImage` shows for the file you have. To make it
   yourself, see [Building from source](#building-from-source).
2. **Have your Screamer files somewhere.** The game looks for them by itself, so usually there is
   nothing to do. It takes the first folder holding the game's `GFX` and `DATA` folders, in this
   order:
   - the folder given with `--data DIR`, or in the environment variable `SCREAMER_DATA`;
   - in a build made from source: the `SCREAMER` folder in the source folder (or the folder given
     to CMake with `-DSCREAMER_DATA_DIR=`);
   - a `SCREAMER` folder beside the program (beside the `.AppImage` file), or the program's own
     folder (the AppImage put into the game's folder);
   - the folder you picked when the game last asked (kept in `~/.local/share/ScreamerHD/GAMEDIR.TXT`),
     or `~/.local/share/ScreamerHD/SCREAMER`;
   - **Steam**: every Steam library (native Steam, Flatpak and Snap), in `steamapps/common`;
   - **Wine prefixes** (`~/.wine`, Heroic, Lutris, Bottles, Faugus, any prefix in `~/Games`): their
     `C:\GOG Games`, GOG Galaxy's games folder, and `C:\`;
   - **games folders**: `~/Games/Heroic`, `~/Games` and `~/GOG Games`.

   In the last three, folders with "screamer" in their name (and the folders inside those) are
   looked at, so `~/Games/Screamer` or a GOG install made with Heroic, Lutris or Wine is found as it is.
   If nothing is found, the game asks for the folder with your desktop's folder picker and
   remembers it. File and folder names are matched without regard to case.

   The game's folder should look like this:

   ```
   Screamer/
     GFX/        <- from your Screamer install
     DATA/
     CONFIG/
     REPLAYS/    (optional: your old replays and records)
     SCREAM.cue  (optional: CD music, with SCREAM.bin)
     MUSIC/      (optional: CD music as MP3/FLAC/OGG/WAV files, see below)
     ...
   ```

   Where to find the files:
   - **DOS CD**: the folder you installed the game to (with DOSBox, the folder you mounted as
     `C:`). Do a full install so that `GFX` and `DATA` are on the hard disk. For CD music, also
     make an image of the CD as `SCREAM.cue` + `SCREAM.bin` (cue/bin, raw 2352-byte sectors), or
     rip its music tracks to files in a `MUSIC` folder (next point).
   - **CD music as audio files**: if you have ripped the CD's music to MP3, FLAC, Ogg Vorbis or
     WAV files (with any CD ripper), put them in a folder called `MUSIC` inside the game folder,
     named by their CD track number:

     ```
     Screamer/
       MUSIC/
         02.flac  03.flac  04.flac  05.flac  06.flac  07.flac  08.flac
     ```

     The usual names rippers give work as they are: `02 - Title.mp3`, `Track02.flac`,
     `track02.cdda.wav`, `Screamer - 02 - Title.ogg`. The CD's track 1 is the game's data, so
     the music is tracks 2 to 8; a rip that numbered the music from 1 (`01` to `07`) is
     recognised and moved up by one. Any sample rate, mono or stereo. A track in the `MUSIC`
     folder is played instead of the same track of a CD image, so you can also replace single
     tracks; tracks it does not have still come from the image if there is one.
   - **GOG**: install it with Heroic, Lutris, Bottles or plain Wine, or unpack GOG's offline
     installer with `innoextract`, and point the game at the folder with `GFX` and `DATA` if it
     is not one of the places above. Its CD image (`SCREAM.DAT` and `SCREAM.gog`) is used for the
     CD music automatically.
   - **Steam**: install it through Steam as usual; its folder in the Steam library is found by
     itself.
3. **Start it**: double-click the AppImage, or run `./ScreamerHD-1.1-x86_64.AppImage` in a terminal (then you
   also see its log). The intro demo plays, then the main menu.

   For an entry in the desktop's menu, with the icon, let an AppImage manager such as
   [Gear Lever](https://flathub.org/apps/it.mijorus.gearlever), CachyOS's package installer or
   AppImageLauncher take the AppImage in; it reads the desktop entry and icon inside it.

Nothing is written into the game's folder: settings, controls and replays go to
`~/.local/share/ScreamerHD/` (`$XDG_DATA_HOME/ScreamerHD/` if you have set that; see
[Saved files](#saved-files)). The first time, your original `CONFIG/CHOICE.DAT` (settings,
records, unlocked cars and tracks) and `CONFIG/CONTROLS.CFG` (keys) are taken over from the
game's folder.

To uninstall, delete the AppImage and `~/.local/share/ScreamerHD` (and the menu entry with the
AppImage manager, if you made one).

## Default controls

### Driving

| Action | Keyboard | Xbox-style gamepad |
|---|---|---|
| Accelerate | Up | Right trigger |
| Brake / reverse | Space or Down | Left trigger |
| Steer | Left / Right | Left stick or D-pad |
| Gear up / down (manual gearbox) | Page Up / Page Down | Y / X |
| Look back (hold) | B | Right shoulder (RB) |
| Car stereo panel (pause) | P | Start |
| End the race | Esc | Back / View |

All driving controls can be rebound in OPTIONS > CONTROLS.

### In a race

| Key | Action |
|---|---|
| F1 | Bumper view (full screen, compact gauges) |
| F2 | Cockpit view (the car's dashboard) |
| F3 | Chase view (default) |
| F4 | Far chase view |
| M | Radar: cycle off and three sizes |
| P | Car stereo panel: pauses the race; pick a CD/MIDI track, change volumes, EJECT switches between CD and MIDI music |
| F8 | Photo mode: freeze the race, hide the HUD and fly a free camera (see below) |
| F9 / Shift+F9 | Next / previous view distance |
| F10 | Mipmaps on/off |
| F11 | The profiler: frame graph, frames a second and what takes the time |
| F12 | Save a screenshot to `~/Pictures/Screamer` (your desktop's Pictures folder) |
| Esc | End the race (asks PLAY AGAIN?) / leave the panel / leave a replay |

On laptops the F keys may need the Fn key held.

Photo mode (F8): W/S forward and back, A/D sideways, E or Space up, Q or C down, arrow keys
to look around, Shift moves 5x faster, Ctrl 5x slower. F12 takes the picture; F8 or Esc goes
back to the race.

**Track edit mode** (Tab in photo mode): fix gaps and misaligned corners of the track by hand.
The mouse points (hold the right button to look around); WASD and the rest still fly.

| Key | Action |
| --- | --- |
| Click / Shift+click | Pick a corner / add one to the picked (click it again to take it out) |
| Ctrl+click | Pick an edge (both its corners); Ctrl+Shift+click adds one |
| F / Shift+F | Pick the face under the mouse (all its corners) / add one |
| K | Pick all of the piece (its corners and faces) something is picked of |
| N | Copy the piece something is picked of (only to look at: the car does not drive on it); the copy is picked, to be dragged (DEPTH PURE only) |
| Drag | Move what is picked across the screen (Shift: up and down; Ctrl: along the ground) |
| B | Cut the picked faces up: every edge halved and joined in the middle; the parts are picked then (DEPTH PURE only) |
| V | Add a corner to the face under the mouse, or to its edge (DEPTH PURE only) |
| H | Hide the picked faces (DEPTH PURE only) |
| T | The piece's texture tiles where you move its corners, or stretches with them; ground sheets and cliffs tile to begin with (DEPTH PURE only) |
| Mouse wheel, [ / ] | Turn what is picked about the axis shown, 1 degree (Shift: 15, Ctrl: a tenth; K first for the whole piece) |
| O | The wheel (and [ / ]) scales instead: 5% a step (Shift: 50%, Ctrl: 1%); again: turns |
| R / Shift+R | The next axis (x red, y - up - green, z yellow; scaling: or every way) / the world's axes or the piece's own |
| P | Swap DEPTH ORIGINAL and PURE, which have edits of their own |
| X | Wireframe over the textures, wireframe alone, wireframe through everything, off (also outside the edit mode) |
| M | Two corners (or two edges, end to end) meet half way; more than two: all meet in their middle |
| J | The second corner (or edge) is moved onto the first |
| L | A ball at the mouse (on the corner it points at, else on what is there): the wheel sizes it (Shift faster, Ctrl finer), Enter or M puts every corner inside it, hidden ones too, together in their middle; L or Esc puts it away |
| Arrows, Page Up / Down | Nudge the picked corners 1 unit (Shift: 8, Ctrl: a quarter) away from you, sideways, up or down |
| Del / Backspace | Put the picked corners back where they were |
| Ctrl+Z, Ctrl+Y | Undo, redo |
| G / Shift+G | Fly to the next / previous gap the automatic welding left open (red) |
| Esc | Drop the picked corners (with none picked: leave photo mode) |
| Tab | Leave the edit mode |

Every change is saved at once to `TRACKS/MAPnH.TXT` (with DEPTH PURE: `MAPnH_PURE.TXT`, which is
only used with it, on top of the other) next to your saves (`~/.local/share/ScreamerHD`; one file
per track and detail level) and used every time the track is drawn. The game's files are not
changed, and the edits only change the picture: the car drives on the track's own surface
whatever you move, so races stay exactly as in the original. Delete the file to undo everything;
`--track-edits off` leaves the edits out.

### Menus

The menus always answer to the arrows, Enter and Esc, and to the gamepad's D-pad / left stick,
A (confirm), B (back) and Start, whatever the driving bindings are. On the main page Esc or the
pad's Back quits the game. On a pad without a Back button, hold B for 2 seconds to quit (a ring
fills in the corner; tapping B does nothing there).

Typing letters in the menus enters the original's cheat codes.

## The game

Everything from the DOS game's menus works as it did:

- **Single race** on any unlocked track, forwards or reversed, over 3, 5, 10 or 25 laps,
  at the unlocked difficulty levels.
- **Championship**: four leagues of six races. A top-three finish goes on to the next race;
  winning a league unlocks tracks and the next league.
- **Time Attack**, against the clock and optionally your saved ghost.
- **Cone Carnage** and **Slalom**.
- **Records**: the five best laps and total times per track, with the replays of record
  races. Your original records come over from `CHOICE.DAT`.
- **Replays**: every race is recorded; an instant replay is offered after a single race.
- **Options**: detail (LOW / MID / HI), the original's options, plus new SOUND, VIDEO and
  CONTROLS pages.
- **Network game** shows a "not supported" notice; multiplayer is not supported yet.
- **Cheats** typed in the menus work as in the original (unlock the secret car, all tracks,
  other obstacles, stop the clock, mirror and upside-down worlds).

## Systems in detail

### Simulation and timing

The game logic is a line-by-line reconstruction of the original `STARTL.EXE`, with every
function and data structure named and documented in the source (`src/core/`). It keeps the
original's frame clock: a 100 Hz timer, game steps of at least 2 ticks (at most 50 steps a
second), the original's smoothing of the step length and its frame-rate damping table. The
x87 floating-point precision of the original is reproduced where it matters, so car physics,
collisions with walls, obstacles and CPU cars, the CPU drivers and the gearbox produce the
same numbers as the DOS game, bit for bit. This is verified by automated tests that replay
recordings of the original running in DOSBox and compare every frame.

The Linux build gives exactly the same numbers as the Windows build: replays, the pictures of
whole races and the recorded sound were compared bit for bit with Screamer HD's Windows release.
It is built so that the compiler cannot fuse floating-point multiplies and adds
(`-ffp-contract=off`), which would otherwise change races in builds for newer CPUs
(`-march=native` or `x86-64-v3`, which have fused multiply-add instructions).

Rendering and sound do not feed back into the simulation, so every graphics and sound option
is free to differ from the original without changing how the car drives.

### Renderer

The 3D view is drawn by a new software renderer, not a copy of the original's column fillers:

- **Perspective-correct textured polygons with a depth buffer**, in the original's 256-colour
  palette, at any resolution. The projection matches the original's at 320x200 and scales
  with the picture.
- **All the original's material types**: textured, textured with holes, flat, darkened
  (shadows), translucent (glass, water) and animated textures, moving glass reflections on
  the cars, tyre smoke, the crash tumble, wheels that steer, roll and lean.
- **Multi-core**: each picture is split into rows drawn on every CPU thread (`--threads`).
  The pixel filler is built twice, for SSE2 and for AVX2, and picks the best your CPU has
  (`--fill`). Both give exactly the same pixels.
- **Smooth motion**: the game steps 50 times a second; pictures in between are blended from
  the last two steps, so the game looks smooth on high-refresh displays without changing the
  simulation.
- **View distance** (`--view-distance`, F9, OPTIONS > VIDEO > DISTANCE): 1x, 1.5x, 2x
  (default), 2.5x, 3x, 3.5x, 4x, 5x, 6x, 7x, 8x the original's far clip, or MAX (no limit).
  The far edge fades out in an ordered dither instead of popping.
- **Full detail far away**: distant objects are drawn in full detail by default. FAR MODELS
  LOW (`--lod`) uses the original's simpler distant versions instead.
- **Mipmaps** (default on, F10, `--mipmaps`): textures seen squeezed in the distance are drawn
  from smaller averaged versions, halved separately along each axis so that the road's painted
  lines stay sharp and steady instead of breaking into dashes. Averaged in linear light and
  matched back to the palette. `--mip-sharpness` tunes it.
- **Fixes to the original's picture**, each switchable back:
  - welded road joints, so painted lines do not step at every joint (`--weld-joints`);
  - no hairline cracks between road pieces (`--seal-edges`, `--texture-edges`);
  - cones, barriers and signs standing on the road instead of half sunk into it
    (`--ground-obstacles`);
  - the sky tilts with the camera's roll (`--sky-tilt`);
  - camera, car and sky angles keep their fraction, so slow turns do not judder at high
    resolutions (`--smooth-turn`);
  - non-flat faces tested half by half, closing holes such as the cliff on track 6
    (`--folded-faces`).
- **HUD and menus**: the original's 320x200 graphics, or the 640x400 set of the original's
  high-resolution `STARTH.EXE` when the picture has 400 lines or more (`--ui`).

OPTIONS > VIDEO > RENDER HARDWARE (`--renderer3d hardware`) draws the 3D view on the graphics
card with OpenGL instead: the same geometry, with texture filtering, anisotropic filtering,
anti-aliasing, fog, replacement textures, reflections and soft shadows. It needs OpenGL 3.3.

### Replacement textures

With the hardware renderer, any texture of the game can be replaced by a full-colour PNG, at
the original size or any whole multiple of it (4x, 8x ...):

1. Run `texextract` once: with the AppImage, `./ScreamerHD-1.1-x86_64.AppImage texextract` (in a build folder,
   `texextract` beside `screamer`). It writes every texture of the game to a `textures_original`
   folder beside the program, that is beside the AppImage (or to
   `~/.local/share/ScreamerHD/textures_original` when that folder cannot be written), sorted into `cars/AUTO00` ... (named after the
   model part and face using them: `MV_mauto` is the body, `fauto` / `rauto` the front and back,
   the short ones the wheels; `_paint1` / `_paint2`: the car's first or second paint scheme, as
   the two cars of each model wear them), `objects/...` (smoke, shadows, the moving scenery) and
   `tracks/MAP1` ... with `road`, `scenery`, `sky`, `other` and `unused` folders (`low` holds what
   the low-detail tracks have of their own), plus `textures.csv` listing each texture's size,
   type and what uses it.
2. Copy the ones you want to change into a `textures` folder (any subfolders) and edit them. The
   game reads `textures` beside the program (the AppImage) if there is one, else `~/.local/share/ScreamerHD/textures`
   (the log says which). Keep the `_<12 hex digits>` part of the file name: it names the
   texture, and `_f<N>` right after it a frame of an animated one and every frame showing the
   same picture (a car's 8 frames are mostly two pictures, one per paint scheme; a file without
   `_f` serves every frame). Anything before or after is free: `MAP1_sky_<hash>_edit.png` works.
3. OPTIONS > VIDEO > ADVANCED > TEXTURES CUSTOM uses them (the default); TEXTURES ORIGINAL
   turns them off. Turning them on again reads the folder again, so edits show without a
   restart.

A car's or object's texture is named after the part of the model that uses it, so one file
changes it on every track (each track's copy differs by a stray texel or so). A track's
texture is named after its colours, which are the track's own. Transparent textures take their
holes from the PNG's alpha. The translucent and darkening materials (glass, shadows, smoke) work
through the palette's tables and cannot be replaced. The software renderer always draws the
originals. `--textures DIR` reads another folder, `--textures off` none.

#### Reflections and highlights

With the hardware renderer the cars reflect the world: a cube of the track around the player's
car is drawn on the graphics card (all six faces every picture; larger with HIGH) and every
car samples it, strongest in the glass, less in the paint and least in the wheels; the car
select shows a studio instead (a `studio.png` in the textures folder replaces it: all round in
one picture twice as wide as high, straight up along its top edge). HIGHLIGHTS adds the sun's
on top. No sky shows where its sun is: in photo mode (F8) **N** puts it where the camera looks
(so it can be matched to the shadows painted on the buildings); it is kept per track in
`SUNS.TXT` beside `CHOICE.DAT`.

A car's texture may come with a gloss map, a greyscale picture named like it with `_gloss` after
the frame (`MV_mauto_21_paint1_<hash>_f0_gloss.png`): white reflects the most, mid grey about
what paint does without one, black not at all. It replaces nothing by itself.

#### Paint: tintable cars

A car texture can also come as layers, so that the player's car can be repainted:
greyscale `_tint1`, `_tint2`, `_tint3` layers and an optional `_notint` layer, named like the
texture with the layer after the frame (`MV_mauto_21_paint2_<hash>_f4_tint3.png`). Each layer
covers its own texels (the rest transparent); tint layers take their group's colour, the
`_notint` layer stays as it is. Layers win over a plain file for the same frame. A group's
average grey shows exactly the chosen colour; darker greys come out darker, lighter ones
towards white, so the shading and highlights stay.

On the car select (RENDER HARDWARE), **Up** opens the selected car's paint (shown for a car and
paint scheme with tint layers, one line per tint group they have): Up/Down picks a TINT,
Left/Right steps through the colours (STOCK, then RED ... BLACK), Esc or Enter closes and saves.
The car on the screen shows it as you go, and in a race only your car wears it; the other cars
keep the stock paint. STOCK is the original's colour, or the colour a `tints.txt` in the
`textures` folder gives, e.g. `AUTO00 1=#1040e0 2=#ffd000` (first paint scheme) and
`AUTO00/2 3=#c81010` (second).

### Display, resolution and widescreen

The 3D scene is drawn at the **render size** (OPTIONS > VIDEO > RES, or `--render-size`) and
then scaled to the window by the graphics card through SDL3 (OpenGL by default; `--renderer`
picks Vulkan, OpenGL ES, SDL's GPU renderer or software). NATIVE draws at the window's own size.
Pictures larger than the window are averaged down in 2x2 steps (supersampling).

The game runs as a native Wayland program on a Wayland desktop and as an X11 program elsewhere
(SDL3 picks; `SDL_VIDEO_DRIVER=x11` runs it through XWayland instead).

- **4:3** (default): the original's picture shape, letterboxed in any window.
- **WIDESCREEN ON** (`--aspect wide`): the picture takes the window's shape with square pixels.
  Races show more to the sides; the HUD keeps to the screen's edges; the menus stay 4:3 in the
  middle with a blurred copy of their backdrop in the side bars.
- Resolutions offered: NATIVE, the 4:3 sizes (including 320x200 and 640x400) and, with
  widescreen, 16:10, 16:9, 21:9 and 32:9 sizes up to 8K, each labelled with its shape.
- **Fullscreen** is borderless at the desktop's resolution.
- **Vsync** (default on) and a **frame limiter** (30, 60, 75, 120, 144, 165, 240 or off).

Every VIDEO setting applies immediately, without a restart.

### Sound and music

All sound is mixed in software at 44.1 kHz stereo and played through SDL3, on PipeWire,
PulseAudio or ALSA, whichever the system runs.

- **Sound effects** are the original's 8-bit 11 kHz samples, played with the original sound
  driver's volume, pitch, pan and looping: engine pitch from the revs, up to three CPU car
  engines with doppler and distance, skids, crashes, wall scrapes, track sounds (trucks,
  planes...). Resampling is smooth (linear) by default; `--audio-filter nearest` gives the
  original driver's crunchier sound.
- **The announcer**: countdown, wrong way, taking the lead, lapping, bends ahead and the rest.
- **CD music**: the original's soundtrack is CD audio. It is played straight from the CD image
  (`SCREAM.cue`/`.bin`, or `SCREAM.DAT`/`.gog` as GOG and Steam ship it), the same tracks the
  game picks for the menu, the intro and each track. Instead of an image, the CD's tracks can
  be MP3, FLAC, Ogg Vorbis or WAV files in a `MUSIC` folder in the game folder, named by CD
  track number (`02.flac` to `08.flac`, see [Installing](#installing)); a track found there is
  played in place of the image's. The menu plays track 4, the intro track 3, and the six
  tracks 3, 5, 6, 3, 5, 6.
- **MIDI music**: the original's MIDI versions (for players without the CD) from
  `DATA/MUSIC.DAT`, played on an emulated Yamaha OPL3 (the Sound Blaster 16's FM chip,
  [Nuked-OPL3](https://github.com/tgies/Nuked-OPL3-fast)) driven by a register-for-register
  port of HMI's original OPL3 MIDI driver, so it sounds as the DOS game did on a Sound Blaster.
- OPTIONS > SOUND: separate **ANNOUNCER, ENGINE (yours), EFFECTS and MUSIC** volumes (0-10),
  and **CD MUSIC / MIDI MUSIC**. Without a CD image or `MUSIC` folder the MIDI music plays
  automatically.
- The P panel in a race works in both modes: track buttons, the volumes, and EJECT switches
  between CD and MIDI music.

### Controls and controllers

- **Keyboard, gamepads and joysticks** (wheels, pedals, sticks) all work at once and can be
  plugged in and out at any time. Any controller drives, or OPTIONS > CONTROLS > PAD picks one.
- **Rebinding**: OPTIONS > CONTROLS > KEYBOARD and CONTROLLER list the seven driving actions
  (accelerate, brake, steer left, steer right, gear up, gear down, look back). Each takes two
  keys and two controller inputs: a button, a hat direction or an axis direction. Enter on a
  line waits for the new key or input (Esc or the pad's Back cancels); the new one becomes the
  first and the old first moves to second. The race's own keys (P, M, F1-F12) cannot be taken.
- **Analog or digital axes**: on the CONTROLLER page, Left/Right on an action switches its
  axes between analog and digital (read as a key, like the original's "joystick as keys").
  Pedals that rest at one end of their travel use the whole travel.
- **RUMBLE ON/OFF**: vibration follows what the car does (crashes, wall hits, skids, bumpy
  ground). It never feeds back into the driving. Applies at once.
- **DEFAULTS** puts all bindings back.
- **Your old keys**: the first time, the keys set in the original's SETUP.EXE
  (`CONFIG/CONTROLS.CFG`) become each action's first key, with the defaults second.
- **Identical handling**: whatever is bound, the game receives its inputs exactly as the
  original's control code produced them (keys at full value with the original's ramps; axes
  through its clamp and dead zone; a brake pedal set directly; the stick as the steering
  angle), so the car handles as in the original and replays stay exact.

### Replays, ghosts and records

- Every race is recorded in the original's `.RPL` format (the inputs of every frame) and
  played back by running the race again, so replays are tiny and exact.
- After a single race, an **instant replay** is offered. Record-breaking races keep their
  replay, viewable from the records page ("R"). Replays use the original's TV-style trackside
  cameras.
- Original replays from the DOS game's `REPLAYS` folder play back too, as do its Time Attack
  ghosts (`MAPn.ATK`). So do replays recorded with Screamer HD on Windows.
- `--replay FILE.RPL --track MAPn` plays a replay file from the command line.

### Menus and options

The menus are the original's 3D menus, rebuilt. New pages:

- **OPTIONS > SOUND**: ANNOUNCER, ENGINE, EFFECTS, MUSIC volumes; CD MUSIC / MIDI MUSIC.
- **OPTIONS > VIDEO**: FULLSCREEN, WIDESCREEN, RES, DISTANCE, DETAIL, RENDER (SOFTWARE/HARDWARE:
  the 3D view drawn by the CPU or on the graphics card with OpenGL); ADVANCED: VSYNC,
  FPS LIMIT, FAR MODELS (FULL/LOW), MIPMAPS, API (SDL/OPENGL: how the picture reaches
  the screen; switching makes the window again), and for the hardware renderer FILTER
  (NEAREST/BILINEAR/TRILINEAR), ANISO (OFF to 16X), AA (OFF/2X/4X/8X), FADE (DITHER/FOG), and
  SCALE (SHARP/PIXEL/SMOOTH: how a picture smaller than the window is enlarged) and TEXTURES
  (ORIGINAL/CUSTOM: replacement textures, see above), REFLECTIONS (OFF/LOW/HIGH: the scene round
  the player's car reflected in the cars' paint, glass and wheels) and HIGHLIGHTS (OFF/ON: the
  sun on them). Pages with more than six lines scroll.
- **OPTIONS > CONTROLS**: KEYBOARD, CONTROLLER, RUMBLE, PAD, DEFAULTS.

DETAIL works as in the original: LOW loads the low-detail track and has no moving scenery;
MID and HI load the high-detail track.

### Saved files

Everything is kept in `~/.local/share/ScreamerHD/` (or `$XDG_DATA_HOME/ScreamerHD/`):

| File | Contents |
|---|---|
| `CHOICE.DAT` | The original's settings file (car, track, name, records, unlocks, options), with our SOUND and VIDEO settings appended. The DOS game can still read the original part. |
| `CONTROLS.INI` | Key and controller bindings, rumble, chosen pad (plain text). |
| `REPLAYS/` | Replays of record races (`REPLAY<track><n>.RPL`). |
| `MAPn.ATK` | Time Attack ghosts, in the original's format. |
| `GAMEDIR.TXT` | The game folder you picked, if the game had to ask. |
| `TRACKS/`, `SUNS.TXT` | Track edit mode's changes; the suns placed in photo mode. |

Screenshots (F12) go to `~/Pictures/Screamer/` (your desktop's Pictures folder). Command-line
options override the saved settings for that run only.

## Command-line switches

`./ScreamerHD-1.1-x86_64.AppImage --help` (or `screamer --help` in a build) lists them all. Options given on the
command line win over the saved settings for that run.

### Everyday

| Switch | Meaning |
|---|---|
| `--data DIR` | The original game's folder (default: `SCREAMER_DATA`, then the places listed in [Installing](#installing)). |
| `--fullscreen` / `--windowed` | Borderless fullscreen or a window (default: as OPTIONS > VIDEO). |
| `--size WxH` | Window size. |
| `--render-size WxH` | Internal resolution of the 3D view (e.g. `1920x1080`). |
| `--aspect MODE` | `4:3` (default), `wide` (widescreen), `stretch` or `square`. |
| `--ui low\|high\|auto` | HUD and menu graphics: 320x200, 640x400, or auto (640x400 from 400 lines). |
| `--vsync on\|off` | Wait for the display's refresh (default on). |
| `--frame-limit N` | At most N pictures a second (0: no limit). |
| `--view-distance X` | Times the original's draw distance (1-8; 0: no limit; default 2). |
| `--detail high\|low` | High- or low-detail track files. |
| `--level N` | Opponent level 0-4 (default 1). |
| `--renderer NAME` | SDL renderer: `opengl` (default), `opengles2`, `vulkan`, `gpu`, `software`. |
| `--renderer3d software\|hardware` | The 3D view drawn by the CPU (default) or on the graphics card with OpenGL (OPTIONS > VIDEO > RENDER). |
| `--video-api sdl\|opengl` | The picture through SDL's renderer (default) or the game's own OpenGL 3.3 context (OPTIONS > VIDEO > ADVANCED > API). |
| `--textures on\|off\|DIR` | Replacement textures from the `textures` folder (see above), or from DIR (hardware renderer; OPTIONS > VIDEO > ADVANCED > TEXTURES). |
| `--threads N` | Threads drawing the 3D view (default: all CPU threads). |
| `--mute` | No sound at all. |
| `--volumes A,E,F,M` | Announcer, engine, effects, music volumes 0-10. |
| `--sfx-volume N`, `--music-volume N` | Overall effects / CD music volume 0-100. |
| `--no-music`, `--no-speech` | No music / no announcer. |
| `--music-source cd\|midi\|auto` | CD audio (image or `MUSIC` folder), MIDI on the OPL3, or CD when there is CD audio. |
| `--audio-filter linear\|nearest` | Smooth or original-style resampling of the effects. |
| `--replay FILE` | Play back a `.RPL` replay (with `--track` for its track). |
| `--save-dir DIR` | Keep settings and replays in DIR instead of `~/.local/share/ScreamerHD`. |
| `--version`, `--help` | Version / list of options. |

### Picture tweaks (each restores an original behaviour or tunes ours)

| Switch | Meaning |
|---|---|
| `--mipmaps on\|off` | Mipmapped textures (default on). |
| `--mip-sharpness X` | 1 sharper ... 2 softer (default 1.4). |
| `--lod` | The original's simpler models in the distance (default: full detail). |
| `--weld-joints off` | Road pieces exactly where the track file puts them. |
| `--seal-edges all` | Road pieces extend past every face edge (older method). |
| `--texture-edges wrap` | Texture coordinates wrap at polygon edges (older method). |
| `--ground-obstacles off` | Obstacles half below the road, as the original. |
| `--sky-tilt off` | The sky stays level when the camera rolls. |
| `--smooth-turn off` | Angles in whole 2048ths of a turn, as the original. |
| `--folded-faces off` | Non-flat faces judged by one normal, as the original (shows its holes). |
| `--face-lists off` | Draw every front-facing face, not only those in the draw order. |
| `--fill sse2\|avx2` | Force a build of the pixel filler (same picture). |
| `--upload index\|rgba` | How the picture is passed to the graphics card. |

### Developer and testing

| Switch | Meaning |
|---|---|
| `--headless` | No window, software renderer, no audio device; deterministic (each frame is two ticks of the 100 Hz clock). |
| `--hidden` | Like `--headless` but on the real graphics driver, with a window that is never shown. |
| `--frames N` | Quit after N game frames. |
| `--screenshot FILE` | Save the final picture (`.png`/`.bmp`). |
| `--dump-fb FILE` | Save the final internal framebuffer. |
| `--capture-every N`, `--capture-from N`, `--capture-dir DIR` | Save the framebuffer every N frames. |
| `--record-audio FILE` | Write the sound of the run to a 44.1 kHz `.wav` (works headless). |
| `--scene NAME` | Start in `menu`, `title`, `track`, `drive` or `testpattern` instead of the intro demo. |
| `--menu-keys LIST` | Scripted menu keys, e.g. `40:down,60:enter`. |
| `--track MAPn`, `--reversed` | Track for `track`/`drive` scenes and replays (MAP1-MAP6). |
| `--car-index N`, `--view N`, `--start X,Z`, `--game-mode N`, `--race-options N` | Race setup for `--scene drive`. |
| `--hold KEYS` | Controls held every frame in `--scene drive` (e.g. `accel,left`). |
| `--record FILE` | Save the `--scene drive` race as a `.RPL`. |
| `--positions FILE` | Write every car's position every frame. |
| `--camera X,Y,Z,YAW,PITCH[,ROLL]`, `--car NAME[,...]`, `--flat` | Camera, cars and untextured mode for `--scene track`. |
| `--perf` | Print render timings every 5 seconds. |
| `--tween-test`, `--audio-log` | Test the in-between pictures; log every sound. |

## Untested and known limitations

- **Played on one setup**: CachyOS with KDE Plasma (Wayland), an AMD Radeon graphics card on
  Mesa's driver, and the GOG release in a Wine prefix. There the AppImage was installed with
  CachyOS's package installer (which works like Gear Lever): its menu entry and icon, the window's
  icon in the taskbar, the game folder search, the folder picker and rumble all work. Elsewhere
  the AppImage has been started on Ubuntu 22.04 and 24.04, Debian 12, Fedora, Arch and openSUSE
  Tumbleweed, but only in automated tests (no desktop, Mesa's software OpenGL in a virtual X
  display). X11 has only been tried in those tests and a short start through XWayland. GNOME and
  other desktops, NVIDIA's driver, Intel graphics and the Steam Deck have not been tried. Reports
  are welcome in this fork's [issues](https://github.com/Salvorite/Screamer-HD/issues), also that it works on
  a setup not listed here.
- **No Flatpak or distribution packages**, only the AppImage. It sets its own window icon, which
  KDE Plasma shows; desktops without window icons take it from the menu entry an AppImage manager
  makes.
- **Only an Xbox 360 pad has been tried on Linux.** PlayStation, Switch Pro and other pads that
  SDL3 recognises should work with the same layout (A = bottom face button, B = right,
  X = left, Y = top), and wheels, pedals and flight sticks should work through rebinding, but
  none of these has been tested. **Rumble** works on the Xbox 360 pad.
- **The folder picker** (shown when the game files are not found) uses your desktop's file dialog
  through its portal (or `zenity`). It works on KDE Plasma; other desktops have not been tried.
  `--data` always works.
- **Only x86-64**: ARM computers are not supported (the renderer uses x86's SSE2 and AVX2).
- **Multiplayer** (IPX network and serial link) is not supported; NETWORK GAME shows a notice.
- **High refresh rates at very high resolutions** depend on the CPU with the software
  renderer, since it draws the 3D scene on the CPU; the hardware renderer draws it on the
  graphics card instead.
- Some odd-looking things on tracks (seams, small gaps in the scenery) are in the original
  track data and are drawn as the original does.
- The game files have been tested with the DOS CD version and the GOG release; the Steam layout
  (with `SCREAM.DAT`/`SCREAM.gog` for the music) is supported from its known file names.

## Troubleshooting

Start the game from a terminal (`./ScreamerHD-1.1-x86_64.AppImage`): it prints its log there (the game folder it
uses, the video driver and renderer, each controller as it connects, and the music it found).

- **The AppImage does not start**: check that it is executable (`chmod +x`). If it says it cannot
  mount itself, FUSE is missing: install your distribution's `fuse3` package (`fuse` on Arch), or
  start it with `./ScreamerHD-1.1-x86_64.AppImage --appimage-extract-and-run`, which unpacks it each time instead.

- **"Game files not found"**: the folder must contain `GFX` and `DATA` directly, not in a
  subfolder. Point the game at it with `--data /path/to/Screamer` or `SCREAMER_DATA`. To pick
  the folder again, delete `~/.local/share/ScreamerHD/GAMEDIR.TXT`.
- **No music**: the CD music needs the CD image next to the game files, or the ripped tracks
  in a `MUSIC` folder there, named by CD track number (`02` to `08`). The log says how many
  ripped tracks were found. Switch OPTIONS > SOUND to MIDI MUSIC to use the built-in MIDI music
  instead.
- **No sound or the wrong device**: the game plays on the system's default output. SDL3 can be
  told which sound system to use: `SDL_AUDIO_DRIVER=pipewire ./ScreamerHD-1.1-x86_64.AppImage` (or `pulseaudio`,
  `alsa`).
- **Slow at high resolutions**: lower RES or DISTANCE in OPTIONS > VIDEO, turn widescreen off,
  or try RENDER HARDWARE. Check that the game uses AVX2 (`./ScreamerHD-1.1-x86_64.AppImage --perf` prints timings).
- **Black screen or display trouble**: try `--windowed`, `--renderer vulkan`, or the X11 path
  with `SDL_VIDEO_DRIVER=x11 ./ScreamerHD-1.1-x86_64.AppImage`. The hardware renderer and API OPENGL need OpenGL 3.3
  (`glxinfo -B` shows what the driver offers).
- **A controller is not seen**: the log says `controller connected:` with its name for each
  one. If yours is not listed, try it in another program (or Steam's controller settings) to
  see whether the system sees it at all.
- **Start over**: delete `~/.local/share/ScreamerHD/CHOICE.DAT` (settings) and/or
  `CONTROLS.INI` (bindings).
- **Still not working, or something else is wrong**:
  [open an issue](https://github.com/Salvorite/Screamer-HD/issues/new/choose) and say what happened, your
  distribution, desktop and graphics card, and paste the log from the terminal. Please don't
  attach any of the game's files.

## Building from source

You need a C++20 compiler (GCC or Clang), CMake 3.25 or newer, Ninja, Git, the
OpenGL development files and SDL 3.4 or newer with its development files; Python 3 runs the
scripts in `tools/`:

```bash
# Arch, CachyOS, Manjaro
sudo pacman -S --needed base-devel cmake ninja git python sdl3
```

```bash
# Fedora 43 and newer
sudo dnf install gcc-c++ cmake ninja-build git python3 mesa-libGL-devel SDL3-devel
```

```bash
# Ubuntu 26.04 and newer, Debian testing
sudo apt install build-essential cmake ninja-build git python3 libgl-dev libsdl3-dev
```

CMake uses the system's SDL3 when it is 3.4 or newer. On a distribution without it (Ubuntu
24.04, Debian 13), leave SDL3 out: CMake then downloads and builds SDL 3.4.20 itself and puts it
beside the program. That SDL only gets the video, sound and input backends whose development
packages are installed: on Ubuntu and Debian the X11, Wayland, OpenGL, ALSA, PulseAudio and
PipeWire ones (the `ubuntu` job in `.github/workflows/linux.yml` lists them all).

Then, in the source folder:

```bash
cmake --preset linux-release
```

```bash
cmake --build --preset linux-release
```

```bash
build/linux-release/bin/screamer
```

The `bin` folder holds `screamer`, `texextract` and `libopl3.so` (and SDL3's library when CMake
built it), which find each other wherever the folder is copied. Nuked-OPL3, dr_libs and
stb_vorbis are downloaded by CMake at the first build.

- **Clang**: the `linux-clang-release` preset (needs `clang`).
- **Your game folder for the tests**: add `-DSCREAMER_DATA_DIR=/path/to/Screamer` to the first
  command, or put the game's files in `SCREAMER/` at the repository root (it is ignored by git).
  Tests that need the game data skip themselves without it.
- **Build and test in one go**: `cmake --workflow --preset linux-release`.
- **Compiler flags**: keep `-ffp-contract=off` (set by the build) and do not add `-ffast-math`
  or `-Ofast` (CMake warns about them): they change the floating-point results, and with them
  races and replays.
- **Distribution packages**: configure with `-DSCREAMER_DATA_DIR=` (empty: no game folder of the
  build machine compiled in); `cmake --install build/linux-release --prefix /usr` then puts the
  programs in `bin`, their libraries in `lib/screamer-hd`, and the desktop entry, icons, AppStream
  data (`io.github.adelpha.ScreamerHD`) and licences under `share`.

### The AppImage

```bash
xvfb-run -a tools/appimage.py --appimagetool /path/to/appimagetool-x86_64.AppImage
```

makes `artifacts/appimage/ScreamerHD-1.1-x86_64.AppImage`. It builds the `linux-dist` preset (SDL3
built from its pinned release and packed in, the C++ runtime linked in), runs the tests on those
binaries (`xvfb-run -a` for the ones that need a display), and checks what goes in before packing:
only the programs, their libraries, the desktop entry, icons, README and licences. Never the game's
files and never a player's (settings, controls, replays, ghosts, track edits, textures): the
AppImage starts from the game's built-in defaults. It needs
[appimagetool](https://github.com/AppImage/appimagetool/releases); `--appdir-only` stops before
packing. An AppImage runs on systems with the glibc it was built with or newer, so build releases on
the oldest system they are for: the CI builds them on Ubuntu 22.04 (glibc 2.35).

For development, the scripts in `tools/` build, test and run with short preset names (`debug`,
`release`, `clang-release`, `asan` with the address and undefined-behaviour sanitizers, `v3` for
x86-64-v3 CPUs):

```bash
tools/build.py --preset release       # configure if needed, and build
tools/test.py --preset release        # build and run the tests (the gpu tests need a display: xvfb-run -a)
tools/run.py --preset release         # play
tools/render-compare.py --help        # same pictures before and after a renderer change
```

See [docs/HARNESS.md](docs/HARNESS.md) for the test harness (headless runs, golden images,
physics comparisons against the original in DOSBox, the Linux presets and CI) and
[docs/REVERSING.md](docs/REVERSING.md) for how the original program was reverse engineered.
The Windows build (Visual Studio 2022, `.\tools\build.ps1`, `.\tools\package.ps1`) and the
DOSBox and Ghidra scripts are upstream's and run on Windows only; the Linux changes are kept
apart from the Windows code, but this tree has not been built on Windows yet.

```
src/core/        the game: simulation, renderer, sound, menus (no window code)
src/main.cpp     SDL3 frontend: window, display, audio device, main loop
src/input.cpp    keyboard, gamepads, joysticks, bindings
src/video/       the OpenGL picture path and hardware renderer
src/tools/       image and physics-trace comparison tools, texextract
tests/           unit, render, smoke, gpu and physics tests
tools/           build, test, run and comparison scripts (Python, and PowerShell for Windows);
                 DOSBox and Ghidra harness
packaging/       the program icon; the desktop entry, AppStream data and AppRun (linux/)
cmake/           dependencies; Linux install rules
reference/       symbol map and hashes of the original (never the original files)
docs/            documentation
```

## FAQ

From Screamer HD's author:

**Q: Why are there still visible seams and gaps?**

A: Graffiti didn't always line things up precisely, and they often cut out
polygons entirely when they thought they were insignificant to the final presentation. These
cracks are also present in the original game, but at the 320x200 and 640x400 resolutions
available they were essentially invisible. I've closed the gaps in the roads and made sure the
lines on the roads are contiguous as much as possible, but fixing all of it would require
modifying the track models themselves.

**Q: Why do the car wheels have no upper portions?**

A: Likely because Graffiti were trying to keep the fill rate as low as possible to keep
performance up on 1995 hardware. They were pretty ruthless with their trimming. It also
prevented the upper parts of the wheels from clipping through the car body when the car
leans. Just another shortcut, basically.

**Q: Why when using extended draw distances are buildings and other track objects seemingly
appearing incomplete?**

A: Again, fill rate. At the native (very short) draw distance those would never be drawn so the
player wouldn't see them, and the low resolutions helped disguise any visual anomalies. I
recommend using 1.5x to 2x view distance to minimise the undesirable effects while maintaining a
reasonable range of vision, but you can go nuts if you want.

**Q: Why are there lots of holes in the geometry off the track?**

A: I'm sure you get it by now but: fill rate. A pixel not drawn is time saved. This is just
how the game was built. Fixing it would require remodelling the tracks.

**Q: Why can I sometimes see objects through the track/scenery?**

A: The game has no depth buffer. It divides the world into cells, determines which faces should
draw from 16 lookup tables per cell which are selected based on which direction the camera
is facing. The scene is then renders from back to front (painter's algorithm) This system falls down
in a few scenarios so they implemented some clever solutions (hacks) to improve the look while
maintaining framerate. The solutions they came up with are not perfect, but in 320x200 and 640x400
it didn't really matter. It matters more now.

**Q: Why only a software renderer?**

A: I was intrigued by how far performance could be pushed with a software rendering solution.
The answer is: pretty far on modern hardware! I also wanted to focus on it being stable and
feature-complete before moving onto changing its visuals significantly. Having said that, the
next version is planned to ship with a hardware renderer.

(Since then the hardware renderer has arrived: OPTIONS > VIDEO > RENDER HARDWARE.)

**Q: Was the original software renderer that bad?**

A: Absolutely not. It was a highly optimised piece of x86 assembly, about as good as you could
write for machines at the time. Graffiti did a great job with it, but time has moved on.

## Disclaimer

Screamer HD is an **unofficial fan project**. It is not affiliated with, authorised or
endorsed by Graffiti, Virgin Interactive, their successors, HMI (Human Machine Interfaces) or
any other rights holder.

- **Screamer**, its name, program and data (graphics, tracks, cars, sound, music, text) are
  the property of their owners: Graffiti / Virgin Interactive and their successors. The MIDI
  music driver reproduced here is the work of HMI and remains theirs.
- **No game data is included** in this repository or in the release downloads. You need your
  own legally obtained copy of Screamer to play.
- Parts of this program are a reconstruction of the original program's behaviour, made for
  preservation and so that owners of the game can play it on modern systems.
- **No licence is granted.** All rights are reserved; this code is not offered under an open
  source licence. The third-party components below keep their own licences.
- The software is provided **as is**, without warranty of any kind. Use it at your own risk.

If you are a rights holder and have concerns, please contact the repository owner.

## Credits and third-party licences

- **Screamer** (1995) was developed by Graffiti and published by Virgin Interactive.
- **Screamer HD** is by its author at <https://github.com/adelpha/Screamer-HD>; this version
  adds the Linux port. The Linux AppImage is published with the author's permission
  ([adelpha/Screamer-HD#73](https://github.com/adelpha/Screamer-HD/issues/73)).
- [SDL3](https://github.com/libsdl-org/SDL), zlib licence: window, graphics, audio and input.
- [Nuked-OPL3-fast](https://github.com/tgies/Nuked-OPL3-fast) by Nuke.YKT and contributors,
  GNU LGPL 2.1: the OPL3 emulation, built as its own `libopl3.so`, which you may replace with
  your own build.
- [dr_libs](https://github.com/mackron/dr_libs) (dr_mp3, dr_flac, dr_wav) by David Reid, public
  domain or MIT-0: MP3, FLAC and WAV decoding for the `MUSIC` folder.
- [stb_vorbis](https://github.com/nothings/stb) by Sean Barrett, public domain or MIT: Ogg
  Vorbis decoding for the `MUSIC` folder.
- The program icon (`packaging/icons/`) is drawn around the `car-sport` icon of
  [Ionicons](https://ionic.io/ionicons), MIT licence (`packaging/icons/LICENSE-ionicons.txt`).

The AppImage holds these licences in `usr/share/doc/screamer-hd/LICENSES/`, and the exact source of
its `libopl3.so` in `usr/share/doc/screamer-hd/third_party/Nuked-OPL3-fast/` (`--appimage-extract`
unpacks it; the library is in `usr/lib/screamer-hd/`, to be replaced with your own build if you
like). For builds from source, they come with the source that CMake downloads into
`build/<preset>/_deps/` (SDL3's with your distribution's package).
