# Asteroid Commander — Viva Study Guide

**For:** Srihari Srinivas Kanyaboina
**Submission:** Mid-term, 22 April 2026

This guide assumes you're starting from zero. Read it once tonight, skim again in the morning. By the end you should be able to answer any reasonable viva question without scrambling.

---

## How to Use This Guide

1. **Tonight:** Read Parts 1–6 carefully. These are the core concepts.
2. **Morning:** Skim Parts 7–9. Read Part 10 (likely questions) twice — out loud is best.
3. **Right before the viva:** Glance at Part 12 (cheat sheet).
4. **In the viva:** Stay calm. Use Part 11's strategies if you get stuck.

---

## Part 1 — The 60-Second Pitch

If the examiner says **"Tell me about your project"**, say something like this:

> "I built **Asteroid Commander**, a single-player arcade game in Python using the **pygame** library. It's based on the 1979 Atari classic *Asteroids* — you fly a spaceship that has rotation and inertia-based thrust, you shoot asteroids that split into smaller pieces when hit, and you progress through waves of increasing difficulty.
>
> The whole project is structured around a **classic game loop** that runs at 60 frames per second, doing input, update, and draw on each frame. I split the code into focused modules — one for the player, one for asteroids, one for bullets, one main orchestrator — so each file has one responsibility.
>
> I packaged it with **PyInstaller** so it runs as a standalone executable on machines without Python installed. For the end-term I'm planning to add power-ups, enemy UFOs with AI, sound effects, and persistent high scores."

**Practice this 4–5 times out loud.** It needs to sound natural, not memorised.

---

## Part 2 — Python Concepts You'll Need

These are the Python features your code uses. If asked "what is X?", answer in one sentence.

### Classes

A class is a blueprint for creating objects. `Player`, `Asteroid`, `Bullet`, and `Game` are all classes. Each instance has its own data (position, velocity, etc.) and methods (functions that operate on that data).

```python
class Bullet:
    def __init__(self, pos, vel):    # constructor — runs when you create one
        self.pos = pos                # store position on this instance
        self.vel = vel                # store velocity on this instance

    def update(self, dt):             # method — operates on this instance
        self.pos += self.vel * dt
```

`self` refers to the instance — Python's way of saying "the specific object this method is called on."

### Modules and imports

Each `.py` file is a module. You bring code from one module into another with `import`:

```python
from .player import Player           # import Player class from player.py
from . import settings as S          # import the whole settings module, alias S
```

The `.` means "from this package" (the `asteroid_commander` folder). `__init__.py` is the file that makes a folder into a package.

### Lists and list comprehensions

`self.bullets = []` creates an empty list. `self.bullets.append(b)` adds to it.
`[b for b in self.bullets if b.alive]` is a **list comprehension** — a compact way to build a new list by filtering an existing one.

### Type hints

`def update(self, dt: float) -> None:` is just documentation that says "dt is a float, this returns nothing." Python doesn't enforce them — they're for humans and tools to read.

### `__init__.py` and `__main__.py`

- `__init__.py` makes a folder a package so Python can import from it.
- `__main__.py` is the entry point used when you run `python -m asteroid_commander`.

### `from __future__ import annotations`

A small tweak that lets you write `list[Bullet]` instead of `List[Bullet]` in older Pythons. Cosmetic.

---

## Part 3 — What is Pygame?

**Pygame** is a Python library for making 2D games. It's a wrapper around **SDL** (Simple DirectMedia Layer), a low-level C library that handles windows, input, sound, and 2D graphics across operating systems.

What pygame gives you:

- A **window** to draw into
- An **event queue** for keyboard/mouse input
- **Surfaces** — images/canvases you can draw on
- **Drawing primitives** — lines, circles, polygons, rectangles
- **A clock** for controlling frame rate
- **Sound playback** (we don't use this yet)

### Key pygame objects in your code

| Object                              | What it is                                            |
|-------------------------------------|-------------------------------------------------------|
| `pygame.display.set_mode((w,h))`    | Creates the window, returns the screen Surface        |
| `pygame.Surface`                    | A 2D image you can draw on (the screen is one)        |
| `pygame.Vector2`                    | A 2D vector with built-in math (add, scale, rotate)   |
| `pygame.event.get()`                | Drains pending events (key presses, quit, etc.)       |
| `pygame.key.get_pressed()`          | Returns the current state of every key                |
| `pygame.draw.polygon` / `circle`    | Draws shapes onto a surface                           |
| `pygame.time.Clock`                 | Regulates frame rate; gives you delta time            |
| `pygame.display.flip()`             | Shows the drawn frame on screen                       |

---

## Part 4 — The Game Loop (THE most important concept)

If you understand the game loop, you understand 80% of game programming.

### The pattern

```python
while True:
    dt = clock.tick(60) / 1000.0   # wait until next frame; dt = seconds since last frame
    handle_events()                # input
    update(dt)                     # physics, AI, game logic
    draw()                         # paint everything to the screen
```

**Every game in existence does some version of this.** Yours is in `game.py`:

```python
def run(self):
    while True:
        dt = self.clock.tick(S.FPS) / 1000.0   # FPS = 60
        self._handle_events()
        self._update(dt)
        self._draw()
```

### Why "delta time" (dt) matters

Suppose your ship moves at 200 pixels per second. If you write `pos += 200`, then on a fast computer it'll move 12,000 px/sec (60 FPS) and on a slow one 6,000 px/sec (30 FPS).

The fix is to multiply by `dt` (the actual time elapsed):

```python
self.pos += self.vel * dt
```

Now movement is **frame-rate independent** — 200 px/sec is 200 px/sec on any hardware. This is one of the questions most likely to come up.

### The three phases in detail

1. **Events** — *one-time* things. "Did the user press Space?" "Did they close the window?"
2. **Update** — game state changes. Move things, check collisions, decrement timers.
3. **Draw** — paint the current state. Don't change state during draw.

This separation matters. If you mix update logic into draw, the game becomes inconsistent.

---

## Part 5 — Walking Through Each File

Read this part most carefully. The examiner can open any file and ask "what does this do?"

### `settings.py` — the tuning knobs

All the numbers that control game feel live here:

- `SCREEN_WIDTH = 1024`, `FPS = 60` — window and frame rate
- `PLAYER_ROT_SPEED = 220` — degrees per second the ship rotates
- `PLAYER_ACCEL = 260` — pixels/sec² that thrust adds to velocity
- `PLAYER_FRICTION = 0.995` — velocity is multiplied by this each frame (slightly less than 1, so the ship gradually slows)
- `BULLET_SPEED = 620` — pixels per second
- `ASTEROID_SIZES = {3: (46, 20, (40, 90)), …}` — for each stage: radius, score value, speed range

**Why one file?** Single source of truth. When I want to tune game feel, I edit one place. Easy to defend in viva: "centralised constants, single source of truth."

### `utils.py` — the helpers

Two functions everything else uses.

**`wrap_position(pos)`** — implements **toroidal screen wrap**. If you fly off the right edge, you appear on the left. If `pos.x < 0`, add screen width; if `pos.x >= screen width`, subtract it. Same for y.

```python
if pos.x < 0:
    pos.x += SCREEN_WIDTH
elif pos.x >= SCREEN_WIDTH:
    pos.x -= SCREEN_WIDTH
```

"Toroidal" means topologically a torus (donut) — opposite edges are connected.

**`angle_to_vector(angle_deg)`** — converts a compass angle (0° = up) into a unit direction vector.

```python
def angle_to_vector(angle_deg):
    rad = math.radians(angle_deg)
    return pygame.Vector2(math.sin(rad), -math.cos(rad))
```

The `-cos` for y is because pygame's y-axis points **downward** (not up like in math class).

### `player.py` — the ship

The `Player` class. Responsibilities:
- Hold position, velocity, angle
- Rotate when left/right held
- Apply thrust along the angle when up held
- Apply friction every frame
- Spawn bullets with cooldown
- Track invulnerability after respawn (the "blink")
- Draw itself as a triangle, with a flame when thrusting

The key bits:

```python
def update(self, dt, keys):
    if keys[pygame.K_LEFT] or keys[pygame.K_a]:
        self.angle -= S.PLAYER_ROT_SPEED * dt
    if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
        self.angle += S.PLAYER_ROT_SPEED * dt

    self.thrusting = keys[pygame.K_UP] or keys[pygame.K_w]
    if self.thrusting:
        self.vel += angle_to_vector(self.angle) * S.PLAYER_ACCEL * dt

    self.vel *= S.PLAYER_FRICTION       # friction
    if self.vel.length_squared() > S.PLAYER_MAX_SPEED ** 2:
        self.vel.scale_to_length(S.PLAYER_MAX_SPEED)  # speed cap

    self.pos += self.vel * dt
    wrap_position(self.pos)
```

**Why `length_squared()` instead of `length()`?** Computing a square root is expensive. Comparing squared values gives the same answer without it. Tiny optimisation, but a nice thing to mention if asked.

**Why blink during invulnerability?** Visual cue that the player can't be hit. Hidden every other 0.1 seconds: `if int(self.invuln * 10) % 2 == 0: return` (skips the draw).

### `bullet.py` — the projectile

A tiny class. A `Bullet` has a position, a velocity, and a time-to-live (`ttl`). Each frame:
- Move by `vel * dt`
- Wrap position
- Decrement `ttl`; if it hits zero, mark `alive = False` so the game culls it next pass

The bullet inherits the ship's velocity at firing time:

```python
return Bullet(muzzle, direction * BULLET_SPEED + self.vel)
```

So if you're already moving forward fast, your bullets are even faster. Realistic and feels right.

### `asteroid.py` — the rocks

`Asteroid` has a stage (3, 2, or 1 — large, medium, small). On creation it:

- Looks up its radius, score value, and speed range from settings
- Picks a random direction and speed if not provided
- Generates a **jagged silhouette** by walking around a circle and adding random radial jitter (this is `_build_shape`)

The interesting method is `split()`:

```python
def split(self):
    self.alive = False
    if self.stage <= 1:
        return []
    children = []
    for _ in range(2):
        spread = random.uniform(-0.6, 0.6)
        new_vel = self.vel.rotate_rad(spread) * random.uniform(1.1, 1.4)
        children.append(Asteroid(self.pos, stage=self.stage - 1, vel=new_vel))
    return children
```

When a stage-3 (large) is shot, it returns two stage-2 (medium) asteroids. When stage-2 is shot, two stage-1 (small). When stage-1 is shot, returns `[]` — gone for good. Children get the parent's velocity, rotated slightly and sped up — which is what gives the "shatter" look.

### `starfield.py` — background

Just draws ~120 random pixels at start. Pure cosmetics. Could be removed and the game would still work — useful framing if asked "what could you cut?"

### `game.py` — the orchestrator (the big one)

This is the conductor. It:

- Initialises pygame
- Owns the player, the bullets list, the asteroids list, score, lives, wave number
- Holds the **state** — `STATE_MENU`, `STATE_PLAYING`, `STATE_GAME_OVER`
- Runs the `while True` loop, calling `_handle_events`, `_update`, `_draw`
- Spawns new waves
- Resolves collisions
- Renders the HUD and overlay screens

The collision routine:

```python
def _resolve_collisions(self):
    for bullet in self.bullets:
        if not bullet.alive:
            continue
        for asteroid in self.asteroids:
            if not asteroid.alive:
                continue
            if asteroid.collides_with(bullet.pos, bullet.radius):
                bullet.alive = False
                self.score += asteroid.score_value
                self.asteroids.extend(asteroid.split())
                break

    if self.player.is_vulnerable():
        for asteroid in self.asteroids:
            if asteroid.collides_with(self.player.pos, self.player.radius):
                self._on_player_hit()
                break
```

Two passes: bullets vs asteroids, then player vs asteroids. After collision, dead entities are filtered out:

```python
self.bullets = [b for b in self.bullets if b.alive]
self.asteroids = [a for a in self.asteroids if a.alive]
```

### `main.py` and `__main__.py` — entry points

`main.py` is the script PyInstaller targets. `__main__.py` lets you run `python -m asteroid_commander`. Both just create a `Game()` and call `.run()`.

---

## Part 6 — Game Mechanics Explained

### Inertia and friction

In real physics, an object in motion stays in motion. Asteroids' ship works the same way. When you press thrust, you're **adding to your velocity vector** — not setting your speed.

```python
self.vel += angle_to_vector(self.angle) * ACCEL * dt
```

When you let go of thrust, the velocity stays. To keep the game playable, we apply friction:

```python
self.vel *= 0.995
```

Each frame, velocity is 99.5% of what it was. That gives the ship a sense of inertia without floating forever.

### Rotation

The ship has an `angle` (degrees, 0 = up). Left/right arrows change it. When we draw the ship, we rotate the triangle's three vertices using a **2D rotation matrix**:

```
new_x = old_x * cos(θ) - old_y * sin(θ)
new_y = old_x * sin(θ) + old_y * cos(θ)
```

This is in `_ship_points()` in `player.py`. You don't need to memorise the formula — just know that's what's happening.

### Collision detection (circle-based)

Every entity (player, asteroid, bullet) has a `radius`. Two circles overlap when the distance between their centres is less than the sum of their radii:

```python
def collides_with(self, other_pos, other_radius):
    return self.pos.distance_squared_to(other_pos) <= (self.radius + other_radius) ** 2
```

Again, `distance_squared` instead of `distance` to avoid a square root.

**Q: Why circles instead of pixel-perfect?** Cheap to compute, "close enough" feel for an arcade game. Pixel-perfect collision would mean comparing every pixel of two sprites — overkill at this scale.

### Asteroid splitting

Already covered in Part 5. Key points:

- Each large rock yields 2 mediums; each medium yields 2 smalls; smalls vanish.
- Children get the parent's velocity, rotated a bit and sped up.
- Spreading the children apart visually emphasises the "shatter" feel.

### Wave progression

```python
STARTING_WAVE_COUNT = 3
WAVE_INCREMENT = 1
```

Wave 1 spawns 3 large asteroids. Each subsequent wave adds 1 more. After all asteroids are destroyed, wait `WAVE_CLEAR_DELAY` (1.5 seconds), then spawn the next wave.

The detection is in `_update`:

```python
if not self.asteroids:
    self.wave_timer += dt
    if self.wave_timer >= S.WAVE_CLEAR_DELAY:
        self._spawn_wave()
```

---

## Part 7 — The State Machine

A "state machine" sounds fancy but it's just a variable that says what mode the game is in. We have three:

```python
STATE_MENU      = "menu"
STATE_PLAYING   = "playing"
STATE_GAME_OVER = "game_over"
```

The transitions:

- App starts → `MENU`
- Press Enter at menu → `PLAYING`
- Lose all lives during play → `GAME_OVER`
- Press Enter at game-over → `PLAYING` (with a fresh run)

In each state, `_update` and `_draw` behave differently. For example, `_update` only runs game logic when `state == PLAYING`; in MENU and GAME_OVER it does nothing — the game pauses while still drawing the title or game-over screen.

If asked "why a state machine?" — because each state has its own input handling, its own drawing, and its own update logic, and a single variable cleanly says which one is active. Adding new states (pause, settings) is then a matter of adding a constant and a branch.

---

## Part 8 — PyInstaller Packaging

### What it does

PyInstaller bundles your Python code, the Python interpreter itself, and all dependencies (like pygame) into a single folder that runs as a standalone application. The user doesn't need Python installed.

### How you use it

```bash
pip install pyinstaller
pyinstaller AsteroidCommander.spec
```

The `.spec` file describes:

- The entry script (`main.py`)
- Hidden imports (modules pygame uses that PyInstaller can't auto-detect)
- Excluded modules (tkinter, http, etc., which we don't use — keeps the bundle small)
- Output name and console mode (`console=False` so no terminal opens on Windows)

Output goes to `dist/AsteroidCommander/`. Zip that folder, give it to anyone, they double-click `AsteroidCommander` and play.

### What you can say in viva

> "PyInstaller was the most natural choice because there's a lot of prior art for the pygame + PyInstaller combination, and pygame's own docs recommend it. I've already verified the build works on my machine, so the packaging requirement is satisfied. The end-term work will mostly be wrapping the output folder in a one-click installer using Inno Setup on Windows or Briefcase for macOS."

---

## Part 9 — Framework Justification (be ready to defend)

The examiner will probably ask **"why pygame?"** Be ready.

### Strong answer (memorise the logic, not the words)

> "The brief listed Flet, PyQt, Tkinter, Kivy, PySide, and NiceGUI as example **GUI frameworks**, and explicitly allowed others as long as I'm aware of what I'm using. For a real-time game, none of those listed options is an ideal fit — they're built for forms-and-widgets applications, not for a 60 FPS render loop.
>
> Pygame is purpose-built for 2D games. It wraps SDL, the same low-level library that powers many indie titles and even a few Valve games. It gives me direct access to a per-frame event-poll, surface-blit, and frame-timer cycle — exactly what a game loop needs. It's also lightweight: one `pip install`, no Qt binaries or web runtime.
>
> Crucially, pygame is **not** in the discouraged list (Streamlit, Gradio, Flask) because it's not a web framework. So I'm honouring the brief while picking the right tool for the job."

### Quick rejections of each alternative

| Framework             | Why I rejected it                                                                  |
|-----------------------|------------------------------------------------------------------------------------|
| **Tkinter**           | Built into Python but retained-mode (widgets); awkward at 60 FPS.                  |
| **PyQt / PySide**     | Can host games via QGraphicsView but Qt is a heavy install; ergonomics poor.       |
| **Kivy**              | Capable, but designed touch-first for mobile; heavier than needed for desktop.     |
| **Flet / NiceGUI**    | Render through a browser — input latency is bad for twitch reflex games.           |
| **Streamlit/Gradio/Flask** | Web frameworks for dashboards / forms / APIs. The brief told us to avoid these. |

### The "no datasets" defence

If asked: *"I drew everything with pygame's primitives — lines, polygons, circles. The asteroid silhouettes are computed at spawn with random vertex jitter, the ship is a triangle, the bullets are circles. There are no images, no JSON files, no external data of any kind. The only thing I import from outside the standard library is pygame itself."*

---

## Part 10 — Likely Viva Questions + Model Answers

These are the questions I think are most likely. Read each model answer aloud and put it in your own words.

### Q1. "Walk me through what happens when I launch the game."

> Python runs `main.py`, which imports the `Game` class and calls `Game().run()`. The `Game.__init__` initialises pygame, opens a 1024×720 window, loads fonts, creates the starfield, and resets the run state. `run()` enters an infinite loop: tick the clock at 60 FPS, drain events, call `_update(dt)`, call `_draw()`. Initially the state is MENU, so `_update` is a no-op and `_draw` shows the title screen. When I press Enter, the state changes to PLAYING and the game loop kicks in.

### Q2. "How does the asteroid splitting work?"

> Each asteroid has a `stage` — 3 for large, 2 for medium, 1 for small. When a bullet hits an asteroid, I call its `split()` method. Split marks the asteroid dead; if its stage is greater than 1 it creates two new asteroids one stage smaller, at the same position, with velocities derived from the parent rotated by a small random angle and slightly faster. If the stage is 1, split returns an empty list — the asteroid is gone. The new asteroids get appended to the game's asteroid list, so on the next frame they're moving and drawable.

### Q3. "What is delta time and why use it?"

> Delta time, or `dt`, is the number of seconds elapsed since the last frame. I multiply movement by `dt` instead of using fixed per-frame increments — that way the ship's speed in pixels per second is the same regardless of frame rate. Without dt-based updates, the game would run at different speeds on different hardware.

### Q4. "How do you detect collisions?"

> I use circle-based collision. Every entity has a position and radius. Two entities collide if the squared distance between their centres is less than the squared sum of their radii. I square both sides to avoid the cost of a square root. For the entity counts I deal with — under a hundred — brute-force pairwise checks are fast enough; no spatial index is needed.

### Q5. "Why split the code into multiple files?"

> Each file has one responsibility — the ship is in `player.py`, asteroids in `asteroid.py`, the orchestrator in `game.py`, and so on. This makes the code easier to navigate, easier to test, and easier to extend. When I add power-ups for the end-term, I'll create a new file rather than make any existing one longer.

### Q6. "What happens during the player's invulnerability?"

> After a respawn, the player has 2 seconds where the collision check ignores them. I track this with an `invuln` timer that counts down each frame. While it's active, the ship blinks — drawn every other 0.1-second interval — to give the player a visual cue that they can't be hit. Once `invuln` reaches zero, normal collision resumes.

### Q7. "What's the screen wrap?"

> When an entity moves off one edge of the screen, it appears on the opposite edge. Topologically that turns the screen into a torus — a donut shape. I implemented it once in `utils.wrap_position` and every moving entity uses it: the ship, bullets, and asteroids.

### Q8. "How would you add sound effects?"

> Pygame has a built-in mixer module. I'd load short WAV files at startup with `pygame.mixer.Sound`, then call `.play()` on the relevant one when an event occurs — for example, in the bullet-asteroid collision branch in `_resolve_collisions`. Sound is on my end-term roadmap under "Feel & polish."

### Q9. "Does this run on Windows?"

> Pygame is cross-platform — it runs on Windows, macOS, and Linux. The Python source itself is portable. PyInstaller is also cross-platform but produces an OS-specific binary, so I'd run `pyinstaller AsteroidCommander.spec` on each target OS to get the corresponding executable.

### Q10. "Show me how a frame is processed." *(They might ask you to open game.py)*

> *(open `game.py`, point at `run`)* The clock ticks at 60 FPS and gives me `dt`. I call `_handle_events` which processes the OS event queue — quit, escape, enter, space. Then `_update(dt)` reads held keys, moves the player, moves bullets, moves asteroids, runs collisions, culls dead entities, and checks for wave completion. Finally `_draw` paints the starfield, asteroids, bullets, ship, HUD, and any overlay. `pygame.display.flip()` swaps the back buffer to the screen.

### Q11. "What would happen if WAVE_INCREMENT was 0?"

> Every wave would have the same number of asteroids — three. The game would never get harder. The wave counter in the HUD would still go up, but difficulty would be flat. I picked an increment of 1 because it gives a gentle but steady ramp.

### Q12. "Could you have made this without pygame?"

> Technically yes — I could've drawn pixels through Tkinter's Canvas or used a lower-level library, but I'd be reimplementing what pygame already gives me for free: the event loop, surface blitting, frame-rate control, image loading. There's no engineering reason to skip pygame for this scope.

### Q13. "What does PyInstaller actually do?"

> It traces all the Python imports your script needs, copies the interpreter and those modules into a folder, and creates a small launcher binary that bootstraps the interpreter and runs your main script. The result is a folder you can ship to a user who doesn't have Python.

### Q14. "Why no external assets?"

> Two reasons. One, the brief forbids datasets, and avoiding image and audio files removes any risk of misinterpreting that rule for the prototype. Two, drawing with primitives keeps the codebase small and removes asset-loading as a class of bug. For the end-term, sounds and any sprites I add will be self-produced or royalty-free — clearly distinguished from the "datasets" the brief means.

### Q15. "What's the hardest part of the project so far?" *(be honest — examiners can smell rehearsed answers)*

> Tuning the feel of the inertia took the most iteration. The friction value, the max speed cap, and the rotation rate all interact — too much friction and the ship feels glued, too little and you spin out. I ended up exposing all those numbers in `settings.py` so I could tune them quickly without hunting through the code.

### Q16. "What does `pygame.Vector2` give you?"

> It's pygame's 2D vector class. It supports addition, subtraction, scalar multiplication, length, length-squared, distance, dot product, normalisation, and rotation. Using it is much cleaner than juggling separate `x` and `y` floats — for example, `self.pos += self.vel * dt` does both axes at once.

### Q17. "Why is the game loop in a `while True` and not a `for`?"

> A game runs until the user quits — there's no fixed number of iterations. `while True` with explicit `sys.exit(0)` on a quit event is the natural shape. A `for` loop would need a counter that doesn't actually mean anything.

### Q18. "How would you add a high-score table?"

> I'd serialise scores to a JSON file in the user's app-data folder using `pathlib` and `json.dump`. On startup I'd read it; on game-over I'd insert the new score and keep the top ten. To display, I'd add a new screen state — `STATE_HIGH_SCORES` — to the existing state machine. It's on the end-term roadmap.

### Q19. "What's the difference between `update` and `draw`?"

> `update` changes game state — positions, scores, timers. `draw` only reads state and paints it to the screen; it never modifies anything. Keeping them separate means I can reason about the two phases independently and avoid bugs where rendering changes game logic by accident.

### Q20. "What about touch / mobile support?"

> Pygame doesn't target mobile out of the box. If I wanted to ship to mobile I'd consider Kivy, which does, but at the cost of the desktop ergonomics. For now the project is desktop-only — that's a deliberate scope choice.

---

## Part 11 — How to Handle Questions You Don't Know

This is critical. The examiner is testing your honesty and reasoning, not your memory.

### Tactics

1. **Buy a few seconds.** "Let me think about that for a moment." Professional, not weak.
2. **Reason out loud.** "I'm not sure off the top of my head — but I'd start by looking at how `_update` calls into the player class, because that's where the keypress is processed."
3. **Refer to the code.** You're allowed to look. Open the file, scroll to the relevant function, read it.
4. **Convert "I don't know" into "Let me show you."** Never say "I don't know" alone — always pair it with what you *can* say. "I'm not sure about the exact pygame API, but the concept is X."
5. **Admit gaps when real.** "I haven't dug into that part — it's something I'd want to read up on for the end-term." Better than fumbling a guess.

### Things you should NEVER do

- Claim to have written something you don't understand. If asked "what does this line do?" and you don't know — say so. "That's a pygame method I used because the docs suggested it; let me read it now to refresh."
- Claim a feature is more complete than it is. The proposal already disclaims what's coming end-term — match that scope in viva.

### One-liner if cornered

> "That's a fair question and I don't have a confident answer right now. I'd want to look at the docs and read the relevant code carefully before answering. What I *can* say is..."

---

## Part 12 — Cheat Sheet (last-minute revision)

- **The 60-second pitch:** Asteroids-style game in Python with pygame, inertia ship, splitting asteroids, waves, packaged with PyInstaller.
- **Game loop:** `clock.tick → events → update → draw`.
- **Why dt:** frame-rate independence.
- **Why pygame:** purpose-built for 2D games; SDL under the hood; not on the discouraged list (Streamlit / Gradio / Flask).
- **Why this game:** clear core mechanics, room to grow, recognisable arcade lineage.
- **State machine:** MENU → PLAYING → GAME_OVER → PLAYING.
- **Collision:** `dist² < (r₁+r₂)²` — circle-based, brute force, fast enough at this scale.
- **Splitting:** stage 3 → 2× stage 2; stage 2 → 2× stage 1; stage 1 → gone.
- **Wave logic:** wave N spawns `3 + (N-1)` large asteroids; new wave 1.5 s after the field is clear.
- **Module split:** `settings`, `utils`, `player`, `bullet`, `asteroid`, `starfield`, `game`, `main`.
- **Packaging:** `pyinstaller AsteroidCommander.spec` → `dist/AsteroidCommander/` (already verified).
- **No datasets:** all visuals are pygame primitives; only third-party dep is pygame.
- **End-term roadmap:** SFX, particles, screen shake, power-ups, UFO AI, boss, high-score persistence, installers.

---

## Final Tips

- **Sleep well tonight.** Tired brains stutter.
- **Have the prototype open and ready to demo.** Have the proposal PDF open in another window.
- **Speak slowly.** Examiners interpret slow as confident; fast as nervous.
- **It's OK to say** "this is a one-person project and I made trade-offs to ship on time." That's mature engineering, not weakness.
- **You built this.** You know it better than anyone in the room.

Good luck, Srihari — go pass.
