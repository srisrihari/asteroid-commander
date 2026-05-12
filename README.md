# Asteroid Commander

A pygame-based arcade shooter inspired by the 1979 Atari classic *Asteroids*.
Built solo for a one-semester hackathon course (STSE201) — mid-term proposal,
end-term implementation, both graded on submission + viva.

![Gameplay](end-term/prototype/screenshots/02_gameplay.png)

## What it is

- **Inertia-based flight** — the ship has momentum; thrust adds to velocity
  and friction gradually slows you down
- **Splitting asteroids** — large rocks break into medium, medium into small,
  small vanish
- **Bullet wrap kills you** — your own bullets wrap around the screen and
  turn red once armed; if one comes back at you, it costs a life
- **Boss every 5 waves** — a stage-4 mega-rock with an HP bar and crack
  damage that shatters into four large asteroids
- **Power-ups** — shield (one-hit absorb), triple-shot (10 s fan fire),
  smart-bomb (clear the screen)
- **Hyperspace jump** (`X`) — emergency teleport with cooldown
- **Score combo** — quick chained kills multiply score up to ×8
- **Hostile UFO** with chase-and-fire AI from wave 2
- **Persistent named high-score table** + arcade-style name entry
- **13 achievements** with toast notifications
- **End-of-run stats** (kills, accuracy, max combo, time alive) and a
  death-ghost replay tracing your last seconds of flight
- **Procedurally generated sound effects + ambient music** (no audio
  files — synthesised with numpy at runtime)
- **Polish:** particle explosions, screen shake, hit-stop, damage flash,
  low-life vignette, score popups, life icons, bullet trails, wave banner,
  boss warning banner, animated menu demo, camera follow, reload ring,
  asteroid colour variants

## Run

### Pre-built (no Python install)

Download the Linux executable from
[releases](../../releases), unzip, then:

```bash
cd AsteroidCommander
./AsteroidCommander
```

### From source

```bash
git clone https://github.com/srisrihari/asteroid-commander.git
cd asteroid-commander/end-term/prototype
pip install -r requirements.txt
python main.py
```

Or as a module:

```bash
python -m asteroid_commander
```

## Controls

| Input              | Action                                        |
| ------------------ | --------------------------------------------- |
| Arrows / WASD      | Rotate and thrust                             |
| Space              | Fire (hold to auto-fire)                      |
| X                  | Hyperspace jump                               |
| B                  | Detonate smart bomb                           |
| P                  | Pause / resume                                |
| H                  | Toggle how-to-play overlay                    |
| F11                | Toggle fullscreen / windowed                  |
| Enter              | Start / restart                               |
| Esc                | Back to menu (or quit from menu)              |

## Repository layout

```
.
├── mid-term/
│   ├── proposal/             # PDF + reportlab source
│   ├── prototype/            # First playable build (April submission)
│   ├── submission/           # Zips submitted for mid-term
│   ├── VIVA_STUDY_GUIDE.md   # Self-study guide for mid-term viva
│   └── VIVA_STUDY_GUIDE.pdf
└── end-term/
    ├── prototype/            # Full build with bosses, power-ups, etc.
    │   ├── asteroid_commander/  # 18 single-responsibility modules
    │   ├── main.py
    │   ├── AsteroidCommander.spec
    │   └── README.md         # User-facing docs (controls, features)
    ├── submission/           # Zips submitted for end-term (LFS-tracked)
    ├── screenshots/          # README images
    ├── capture_screenshots.py
    ├── full_smoketest.py     # 36-test integration smoke test
    ├── END_TERM_VIVA_NEW_FEATURES.md
    ├── VIVA_STUDY_GUIDE_FULL.md
    └── STSE201_ET-QP-1.pdf   # End-term question paper
```

## Stack

- **Python** 3.10+
- **pygame** 2.6 (wraps SDL)
- **numpy** (used by `sfx.py` and `music.py` for runtime audio synthesis)
- **PyInstaller** for packaging

No web framework, no datasets, no external audio files — everything visual
and audible is generated at runtime from primitives.

## License

Submitted as coursework. Not currently published under a permissive
license — please ask before reusing substantial portions.

## Author

[Srihari Srinivas Kanyaboina](https://github.com/srisrihari) — solo project.
