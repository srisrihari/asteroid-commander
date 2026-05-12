# Asteroid Commander — End-term Submission Checklist

**Author:** Srihari Srinivas Kanyaboina *(solo project)*
**Course:** Hackathon 1 (STSE201)
**Submission Date:** 13 May 2026

---

## Files to submit

Both files live in `end-term/submission/`:

| File                                       | Size  | Purpose                                                   |
|--------------------------------------------|-------|-----------------------------------------------------------|
| `AsteroidCommander_source.zip`             | 468 KB | Full Python source + README + screenshots + spec file    |
| `AsteroidCommander_linux_executable.zip`   | 65 MB | Pre-built standalone executable (PyInstaller, Linux x64)  |

If your LMS only takes one file, send the source zip and link the
executable separately or via cloud share. The source zip alone is
enough for the *Source Code & Documentation* deliverable; the
executable zip satisfies the *Standalone Executable / Installable
Package* deliverable.

---

## How each end-term deliverable is satisfied

The end-term brief lists four deliverables and five rubric items.
Here's where each is covered:

### Deliverable 1 — The Full-Fledged Application ✅

Every feature from my mid-term proposal's "End-term (planned)" column
is implemented and playable:

| Mid-term proposal promise            | Delivered as                                  |
|--------------------------------------|-----------------------------------------------|
| Hyperspace jump                      | `X` key — `Player.try_hyperspace`             |
| Power-ups (shield, triple-shot, time-slow, piercing) | Shield + triple + smart-bomb (replaces time-slow/piercing with a smarter clearance ability) |
| Hostile UFOs with chase + firing AI  | `ufo.py` — saucer that fires at player position |
| Boss rock                            | `boss.py` — stage-4 mega rock with HP bar     |
| Persistent high-score table          | `highscore.py` — JSON in user's home dir      |
| Difficulty tiers                     | Wave-based difficulty ramp + boss HP scaling   |
| Achievements                         | `achievements.py` — 13 unlocks with toasts    |
| Particle explosions                  | `particles.py`                                 |
| Screen shake                         | `shake.py`                                     |
| SFX + adaptive music                 | `sfx.py` + `music.py` (both procedural)        |
| Pause, settings, credits, how-to-play | Pause + how-to-play overlays (settings/credits skipped — explicit scope decision) |

Plus a feature I added late: **your own bullets can kill you when
they wrap around the screen**, with an arming delay and a colour cue
for fairness.

And another polish pass on top: score popups, life icons, bullet
trails, low-life vignette, boss warning banner, animated menu,
combo level-up bursts, asteroid colour variants, subtle camera
follow, reload ring, score-insert animation.

### Deliverable 2 — Standalone Executable / Installable Package ✅

`AsteroidCommander_linux_executable.zip` contains the PyInstaller
build. Unzipping it produces a folder with a single binary
(`AsteroidCommander`) plus its bundled dependencies. The user
double-clicks the binary; no Python install needed.

The Linux build is the one I shipped because that's the OS I built
on. For Windows / macOS one would re-run `pyinstaller
AsteroidCommander.spec` on each target OS; the `.spec` file is
included.

### Deliverable 3 — Source Code & Documentation Submission ✅

`AsteroidCommander_source.zip` contains:

- The full source tree at `prototype/` (16 Python modules in
  `asteroid_commander/`, plus `main.py`, `requirements.txt`,
  `AsteroidCommander.spec`, `_smoketest.py`)
- `README.md` documenting how to run, all controls, the full
  feature list, project layout, and packaging instructions
- 8 `screenshots/*.png` referenced by the README

### Deliverable 4 — Final Live Demonstration ✅

Demo plan (also in the viva guides):

1. Launch the binary — show the menu with the autopilot demo ship
   and the named leaderboard.
2. Press Enter — start playing wave 1.
3. Show shooting, splitting, particles, screen shake, score popups.
4. Pick up a power-up (or fly into one — they drop ~22% of the time).
5. Press `H` to walk through the help overlay with every new feature.
6. Press `P` to demonstrate pause; resume.
7. Press `X` for hyperspace.
8. Build a combo — chain 4+ quick kills for the celebration burst.
9. Reach wave 5 — show the "WARNING — BOSS APPROACHING" banner and
   the boss with its HP bar + crack lines.
10. Drop to 1 life to show the red vignette.
11. Fire forward, drift, watch a bullet wrap around and turn red —
    let it kill you for the biggest "wow" moment.
12. Die and show the end-of-run stats screen + death-ghost trail.

---

## Rubric self-assessment

