# Asteroid Commander — Full Viva Study Guide

**For:** Srihari Srinivas Kanyaboina
**Exam:** End-term, 13 May 2026, 09:30 AM

This is the **single comprehensive reference** — it merges the mid-term
study guide with everything I added for the end-term. If you only have
time to read one document, read this one. There's also a shorter "new
features only" guide (`END_TERM_VIVA_NEW_FEATURES.md`) if you've
already revised the mid-term material and just need a top-up.

---

## How to Use This Guide

1. **Tonight:** Read Parts 1–6 carefully (core concepts). Then Parts
   7–13 (the new features).
2. **Morning:** Skim Part 14 (likely viva questions). Read Part 15
   (handling unknowns).
3. **Right before:** Glance at Part 16 (cheat sheet).

---

## Part 1 — The 60-Second Pitch

> "I built **Asteroid Commander**, a single-player arcade game in
> Python using the **pygame** library. It's based on the 1979 Atari
> classic *Asteroids* — you fly a spaceship with rotation and
> inertia-based thrust, you shoot asteroids that split into smaller
> pieces when hit, and you progress through waves of increasing
> difficulty.
>
> Since the mid-term I've implemented the full feature roadmap from my
> proposal: power-ups (shield and triple-shot), an enemy UFO with
> chase-and-fire AI, procedurally generated sound effects, particle
> explosions, screen shake, a pause screen, a how-to-play overlay, and
> persistent high scores. I also added one extra mechanic I came up
> with later — my own bullets wrap around the screen and can kill me
> if they come back, with an arming window and a colour cue for
> fairness.
>
> The whole project is structured around a classic game loop at 60 FPS
> doing input, update, draw on each frame. The code is split into
> focused modules, one responsibility per file. I packaged it with
> **PyInstaller** so it runs as a standalone executable on machines
> without Python installed, and I've verified the build works."

---

## Part 2 — Python Concepts You'll Need

These are the Python features the code uses. If asked "what is X?",
answer in one sentence.

### Classes

A class is a blueprint for objects. `Player`, `Asteroid`, `Bullet`,
`UFO`, `PowerUp`, `Particle`, `Game`, `SoundLibrary`, `ScreenShake`,
and `HighScores` are all classes. Each instance has its own data
(position, velocity, etc.) and methods.

```python
class Bullet:
    def __init__(self, pos, vel):
        self.pos = pos
        self.vel = vel

    def update(self, dt):
        self.pos += self.vel * dt
```

`self` refers to the instance.

### Modules and imports

Each `.py` file is a module. `from .player import Player` imports the
`Player` class from `player.py` in the same package. `__init__.py`
makes a folder a package; `__main__.py` is the entry point for
`python -m asteroid_commander`.

### Lists and list comprehensions

`[b for b in self.bullets if b.alive]` is a list comprehension — it
builds a new list by filtering an existing one. Used everywhere to
cull dead entities.

### Type hints

Documentation only — Python doesn't enforce them. `def update(self,
dt: float) -> None:` tells a reader that `dt` is a float and the
function returns nothing.

### `from __future__ import annotations`

Lets us write `list[Bullet]` instead of `List[Bullet]` even on older
Pythons. Cosmetic.

### Keyword-only arguments (`*`)

`def __init__(self, pos, vel, *, from_player=True)`. The `*` forces
`from_player` to be passed by keyword: `Bullet(pos, vel,
from_player=False)` works, but `Bullet(pos, vel, False)` doesn't.
This prevents accidentally swapping the wrong argument.

---

## Part 3 — What is Pygame?

**Pygame** is a Python library for making 2D games. It wraps **SDL**
(Simple DirectMedia Layer), a low-level C library that handles
windows, input, sound, and 2D graphics across operating systems.

What pygame gives you:

- A **window** to draw into
- An **event queue** for keyboard/mouse input
- **Surfaces** — images/canvases you can draw on
- **Drawing primitives** — lines, circles, polygons, rectangles
- **A clock** for controlling frame rate
- **Sound playback** via `pygame.mixer` (used by `sfx.py`)
- **Vector math** via `pygame.Vector2`

### Key pygame objects in your code

| Object                              | What it is                                            |
|-------------------------------------|-------------------------------------------------------|
| `pygame.display.set_mode((w,h))`    | Creates the window, returns the screen Surface        |
| `pygame.Surface`                    | A 2D image you can draw on                            |
| `pygame.Vector2`                    | A 2D vector with built-in math                        |
| `pygame.event.get()`                | Drains pending events                                 |
| `pygame.key.get_pressed()`          | Returns the current state of every key                |
| `pygame.draw.polygon` / `circle`    | Draws shapes onto a surface                           |
| `pygame.time.Clock`                 | Regulates frame rate; gives you delta time            |
| `pygame.display.flip()`             | Shows the drawn frame on screen                       |
| `pygame.mixer.Sound`                | A playable sound clip                                 |
| `pygame.sndarray.make_sound`        | Builds a `Sound` from a numpy array                   |

---

## Part 4 — The Game Loop (THE most important concept)

If you understand the game loop, you understand 80% of game
programming.

### The pattern

```python
while True:
    dt = clock.tick(60) / 1000.0   # wait until next frame; dt = seconds since last frame
    handle_events()                # input
    update(dt)                     # physics, AI, game logic
    draw()                         # paint everything to the screen
