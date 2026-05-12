# Asteroid Commander — End-term Build

**Author:** Srihari Srinivas Kanyaboina *(solo project)*
**Submission:** Hackathon course, end-term examination — 13 May 2026
**Theme:** Recreational & Interactive
**Framework:** Pygame (2D game library wrapping SDL)

This is the final build I'm submitting for the end-term. It's the same
pygame-based arcade shooter I proposed at mid-term — *Asteroids* with
inertia-based thrust and splitting rocks — extended into a more complete
experience with bosses, power-ups, enemies, combos, hyperspace, smart
bombs, achievements, persistent named leaderboards and a lot of polish.

## What's new vs mid-term

**Gameplay:**

- **Your own bullets can kill you.** Bullets wrap around the screen
  like everything else. Each shot has a 0.25 s arming delay so it
  doesn't kill on muzzle, after which it draws **red** — if it comes
  back at you, it costs a life.
- **Boss asteroid every 5 waves.** A stage-4 mega rock with an HP
  bar that takes multiple hits to crack, then shatters into four
  large asteroids. Always drops a smart-bomb on death.
- **Shield power-up** — absorbs one hit, then breaks.
- **Triple-shot power-up** — three bullets in a fan for ~10 s.
- **Smart-bomb power-up** *(new)* — press `B` to clear the screen
  of asteroids and UFOs. Boss takes 3 HP damage.
- **Hyperspace jump** *(new, `X`)* — emergency teleport to a random
  spot, with cooldown. You might land in danger.
- **Score combo / multiplier** *(new)* — chain kills within 2 s for
  up to ×8 score. Combo bar shown in the HUD.
- **Hostile UFO** that fires at the player's current position
  every 2.2 s. Starts appearing from wave 2.

**UI / UX:**

- **Procedurally generated sound effects** — pygame mixer + numpy at
  startup, no external audio files.
- **Particle explosions** for asteroid hits, UFO hits, boss death and
  player death. Plus subtle thrust trail behind the ship and tiny
  asteroid debris trails.
- **Screen shake** on significant impacts.
- **Damage flash** — red full-screen tint when you take a hit.
- **Hit-stop** — short freeze on big impacts so they feel weighty.
- **Wave-start banner** — large fading "WAVE N" / "WAVE N — BOSS!"
  text.
- **Pause screen** (`P`).
- **How-to-play overlay** (`H`).
- **Nebula background** — subtle tinted blobs behind the starfield.
- **Animated menu** — drifting asteroids on the title screen.
- **Refreshed HUD** with BEST score, combo bar, power-up status
  chips, smart-bomb count, hyperspace cooldown, hint bar.
- **Fullscreen by default** with `F11` to toggle. SCALED rendering
  keeps the 1024×720 logical surface crisp at any monitor resolution.
- **Polished artwork:** the ship now has a refined silhouette with a
  cockpit canopy and animated layered flame, asteroids have filled
  rocky interiors with crater speckles, bullets fire as glowing
  laser bolts elongated along their direction of travel, particles
  have additive glow halos, and the UFO has pulsing cabin lights.
- **Damaged boss visuals** — cracks radiate from the centre as HP
  drops; outline pulses red when hit; segmented HP bar above.
- **Floating score popups** at kill sites (`+N x M` with combo
  multiplier shown).
- **Lives shown as miniature ship icons** instead of a number.
- **Bullet trails** — fading particle dots stream behind each
  bullet, matching its current colour.
- **Low-life vignette** — pulsing red screen edges when on your last
  life.
- **Boss warning banner** — "WARNING — BOSS APPROACHING" flashes for
  two seconds before each boss spawn.
- **Animated menu** — autopilot ship + bullets drift behind the
  title screen.
- **Combo celebration bursts** at x4, x6, x8 multipliers.
- **Asteroid colour variants** — four random palettes (classic
  grey, icy blue, rusty, basalt).
- **Subtle camera follow** — view nudges slightly against player
  velocity for parallax depth.
- **Reload ring** — orange arc around the ship shows shoot cooldown.
- **Score-insert animation** on game-over (scale + fade-in).
- **Ambient procedural music** — looping low drone that intensifies
  per wave.
- **End-of-run stats** — asteroids destroyed, UFOs, bosses, accuracy,
  max combo, time alive.
- **Named high scores** — top 10 persisted to JSON in your home
  folder, with a classic arcade-style name-entry on a new high.
- **Achievements** — 13 unlocks with toast notifications and a
  counter on the menu.
