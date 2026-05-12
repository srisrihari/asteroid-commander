# Asteroid Commander — Mid-term Prototype

**Author:** Srihari Srinivas Kanyaboina *(solo project)*
**Submission:** Hackathon course, mid-term examination — 22 April 2026
**Theme:** Recreational & Interactive

This is the prototype I built for my mid-term submission. It's a pygame-based
arcade shooter inspired by the 1979 Atari classic *Asteroids* — you rotate a
ship, thrust through inertia, and destroy the asteroid field one splitting
rock at a time. The proposal document that accompanies this folder explains
my design choices in detail; this README is the quick-start.

## Screenshots

| Title screen                       | In-game action                      |
| ---------------------------------- | ----------------------------------- |
| ![Menu](screenshots/01_menu.png)   | ![Gameplay](screenshots/02_gameplay.png) |

| Splitting mechanic                           | Game over                              |
| -------------------------------------------- | -------------------------------------- |
| ![Split](screenshots/03_split_moment.png)    | ![Game Over](screenshots/04_game_over.png) |

## Requirements

- Python 3.10 or newer
- A desktop environment with a display (the game opens a 1024×720 window)

## Install & Run

```bash
pip install -r requirements.txt
python main.py
```

Or run it as a module:

```bash
python -m asteroid_commander
```

## Controls

| Input                 | Action                      |
| --------------------- | --------------------------- |
| `Left` / `A`          | Rotate counter-clockwise    |
| `Right` / `D`         | Rotate clockwise            |
| `Up` / `W`            | Thrust forward              |
| `Space`               | Fire (hold to auto-fire)    |
| `Enter`               | Start / restart game        |
| `Esc`                 | Quit                        |

## Project layout

I've kept each file focused on one responsibility so the structure is easy
to follow:

```
prototype/
├── main.py                     # Launcher (PyInstaller target)
├── requirements.txt            # pygame only
├── AsteroidCommander.spec      # PyInstaller packaging recipe
├── _smoketest.py               # Headless sanity check I used during dev
├── screenshots/                # Images referenced above
└── asteroid_commander/
    ├── __init__.py
    ├── __main__.py             # `python -m asteroid_commander` entry
    ├── settings.py             # All tunable constants
    ├── utils.py                # Wrapping + angle helpers
    ├── starfield.py            # Background ambience
    ├── bullet.py               # Projectile entity
    ├── asteroid.py             # Asteroid entity + splitting behaviour
    ├── player.py               # Ship: rotation, thrust, shooting
    └── game.py                 # Orchestrator: state machine, waves, HUD
```

## What I've implemented for mid-term

- Rotation + thrust movement with inertia and friction
- Toroidal screen wrapping
- Cooldown-limited shooting with muzzle velocity inheritance
- Jagged procedurally-shaped asteroids in three sizes
- Circle-based collision + asteroid splitting
- Wave progression with a difficulty ramp
- Score, lives, and respawn invulnerability
- Menu → Playing → Game Over state machine
- Parallax starfield background

## Packaging into an executable

I've already verified this step works. PyInstaller produces a standalone,
redistributable folder:

```bash
pip install pyinstaller
pyinstaller AsteroidCommander.spec
```

The output `dist/AsteroidCommander/` folder can be zipped and run on another
machine of the same OS without a Python install.

## Headless smoke test

I wrote `_smoketest.py` to drive 180 frames of gameplay through SDL's dummy
video driver so I could catch import errors and loop crashes without opening
a window. I've kept it in the submission as evidence that the game logic
exercises cleanly:

```bash
SDL_VIDEODRIVER=dummy python _smoketest.py
```

## What I'm planning for end-term

See the proposal document (§4 and §8) for the full roadmap. In short: power-ups,
an enemy UFO with simple AI, a boss asteroid, particle effects, sound + music,
persistent high scores, and Windows / macOS installers.

---

*Submitted by Srihari Srinivas Kanyaboina — sole author on this project.*