```

Yours, from `game.py`:

```python
def run(self):
    while True:
        dt = self.clock.tick(S.FPS) / 1000.0
        self._handle_events()
        self._update(dt)
        self._draw()
```

### Why "delta time" (dt) matters

Without `dt`, a ship moving by `pos += 200` would move 12 000 px/sec on
a 60 FPS machine and 6 000 on a 30 FPS one. With `pos += vel * dt`,
velocity is **pixels per second** regardless of frame rate. This is
called *frame-rate independent* movement.

### Phases

1. **Events** — one-time things ("did the user press Space?")
2. **Update** — game state changes (move, collide, decrement timers)
3. **Draw** — paint the current state; never modify state here

---

## Part 5 — Walking Through Each File

### `settings.py` — the tuning knobs

All magic numbers in one file: window dimensions, FPS, colours, speeds,
cooldowns, particle counts, shake magnitudes, power-up drop chance, UFO
spawn interval, high-score file name. **Why one file?** Single source
of truth — when I want to tune game feel, I edit one place.

### `utils.py` — the helpers

Two functions used everywhere:

- `wrap_position(pos)` — toroidal screen wrap. If `pos.x < 0` add
  width; if `>= width` subtract it. Same for y.
- `angle_to_vector(angle_deg)` — converts compass angle (0° = up) to a
  unit vector. Uses `sin(rad), -cos(rad)` because pygame's y-axis
  points **downward**.

### `player.py` — the ship

The `Player` class. Holds position, velocity, angle, alive state,
shoot cooldown, invulnerability timer, shield boolean, triple-shot
timer.

Key methods:

- `update(dt, keys)` — reads keys, rotates, thrusts, applies friction,
  clamps speed, moves, wraps, decrements timers.
- `try_shoot()` — returns a list of 1 or 3 `Bullet` instances
  depending on whether triple-shot is active.
- `grant(kind)` — apply a power-up.
- `absorb_hit()` — consume shield if present; returns True if absorbed.
- `draw(surface, offset)` — draws the triangular ship, thrust flame,
  shield ring, triple-shot indicator dots.

Mid-term originally returned a single bullet from `try_shoot`. I
upgraded it for end-term to return a *list*, so the caller doesn't
care whether triple-shot is active.

### `bullet.py` — the projectile

Tiny class. Position, velocity, TTL, alive flag, **from_player flag**,
**arming time**.

- `update(dt)` — move, wrap, decrement TTL and arming timer.
- `is_armed_against_player()` — arming timer ≤ 0.
- `draw(surface, offset)` — yellow if disarmed player bullet, red if
  armed player bullet, magenta if UFO bullet.

### `asteroid.py` — the rocks

`Asteroid` has a stage (3, 2, 1). On creation:

- Looks up radius, score, speed range from settings.
- Picks random direction + speed if not given.
- Pre-computes a jagged vertex list once (`_build_shape`).

`split()` marks the asteroid dead and returns 0 or 2 child asteroids
one stage smaller. Stage 1 returns `[]`.

### `bullet.py`, `asteroid.py`, `ufo.py`, `powerup.py`, `player.py`, `particle.py` — entities

All take a `draw(surface, offset=(0,0))` method so screen shake works
uniformly.

### `starfield.py` — background

~120 randomly placed pixels. Pure cosmetics.

### `particles.py` — explosion debris (NEW)

`Particle` class with position, velocity, colour, TTL, max_ttl. Update
moves with slight drag; draw fades RGB by `ttl/max_ttl`.

`burst(particles, pos, count, colour)` appends `count` new particles
fanning out from `pos`.

### `shake.py` — camera shake (NEW)

`ScreenShake` holds magnitude and duration. `kick()` triggers a new
shake (stacks with whichever is bigger). `offset()` returns a random
(x,y) within the current magnitude scaled by the remaining duration.

### `sfx.py` — procedural sound effects (NEW)

`SoundLibrary` builds a small set of synthesised waveforms at startup:

- `_make_chirp` — frequency-swept sine (shoot, UFO)
- `_make_noise` — low-passed white noise with envelope (hit, death)
- `_make_arp` — short sequence of tones (power-up, wave clear)

If the mixer is stereo, mono samples are duplicated to both channels.
`play(name, volume)` is a no-op if init failed.

### `powerup.py` — pickups (NEW)

`PowerUp` is a `kind` ("shield" or "triple"), position, slow drifting
velocity, TTL of 12 s. Blinks during the last 2 s before despawning.

### `ufo.py` — enemy saucer (NEW)

`UFO` flies in from an edge with a small vertical wobble, fires at the
player's current position every `UFO_FIRE_INTERVAL` seconds. One
classmethod `spawn()` picks a random edge and direction.

### `highscore.py` — persistence (NEW)

`HighScores` loads/saves `~/.asteroid_commander_scores.json`. Top 10
entries, sorted descending. Failures are swallowed silently.

### `game.py` — the orchestrator (the big one)

The conductor. Owns everything. Knows about every other module.
Includes the state machine, wave spawner, collision resolution, HUD
drawer, menu/pause/help/game-over overlays.

**States:** `MENU`, `PLAYING`, `PAUSED`, `GAME_OVER`.

**Collision resolution order** in `_resolve_collisions`:

1. Player bullets vs asteroids (split + score)
2. Player bullets vs UFOs (kill + score)
3. Player vs asteroids (life loss, or shield absorbs)
4. Player vs UFO body
5. **Player vs armed bullets** (the new wrap-around mechanic)
6. Player vs power-ups (pickup)

### `main.py` and `__main__.py` — entry points

`main.py` is the script PyInstaller targets. `__main__.py` lets you
run `python -m asteroid_commander`. Both create a `Game()` and call
`.run()`.

---

## Part 6 — Game Mechanics Explained

### Inertia and friction

The ship's velocity is a vector. Thrust *adds to* the velocity (it
doesn't set speed directly). Each frame velocity is multiplied by 0.995
(`PLAYER_FRICTION`), so the ship drifts to a halt over a few seconds.

### Rotation

Ship has `angle` in degrees. Left/right arrows change it. Ship triangle
vertices are rotated via a 2D rotation matrix in `_ship_points`.

### Collision detection

Circle-based. Two entities collide if
`dist_squared(p1, p2) <= (r1 + r2)^2`. Squared distance avoids the
expensive square root.

### Asteroid splitting

Stage 3 → two stage 2's. Stage 2 → two stage 1's. Stage 1 → gone.
Children inherit the parent's velocity rotated slightly and sped up.

### Toroidal screen wrap

Off one edge, in the opposite edge. Implemented once in
`utils.wrap_position`, reused by every moving entity. Topologically a
torus.

### Wave progression

Wave N spawns `3 + (N-1)` large asteroids. When the field is empty for
`WAVE_CLEAR_DELAY` seconds, the next wave begins.

---

## Part 7 — The Bullet Wrap-Around Mechanic (NEW, your idea)

**The rule:** your own bullets wrap around the screen and can kill you
if they come back.

**The fairness problem:** bullets spawn at the muzzle — right on the
ship. Without protection, every shot would insta-kill.

**The fix:** each player bullet has an `arming_time` of 0.25 s during
which it can damage asteroids but **not** the player. While disarmed
the bullet draws yellow; once armed it draws red.

**Implementation:**

- `bullet.py` — `arming_time` field; `is_armed_against_player()`;
  colour switch in `draw()`
- `game.py`, step (5) of `_resolve_collisions` — checks every armed
  player bullet against the player position

```python
for bullet in self.bullets:
    if not bullet.alive:
        continue
    if bullet.from_player and not bullet.is_armed_against_player():
        continue
    if bullet.pos.distance_squared_to(self.player.pos) \
            <= (self.player.radius + bullet.radius) ** 2:
        bullet.alive = False
        if self.player.absorb_hit():
            self.sounds.play("powerup", 0.4)
        else:
            self._on_player_hit()
        return