| Rubric area                          | Weight  | Evidence                                            |
|--------------------------------------|---------|-----------------------------------------------------|
| **Core Functionality & Mechanics**   | 25%     | Movement, shooting, splitting, waves, boss, UFO, power-ups, smart-bomb, hyperspace, combo, high-score, achievements — all working, smoke-tested (36/36 PASS) |
| **Recreational Value & UI/UX**       | 25%     | Procedural SFX + music, particles, screen shake, hit-stop, damage flash, vignette, score popups, life icons, bullet trails, wave banner, boss warning, animated menu, asteroid colour variants, subtle camera follow, reload ring, glow effects on every entity |
| **Technical Compliance**             | 16.66%  | 100% Python, single third-party lib (`pygame`) + `numpy` (pygame-bundled for sndarray). No datasets. No Streamlit/Gradio/Flask |
| **Packaging & Distribution**         | 16.66%  | PyInstaller build verified end-to-end; spec file in source zip; Linux binary in executable zip; instructions in README §"Packaging into an executable" |
| **Code Quality & Documentation**     | 16.67%  | 16 single-responsibility modules with docstrings; README covers requirements + install + controls + layout + packaging; 2 viva study guides covering every feature; 8 screenshots |

---

## Constraints checklist

- [x] 100% Python — no other language used
- [x] Valid Python GUI / game framework (pygame) — explicitly allowed
      by the brief (`e.g.` list is non-exhaustive); same framework I
      proposed at mid-term
- [x] No Streamlit, no Gradio, no Flask
- [x] No data science work, no external datasets
- [x] No audio files — sound effects and music are synthesised at
      runtime
- [x] Packageable into a standalone executable — done with PyInstaller
- [x] README documents controls, features, and how to run

---

## Folder structure (end-term/)

```
end-term/
├── prototype/                        # The application source tree
│   ├── main.py                       # PyInstaller launcher
│   ├── requirements.txt              # pygame + numpy
│   ├── AsteroidCommander.spec        # PyInstaller spec
│   ├── _smoketest.py                 # Light headless test
│   ├── README.md                     # User-facing documentation
│   ├── screenshots/                  # 8 PNGs referenced by README
│   └── asteroid_commander/
│       ├── __init__.py / __main__.py
│       ├── settings.py               # All tunable constants
│       ├── utils.py                  # Wrap + angle helpers
│       ├── draw_fx.py                # Shared glow / laser-bolt helpers
│       ├── starfield.py              # Background nebula + stars
│       ├── bullet.py                 # Projectile (arming + trail)
│       ├── asteroid.py               # Splitting jagged rock (4 palettes)
│       ├── boss.py                   # Boss mega-asteroid with cracks
│       ├── player.py                 # Ship physics + power-ups + hyperspace
│       ├── powerup.py                # Shield / triple / smart pickups
│       ├── ufo.py                    # Enemy saucer
│       ├── particles.py              # Explosion debris + thrust trail
│       ├── popups.py                 # Floating score text
│       ├── shake.py                  # Camera shake
│       ├── sfx.py                    # Procedural sound effects
│       ├── music.py                  # Ambient drone music
│       ├── highscore.py              # JSON persistence (named entries)
│       ├── achievements.py           # 13 unlocks + toast queue
│       └── game.py                   # Orchestrator: state machine + HUD
├── submission/
│   ├── AsteroidCommander_source.zip           # ← THIS submits as source code
│   └── AsteroidCommander_linux_executable.zip # ← THIS is the standalone build
├── screenshots/                      # Working copy used to (re-)build the README images
├── capture_screenshots.py            # Tool to regenerate screenshots
├── full_smoketest.py                 # 36-test comprehensive smoke test
├── STSE201_ET-QP-1.pdf               # The end-term question paper
├── END_TERM_VIVA_NEW_FEATURES.md     # Focused viva guide (additions only)
├── VIVA_STUDY_GUIDE_FULL.md          # Comprehensive viva guide
└── SUBMISSION_CHECKLIST.md           # ← This file
```

---

## Last-minute steps before you submit

1. **Read both viva guides once** — minimum: `VIVA_STUDY_GUIDE_FULL.md`
   front-to-back, then the cheat-sheets in both.
2. **Run the binary once on your machine** to confirm it boots:
   ```bash
   cd end-term/prototype/dist/AsteroidCommander
   ./AsteroidCommander
   ```
3. **Upload both zips to the LMS** (or per your submission portal's
   instructions).
4. **Have these tabs open during viva**: the running game, the
   `VIVA_STUDY_GUIDE_FULL.md` file, the README.

You built this. Submit it.