- **Death-ghost replay** — after game-over, a fading trail traces
  your last seconds of flight.

## Screenshots

| Title screen + leaderboard                | In-game (shield + triple + combo + toast)  |
| ----------------------------------------- | ------------------------------------------ |
| ![Menu](screenshots/01_menu.png)          | ![Gameplay](screenshots/02_gameplay.png)   |

| Boss fight                                | Bullet wrap (red = armed)                   |
| ----------------------------------------- | ------------------------------------------- |
| ![Boss](screenshots/03_boss_fight.png)    | ![Wrap](screenshots/04_bullet_wrap.png)     |

| How-to-play overlay                       | End-of-run stats                            |
| ----------------------------------------- | ------------------------------------------- |
| ![Help](screenshots/05_help.png)          | ![Stats](screenshots/06_game_over_stats.png) |

| Name entry on new high score                |
| ------------------------------------------- |
| ![Name](screenshots/07_name_entry.png)      |

## Requirements

- Python 3.10 or newer (if running from source)
- A desktop environment with a display (the game opens a 1024×720 window)
- Audio device optional — game runs silently if none is available

If you're using the pre-built executable, none of the above applies — just
unzip and run.

## Install & Run (from source)

```bash
pip install -r requirements.txt
python main.py
```

Or as a module:

```bash
python -m asteroid_commander
```

## Run (pre-built executable)

The end-term submission includes a PyInstaller-built Linux folder.
Unzip and run the `AsteroidCommander` binary inside — no Python
install required.

## Controls

| Input                  | Action                                        |
| ---------------------- | --------------------------------------------- |
| `Left` / `A`           | Rotate counter-clockwise                      |
| `Right` / `D`          | Rotate clockwise                              |
| `Up` / `W`             | Thrust forward (inertia carries you)          |
| `Space`                | Fire (hold to auto-fire)                      |
| `X`                    | Hyperspace jump (random teleport, cooldown)   |
| `B`                    | Detonate smart bomb (if you have any)         |
| `P`                    | Pause / resume                                |
| `H`                    | Toggle how-to-play overlay                    |
| `F11`                  | Toggle fullscreen / windowed                  |
| `Enter`                | Start / restart                               |
| `Esc`                  | Back to menu from play / pause; quit at menu  |

## Gameplay tips

- Watch the bullet colour. **Yellow** = friendly to you (still
  in arming window). **Red** = armed — your own bullet will kill
  your ship if it loops back.
- Destroyed asteroids occasionally drop a power-up. **Cyan ring** =
  shield, **orange ring** = triple-shot, **purple pulsing dot** =
  smart-bomb.
- Bosses always drop a smart-bomb on death.
- Quick consecutive kills build a **score combo** up to ×8.
- The hyperspace jump has a 6-second cooldown and might drop you
  on top of an asteroid. Use it as an emergency only.

## Project layout

```
prototype/
├── main.py                     # Launcher (PyInstaller target)
├── requirements.txt            # pygame + numpy
├── AsteroidCommander.spec      # PyInstaller packaging recipe
├── _smoketest.py               # Headless sanity check
├── screenshots/                # Images referenced above
└── asteroid_commander/
    ├── __init__.py
    ├── __main__.py             # `python -m asteroid_commander` entry
    ├── settings.py             # All tunable constants
    ├── utils.py                # Wrap + angle helpers
    ├── starfield.py            # Pre-rendered nebula + starfield
    ├── bullet.py               # Projectile with arming + colour logic
    ├── asteroid.py             # Splitting jagged-polygon rock
    ├── boss.py                 # Boss mega-asteroid with HP bar
    ├── player.py               # Ship physics, power-ups, hyperspace
    ├── powerup.py              # Shield / triple / smart pickups
    ├── ufo.py                  # Enemy saucer with chase-fire AI
    ├── particles.py            # Short-lived explosion debris
    ├── shake.py                # Camera shake offset
    ├── sfx.py                  # Procedural sound effects
    ├── highscore.py            # JSON top-10 with names
    ├── achievements.py         # 13 unlocks + toast queue
    └── game.py                 # Orchestrator: states, waves, HUD
```

## Packaging into an executable

```bash
pip install pyinstaller
pyinstaller AsteroidCommander.spec
```

Output goes to `dist/AsteroidCommander/`. Zip and ship. The end-term
submission includes a pre-built Linux folder produced this way.

## Headless smoke test

```bash
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy python _smoketest.py
```

---

*Submitted by Srihari Srinivas Kanyaboina — sole author on this project.*