```

---

## Part 8 — Procedural Sound Effects (NEW)

No external audio files. Sounds are synthesised at startup using numpy
and `pygame.sndarray.make_sound`.

Three primitive generators in `sfx.py`:

- **Chirp** (`_make_chirp`) — sine wave with swept frequency. Used for
  shoot and UFO.
- **Filtered noise** (`_make_noise`) — uniform random samples through
  a one-pole low-pass, then an attack–release envelope. Used for
  asteroid hit and player death.
- **Arpeggio** (`_make_arp`) — short sine tones in sequence. Used for
  power-up pickup and wave clear.

**Mono vs stereo:** I duplicate the mono channel into both stereo
channels when the mixer reports 2-channel init. That fixed the
"Array must be 2-dimensional" error I hit on first build.

**Graceful degradation:** wrapped in try/except; if mixer init fails or
numpy is missing, `play()` becomes a no-op and the game runs silently.

---

## Part 9 — Particle Explosions (NEW)

`Particle` = position + velocity + colour + TTL. Each frame:

- Move by `vel * dt`
- Apply drag (`vel *= 0.97`)
- Decrement TTL

Drawing fades the colour by `ttl / max_ttl`. Bursts are spawned at:

- Every asteroid destruction (small burst, hit-colour)
- Every UFO destruction (UFO-colour)
- Player death (large burst, red)

---

## Part 10 — Screen Shake (NEW)

`ScreenShake` holds magnitude + duration. `kick(mag, dur)` triggers a
new shake. `offset()` returns a random (x, y) within ±magnitude scaled
by remaining duration so the shake decays smoothly.

Every entity's `draw(surface, offset)` adds the offset. HUD and
overlays are drawn after the entities and don't shake.

---

## Part 11 — Pause + Help Screens (NEW)

**Pause** = a new state `STATE_PAUSED`. `_update` is gated by
`if self.state != STATE_PLAYING: return`. Press `P` to toggle.

**Help** = a `show_help` boolean toggled by `H`. Draws an overlay on
top of whatever else is on screen, listing controls and key game
elements (including the "RED BULLET" warning and the power-up icons).

Two design choices to flag:

- Help is a *boolean*, not a state, because it doesn't change the
  game's behaviour — only what's drawn on top.
- Particles and screen-shake still animate during pause; only the
  game-logic update is gated. Otherwise a paused screen looks frozen
  in a weird way.

---

## Part 12 — High-score Persistence (NEW)

JSON list of dicts in `~/.asteroid_commander_scores.json`:

```json
[{"score": 15400, "wave": 9, "ts": 1715553300},
 {"score": 8920,  "wave": 6, "ts": 1715553150}]
