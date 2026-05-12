Asteroid Commander — End-term Submission
========================================

Author : Srihari Srinivas Kanyaboina (solo project)
Course : Hackathon 1 (STSE201)
Date   : 13 May 2026

This bundle contains two zips. You only need one of them to evaluate
the work — they are alternative views of the same project.


WHAT EACH ZIP CONTAINS
----------------------

AsteroidCommander_source.zip       (~470 KB)
  The Python source code, the README documenting controls and
  features, screenshots, the PyInstaller spec file, and a headless
  smoke test. Use this if you want to read / run the source.

  Contents:
    main.py                     Launcher script
    requirements.txt            pygame + numpy
    AsteroidCommander.spec      PyInstaller packaging recipe
    README.md                   User-facing documentation
    _smoketest.py               Headless sanity check
    screenshots/                8 PNGs referenced by the README
    asteroid_commander/         18 Python modules:
        settings, utils, draw_fx, starfield, bullet, asteroid,
        boss, player, powerup, ufo, particles, popups, shake,
        sfx, music, highscore, achievements, game


AsteroidCommander_linux_executable.zip   (~65 MB)
  A pre-built standalone application produced by PyInstaller.
  No Python install is required to run it — unzip and double-click.
  Use this if you want to play the game immediately.

  Contents:
    AsteroidCommander/AsteroidCommander    The launcher binary
    AsteroidCommander/_internal/            Bundled runtime + libs


HOW TO RUN
----------

Quickest (executable, Linux):
    unzip AsteroidCommander_linux_executable.zip
    cd AsteroidCommander
    ./AsteroidCommander

From source (any OS with Python 3.10+):
    unzip AsteroidCommander_source.zip
    cd AsteroidCommander_source
    pip install -r requirements.txt
    python main.py


CONTROLS (in-game)
------------------

    Arrows / WASD    Rotate and thrust
    Space            Fire (hold to auto-fire)
    X                Hyperspace jump
    B                Detonate smart bomb
    P                Pause / resume
    H                Toggle how-to-play overlay
    F11              Toggle fullscreen / windowed
    Enter            Start / restart
    Esc              Back to menu (or quit from menu)


NOTES FOR GRADING
-----------------

  * The full feature list and design notes are inside the source
    zip's README.md.
  * The application is 100% Python (pygame). No external datasets,
    no audio files — sound effects and music are synthesised at
    runtime via numpy + pygame.sndarray.
  * The PyInstaller build was verified end-to-end before packaging.
  * If you need to rebuild the binary on another OS, run
    `pyinstaller AsteroidCommander.spec` from the unzipped source.