```

Top 10 only, sorted by score descending. `Path.home()` makes it
cross-platform. All I/O is wrapped in try/except — if it fails the
game just runs without high scores.

The menu draws the top 5; the game-over screen shows "NEW HIGH SCORE!"
or "Ranked #N on the leaderboard."

---

## Part 13 — Power-ups (NEW)

**Drop logic:** when an asteroid is destroyed, 22 % chance to drop one;
50/50 between shield and triple-shot.

**Shield:** absorbs one hit, then breaks. After absorbing, grants 1 s
of invulnerability so a follow-up collision doesn't immediately kill
the player.

**Triple-shot:** for 10 s, every `try_shoot()` returns 3 bullets in a
fan at ±12°. All three bullets are still subject to the arming-time
rule, so a triple-shot fired forward can wrap back and become three
red threats. Worth flagging in viva — it's a small consequence of the
design but a fun one.

---

## Part 14 — Likely Viva Questions + Model Answers

### Q1. "Walk me through what happens when I launch the game."
> "`main.py` imports `Game` and calls `Game().run()`. The constructor
> initialises pygame, opens a 1024×720 window, loads fonts, sets up the
> sound library, screen shake, high-score loader, and starfield. Then
> `run()` enters the main loop: tick at 60 FPS, drain events, update,
> draw. The initial state is `MENU`, so `_update` is a no-op until the
> player presses Enter."

### Q2. "Why pygame and not the listed frameworks?"
> "The brief listed Flet, PyQt, Tkinter, Kivy, PySide, and NiceGUI as
> example GUI frameworks. For a real-time game, those are the wrong
> abstraction — they're built around retained-mode widgets, not a 60
> FPS render loop. Pygame is purpose-built for 2D games, wraps SDL,
> packages cleanly with PyInstaller, and isn't in the discouraged list
> (Streamlit, Gradio, Flask). The end-term brief uses 'e.g.' which is
> non-exhaustive, and the mid-term proposal locked in pygame already."

### Q3. "How does the asteroid splitting work?"
> "Each asteroid has a stage — 3 large, 2 medium, 1 small. The `split()`
> method returns 0 or 2 children one stage smaller with the parent's
> velocity rotated slightly and sped up by 1.1–1.4×. Stage 1 returns an
> empty list. The children get appended to the game's asteroid list and
> on the next frame they're moving and drawable."

### Q4. "What's delta time and why use it?"
> "Delta time is the seconds elapsed since the last frame. I multiply
> all movement by `dt` so the game runs at the same speed regardless of
> frame rate — 200 pixels per second is 200 pixels per second whether
> the frame rate is 30 or 144 FPS."

### Q5. "How does the bullet-wrap kill mechanic work?"
> "When a player fires a bullet, it gets an `arming_time` of 0.25 s.
> While that's counting down the bullet can damage asteroids but not
> the player, and it draws yellow. Once it expires the bullet draws red
> and step (5) of `_resolve_collisions` will check it against the
> player's position. If it collides and the player isn't shielded or
> invulnerable, the player loses a life."

### Q6. "How do you generate sounds without audio files?"
> "I synthesise short waveforms at startup using numpy. For example,
> the shoot sound is a sine chirp sweeping from 880 Hz to 220 Hz over
> 80 milliseconds with an exponential decay envelope. I convert the
> float samples to 16-bit signed integers and hand them to
> `pygame.sndarray.make_sound`, which returns a regular
> `pygame.mixer.Sound`."

### Q7. "Walk me through the collision resolution order."
> "Six passes: (1) player bullets vs asteroids — score + split; (2)
> player bullets vs UFOs — score + destroy; (3) player vs asteroids —
> shield-absorb or life-loss; (4) player vs UFO body; (5) player vs
> armed bullets (own wrapped bullets or UFO bullets); (6) player vs
> power-ups. The order matters because some collisions affect state
> the others read."

### Q8. "How is screen shake implemented?"
> "A `ScreenShake` object holds a magnitude and a duration. `kick()`
> triggers a new shake. Each frame I call `offset()` which returns a
> random (x,y) whose range decays with remaining duration. I pass that
> offset to every entity's `draw()` method. The HUD doesn't shake
> because it's drawn after the entities."

### Q9. "How would you add a new power-up?"
> "Three steps. (1) Add the name to `POWERUP_TYPES` in `settings.py`,
> and a draw glyph branch in `powerup.py`. (2) Add the state flag and
> behaviour to `Player` — store the timer in `update`, consume it where
> relevant. (3) Add a HUD line in `_draw_hud` if it needs a status
> indicator. That's it — the drop, pickup, and collision plumbing is
> already generic."

### Q10. "What happens to high scores if the JSON file is corrupted?"
> "`HighScores._load` wraps the read in a try/except for `OSError` and
> `JSONDecodeError`. If parsing fails, it returns an empty list and
> the game runs with no leaderboard — no crash, no error message."

### Q11. "How would you add sound on Linux without audio hardware?"
> "It already handles that. `SoundLibrary.__init__` wraps
> `pygame.mixer.init` in try/except. If it fails, `_enabled` stays
> False and every `play()` call becomes a no-op. The game runs
> silently."

### Q12. "How is the UFO 'AI' implemented?"
> "It's not really AI — it's a periodic shooter. The UFO has a fixed
> horizontal velocity and small vertical wobble. Every 2.2 seconds it
> takes the player's current position and fires a bullet aimed at it.
> The bullet is slower than the player's bullets, so a moving player
> can dodge."

### Q13. "What about packaging? How do I distribute this?"
> "I use PyInstaller with a `.spec` file. Running `pyinstaller
> AsteroidCommander.spec` produces `dist/AsteroidCommander/` — a
> folder containing the launcher binary and all bundled dependencies.
> The user can zip and ship that folder; the target machine doesn't
> need Python or numpy installed. I've tested the produced binary
> launches and runs."

### Q14. "Why no boss asteroid or adaptive music — those were in the
proposal?"
> "Both were marked as stretch items in my proposal. I prioritised the
> features that would make the strongest single-day impact — power-ups,
> UFO, sound, particles, high scores — over more bespoke content like
> a boss that needs balancing and unique art. I'd rather ship a polished
> reduced scope than half-finished maximalism."

### Q15. "Show me a feature in the code right now."
*Open the relevant file and read the relevant function out loud. This
is fine — examiners want to see you can navigate the codebase.*

### Q16. "What was the hardest thing about the end-term work?"
*Be honest — examiners can smell rehearsed answers.*
> "The bullet-wrap-kills-player mechanic took the most iteration to
> tune. I had to add the arming time, the colour change, and a clean
> integration into the collision resolution order without breaking the
> existing player-vs-asteroid path. Also, getting the mono-to-stereo
> conversion right in the sound module — I hit a runtime error on
> first build that I tracked back to the mixer's actual init format."

### Q17. "Does this run on Windows / macOS?"
> "The Python source runs on any OS — pygame is cross-platform. The
> PyInstaller binary I shipped is Linux-only because PyInstaller can
> only target the OS it runs on. To produce a Windows .exe I'd need
> to run `pyinstaller AsteroidCommander.spec` on a Windows machine."

---

## Part 15 — How to Handle Questions You Don't Know

1. **Buy a few seconds.** "Let me think about that for a moment."
2. **Reason out loud.** Trace the logic verbally.
3. **Refer to the code.** Open the file and read it.
4. **Convert "I don't know" into "Let me show you."** Never just say
   "I don't know" — pair it with "but I'd find out by..." or "the
   related thing I do know is..."
5. **Admit gaps when real.** "I haven't dug into that — it's something
   I'd want to read up on after the exam."

Things to never claim:

- That you wrote something you don't fully understand. If asked "what
  does this line do?" and you don't know, say so. "That's a pygame
  method I used because the docs suggested it — let me read it now to
  refresh."
- That a feature is more complete than it is. If the proposal said
  "stretch", say "stretch".

---

## Part 16 — Cheat Sheet (last-minute revision)

**60-second pitch:** Asteroids-style game in Python with pygame.
Inertia ship, splitting rocks, waves. End-term added: bullet-wrap
kills player, shield + triple-shot power-ups, UFO with chase-fire AI,
procedural sounds (numpy → sndarray), particles, screen shake, pause,
help overlay, JSON high scores. PyInstaller binary verified.

**Game loop:** `clock.tick → events → update → draw`.

**dt:** seconds per frame; multiply movement by dt for frame-rate
independence.

**Why pygame:** purpose-built for 2D games; wraps SDL; not in the
discouraged list (Streamlit/Gradio/Flask); the mid-term proposal locked
this choice already.

**State machine:** MENU → PLAYING → PAUSED → PLAYING → GAME_OVER →
PLAYING.

**Collision passes (game.py `_resolve_collisions`):**
1. player bullets vs asteroids
2. player bullets vs UFOs
3. player vs asteroids
4. player vs UFO body
5. player vs armed bullets ← new
6. player vs power-ups ← new

**Bullet arming:** 0.25 s after fire; yellow → red; red bullets can
kill player. Implemented in `bullet.py`.

**SFX:** numpy synthesis → 16-bit PCM → `pygame.sndarray.make_sound`.
Stereo duplication when mixer is 2-channel. Silent fallback if init
fails.

**Particles:** fade by `ttl / max_ttl`; drag of 0.97 per frame.

**Shake:** `kick(mag, dur)`; `offset()` returns decaying random (x,y).

**Pause:** new state; `_update` gated by state check.

**High scores:** JSON in `~/.asteroid_commander_scores.json`; top 10.

**Power-ups:** 22 % drop chance; 50/50 shield vs triple. Shield
absorbs 1 hit + 1 s invuln. Triple = 3 bullets at ±12° for 10 s.

**UFO:** spawns wave 2+, fires every 2.2 s at player position, worth
200 points.

**Packaging:** `pyinstaller AsteroidCommander.spec` →
`dist/AsteroidCommander/`. Binary verified on Linux.

**No datasets:** all visuals are pygame primitives; sounds are
procedurally generated; only third-party deps are pygame and numpy.

---

## Final Tips

- **Have the prototype open and ready to demo.** Both the source
  (run `python main.py`) and the built binary
  (`dist/AsteroidCommander/AsteroidCommander`).
- **Show off the new mechanic.** Fire, wait for the bullet to wrap,
  let it kill you — the examiner will smile.
- **Have the proposal PDF and the README open** in tabs in case you
  need to point to specific sections.
- **Speak slowly.** Examiners interpret slow as confident.
- **It's OK to say** "I made trade-offs to ship on time." That's
  mature engineering.

You built this. Go pass.

— Srihari

---

# Appendix A — Additional Polish Features (extra batch)

After the initial end-term build, I added a second pass of polish
features. None of them changes the core game, but together they lift
UI/UX and add a few new gameplay layers. Read this appendix as
*augmentations* to the parts above — every prior question and answer
still holds.

## A1 — Boss asteroid (every 5 waves)

**What:** at waves 5, 10, 15, … a mega-rock spawns alongside a
reduced count of regular asteroids. Has visible HP, takes multiple
hits, shatters into four large asteroids on death, always drops a
smart-bomb.

**Where:** `boss.py` — a new `BossAsteroid` class (not a subclass of
`Asteroid` because the lifecycle is different). `game.py` keeps a
`self.bosses` list, gates wave-clear on both lists being empty, and
has a dedicated `_on_boss_killed` event handler.

**Likely Q:** "Why a separate class?" → different lifecycle (HP bar,
custom shatter, special drop). Cleaner than a flag-heavy `Asteroid`.

## A2 — Smart-bomb power-up

**What:** third power-up type. Press `B` to clear the screen of
asteroids and UFOs (which also generates the right particle bursts +
score). Bosses take 3 HP damage. You can stockpile bombs; the HUD
shows the count.

**Where:** `Player.smart_bombs`, `Player.try_smart_bomb`; `game.py`
`_detonate_smart_bomb`.

**Likely Q:** "Does the smart bomb give you combo multiplier?" → Yes
— every kill routes through `_bump_combo`. A well-timed bomb is a
huge combo chain.

## A3 — Hyperspace jump

**What:** press `X` to teleport to a random screen position with a
6-second cooldown. Brief invulnerability after landing. Risk: you
might land on an asteroid.

**Where:** `Player.try_hyperspace`. HUD shows the cooldown bar.

## A4 — Combo / multiplier system

**What:** chain kills within 2 s; multiplier rises from x1 to x8.
Decay bar shown in the HUD.

**Where:** `Game._bump_combo`, called wherever a kill happens (bullet
vs asteroid, bullet vs UFO, boss death). Score-add uses
`asteroid.score_value * multiplier`.

**Likely Q:** "Why cap at x8?" → Higher caps dominate balance and
turn the game into pure combo-chasing.

## A5 — Hit-stop on big impacts

A `self.hit_stop` timer on `Game`. Big asteroid death sets it to
0.08 s; boss death to 0.18 s. `_update` returns early while it's
running. Visuals (particles, shake) continue. Makes impacts feel
weighty.

## A6 — Damage flash

Full-screen red tint when the player takes a hit. Alpha proportional
to remaining `flash_time`. Single alpha-blit on top of the world.

## A7 — Wave-start banner

Large fading "WAVE N" / "WAVE N — BOSS!" text. Implemented with a
`wave_banner` countdown timer; alpha fades in then out.

## A8 — Nebula background

`Starfield._paint_nebula` pre-renders three soft tinted blobs into
the background surface. Uses regular alpha-blending (additive was
tried first; it blew out the screen). Drawn into a single surface so
per-frame cost is one blit.

## A9 — Animated menu

`Game._menu_asteroids` is a small list of `Asteroid` instances that
update every frame regardless of state. Menu now feels alive instead
of static.

## A10 — Asteroid trail debris + ship thrust trail

Small chance per asteroid per frame of spawning a faint grey debris
particle. The ship spawns orange thrust particles continuously when
thrusting, timed by `Player.thrust_emit_due()`. Both share the
existing `Particle` class.

## A11 — Refreshed HUD

- Combo `x#` + decay bar
- BEST score line
- Status chips for SHIELD / TRIPLE / BOMB / HYPER with their own
  progress bars
- Bottom hint bar (`X warp   B bomb   P pause   H help`)

The `_draw_status_chip` helper is generic — text + a small bar — and
reused for every power-up display.

## A12 — End-of-run stats

`RunStats` (with `__slots__`) on the `Game` tracks asteroids
destroyed, UFOs destroyed, bosses destroyed, shots fired, shots hit
(for accuracy), max combo, time alive, power-ups collected. Six rows
shown on the game-over screen with labels and values.

## A13 — Named high scores + name entry

`HighScores` now stores `name` per entry. On a new top score the game
enters `STATE_NAME_ENTRY` and lets the player type up to 8 characters
(uppercase, backspace, blinking cursor). Enter commits; Esc cancels
to "PLAYER".

## A14 — Achievements (13 unlocks)

New module `achievements.py`. Stores unlocked keys in
`~/.asteroid_commander_settings.json`. When an event triggers
`notify(key)` and the key is new, a toast goes into a pending queue.
The HUD pops one at a time, shows it for 4 seconds with fade. Menu
shows the `unlocked/total` counter.

## A15 — Death-ghost replay

`Player.position_history` is a deque (length 75) that records
`(x, y, angle)` every frame. On death the deque is copied to
`Game.ghost_trail`, and on game-over the HUD animates a fading dot
trail along it.

**Likely Q:** "Is this a full replay?" → No, just the player's
positions. Real replay would need every input or full-state-per-frame
recording. This is a stylistic flourish at the right scope.

## A16 — New cheat-sheet additions

- **Boss every 5 waves** — `BOSS_WAVE_INTERVAL = 5`. HP scales with
  wave. Shatters into 4 stage-3 asteroids + drops a smart-bomb.
- **`X` hyperspace** — random teleport, 6-second cooldown.
- **`B` smart bomb** — clears screen; damages boss by 3.
- **Combo x1–x8** — 2-second window between hits.
- **Achievements** — JSON in `~/.asteroid_commander_settings.json`,
  separate from high scores.
- **Death-ghost trail** — last 75 frames replayed after game-over.

## A17 — Updated viva demo plan

Boot the binary → menu (leaderboard, achievement counter) → start
→ thrust + fire + show splitting → wait for power-up → press `H`
to walk through new features → press `X` for hyperspace → stack a
combo → kill an asteroid → reach wave 5 to show the boss → die to
showcase the stats screen + death-ghost trail. The bullet-wrap kill
is the highest-impact single demo moment.

---

# Appendix B — Final polish pass (Tier S + Tier A)

Late in development I added another twelve UI / gameplay polish
items. Mention these naturally when you see the examiner notice them
during the demo — they're all visible inside 30 seconds of play.

## B1 — Score popups (`popups.py`)

Floating "+N x M" text spawns at every kill site and drifts up,
fading. Every score-add now goes through `Game._award_score(base,
multiplier, where, colour)` — a single chokepoint that updates the
score, queues a popup, and tags the popup colour by kill type (white
for asteroids, pink for UFO, red for boss, purple for smart-bomb).

## B2 — Life icons in the HUD

Instead of `LIVES 3`, the HUD draws three small triangle ship icons
on the right. Lost slots are greyed outlines so the player can see
the original life count. Implemented in `_draw_life_icons`.

## B3 — Bullet trails

Each bullet drops a short particle every ~40 ms (using `Bullet.trail_emit_due`).
The trail colour matches the bullet's current draw colour — wrapping
red bullets leave red streaks, friendly yellow bullets leave yellow.

## B4 — Low-life vignette

When `lives == 1`, a pulsing red glow draws around the screen edges
at ~1.4 Hz. Five alpha-blended border rectangles, intensity from 0.4
to 1.0 of base alpha. Pure tension cue. Implemented in
`_draw_low_life_vignette`.

## B5 — Boss warning banner

Boss waves no longer spawn the boss immediately. Instead they set
`boss_warning_time = 2.0`, suppress the regular wave banner, and
show a flashing "WARNING - BOSS APPROACHING" plate. When the timer
hits zero the actual boss spawns. Implemented in `_draw_boss_warning`
+ the warning branch in `_update`.

## B6 — Menu demo

The title screen now hosts an autopilot ship that drifts around
firing bullets. Built with `_update_menu_demo` / `_draw_menu_demo_ship`.
Adds ambient motion behind the title without affecting the actual
game state.

## B7 — Combo level-up burst

When the combo crosses x4 / x6 / x8, a small pink particle burst
pops at the player's position. Added to `_bump_combo`.

## B8 — Asteroid colour variants

`Asteroid.__init__` picks one of four palettes (classic grey, icy
blue, rusty brown, basalt) at random, driving its fill, outline, and
crater shades. The field looks varied rather than monochrome.

## B9 — Subtle camera follow

`self.camera_offset` is lerped toward `player.vel * 0.04` each frame.
The render offset subtracts it from the world position, so the world
parallaxes *against* the ship's motion. Magnitude is bounded — at
top speed only ~17 px of offset.

## B10 — Reload ring around the ship

While the player's shoot cooldown is active (under 180 ms) an orange
arc renders around the ship showing how much of the cooldown remains.
Drawn in `_draw_reload_ring` before the player so the ring sits
behind the hull.

## B11 — Score-insert animation

On game-over the FINAL SCORE line scales down from 1.6× to 1.0× and
fades in over ~0.6 s. Pure flourish, via `pygame.transform.smoothscale`.

## B12 — Ambient procedural music

`music.py` synthesises a 4-second drone at startup (two detuned sines
+ slow tremolo + subtle fifth, fade-in / fade-out for seamless loop),
hands it to `pygame.sndarray.make_sound`, and plays it looped. Volume
nudges up per wave. Silent fallback if numpy or mixer init fails.

## Likely viva questions for the polish pass

**"Why a separate file for score popups?"** Two reasons. One, the
popup's behaviour (drift up, decelerate, fade) is unique. Two, it
keeps the Game class from growing further — `game.py` already
orchestrates a lot.

**"How do you keep the camera follow from breaking the wrap?"** The
offset magnitude is tiny — capped near 17 px at top speed. The
toroidal wrap kicks in at the screen edges, and the offset never
moves an entity outside the wrap window.

**"What happens if the menu demo bullet wraps and 'hits' the demo
ship?"** Nothing — the demo bullets and ship aren't in the collision
pipeline; they're rendered for atmosphere only. The actual game
state isn't running.

**"Why generate music procedurally and not just play a file?"** Same
reason as SFX — the brief forbids datasets, and runtime synthesis
keeps every external asset out of the bundle. Also makes the executable
smaller.

**"How is the reload ring drawn?"** Using `pygame.draw.arc` with an
angle range proportional to the remaining cooldown. The arc starts at
12 o'clock and sweeps clockwise as the cooldown fraction decreases.

## Cheat-sheet addendum

- Score popups go through `_award_score(base, mult, where, colour)`
- Life icons = small triangles via `_draw_life_icons`
- Trails: `Bullet.trail_emit_due()` every 40 ms
- Vignette: triggered by `lives == 1`
- Boss warning: 2 s pre-spawn flashing plate, suppresses wave banner
- Menu demo: autopilot ship + bullets behind the title
- Combo burst: at x4, x6, x8
- 4 asteroid palettes picked at spawn
- Camera follow: `±~17 px` parallax against ship velocity
- Reload ring: orange arc, drawn before the player sprite
- Score-insert: scale 1.6→1.0 + alpha 0→1 over 0.6 s
- Music: 4 s synth loop, volume scales with wave


