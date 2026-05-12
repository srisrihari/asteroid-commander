# Asteroid Commander — End-term Viva Guide (NEW features only)

**For:** Srihari Srinivas Kanyaboina
**Exam:** End-term, 13 May 2026

This guide covers *only the new features I added on top of the
mid-term build*. For underlying concepts (game loop, framework choice,
splitting mechanic, screen wrap, etc.) see `VIVA_STUDY_GUIDE_FULL.md`.

Read this front-to-back tonight. Cheat sheet in the morning.

---

## The new pitch (when they ask "what changed?")

> "The mid-term shipped the core game — ship with inertia, splitting
> asteroids, waves, score, lives, state machine. For the end-term I
> implemented everything from my proposal's roadmap and a fair bit
> more. The headline additions are: my own bullets can kill me when
> they wrap back around; a **boss asteroid** every five waves; three
> kinds of **power-up** (shield, triple-shot, smart bomb); a
> **hyperspace** emergency teleport; a **score combo / multiplier**
> for chained kills; an **enemy UFO** with chase-and-fire AI;
> procedurally generated sounds; particles, screen shake, hit-stop,
> damage flash, wave-start banners; pause and how-to-play overlays;
> a thrust-trail behind the ship; named persistent **high scores**
> with arcade-style name entry; **achievements** with toast pop-ups;
> end-of-run stats; and a **death-ghost replay** that traces your
> last seconds of flight after you die.
>
> All of this is fully Python, runs through pygame, no datasets, and
> packages cleanly with PyInstaller — I shipped a Linux binary that
> launches without Python installed."

Practice that out loud 2–3 times until it flows.

---

## Part 1 — Bullet wrap-around can kill the player

### What it does

Bullets wrap around the screen toroidally. If you fire forward, keep
moving, and the bullet loops back, it can kill your ship. Same rule
as the original 1979 *Asteroids* arcade.

### Fairness fix

Each player bullet has an **arming time** of 0.25 s. While the timer
is running the bullet damages asteroids but **not** the player and
draws **yellow**. Once armed, it turns **red** — your own red bullet
will kill the ship.

### Code (bullet.py)

```python
class Bullet:
    def __init__(self, pos, vel, *, from_player=True, lifetime=None):
        ...
        self.arming_time = S.BULLET_ARMING_TIME if from_player else 0.0

    def is_armed_against_player(self) -> bool:
        return self.arming_time <= 0
```

In `game.py` step (7) of `_resolve_collisions`, each armed player
bullet (and any UFO bullet) is tested against the player's position.

### Likely Qs

**"Why does it change colour?"** Fairness cue. Players see the danger
coming.
**"Why have an arming time at all?"** Otherwise the muzzle would
insta-kill — bullets spawn at the ship's nose.

---

## Part 2 — Boss asteroid every 5 waves

### What it does

At waves 5, 10, 15, … one mega rock (stage-4 conceptually) spawns
alongside fewer regular asteroids. Boss has an HP bar above it,
takes multiple hits to destroy, then **shatters into four large
asteroids**. Always drops a smart-bomb.

### Implementation

A new class `BossAsteroid` in `boss.py`. Not a subclass of `Asteroid`
because its lifecycle is different (HP bar, custom shatter, no normal
split). Has `hit(damage)` and `shatter()` methods. The game keeps a
separate `self.bosses` list so a wave only ends when both
`self.asteroids` and `self.bosses` are empty.

HP scales with wave: `BOSS_HP_BASE + (wave // BOSS_WAVE_INTERVAL) - 1`,
so wave 5 boss has 8 HP, wave 10 has 9, etc.

### Visuals

Red outline with a darker red inner fill, distinct from regular grey
asteroids. Brief white flash on each hit (`self.flash = 0.12`).

### Likely Qs

**"Why a separate class for the boss?"** Different lifecycle (HP bar,
custom shatter, special drop) and easier to extend. Reuse via
copy-paste would have been messier than the simple class split.

---

## Part 3 — Power-ups (shield, triple, smart bomb)

Asteroids drop a power-up with 22 % probability. Weighted random pick:
shield 45 %, triple 45 %, smart-bomb 10 % (rarer).

- **Shield** — absorbs one hit + 1 s of grace invulnerability
  afterwards. Visualised by a cyan ring around the ship.
- **Triple-shot** — for 10 s every `try_shoot` returns 3 bullets in a
  ±12° fan. HUD shows a timer bar.
- **Smart bomb** — press `B` to detonate. Destroys all on-screen
  asteroids and UFOs (with proper splits and scoring). Bosses take 3
  HP damage. Counter shown on the HUD; multiple can be stockpiled.

### Code (player.py / game.py)

```python
def grant(self, kind: str) -> None:
    if kind == "shield": self.shield = True
    elif kind == "triple": self.triple_time = S.PLAYER_TRIPLE_SHOT_TIME
    elif kind == "smart":  self.smart_bombs += 1
```

`Game._detonate_smart_bomb` loops over `self.asteroids` and `self.ufos`
within a generous radius, scoring and splitting them through the same
code path as a regular kill.

### Likely Qs

**"Does the smart bomb give you a combo multiplier?"** Yes — each
asteroid it destroys passes through `_on_asteroid_destroyed` and
`_bump_combo`. A well-timed bomb can chain a huge multiplier.

---

## Part 4 — Hyperspace jump (X key)

### What it does

Press `X` and the ship teleports to a random screen position with
brief invulnerability and a 6-second cooldown. Useful for emergencies,
but can land you on top of an asteroid.

### Code (player.py)

```python
def try_hyperspace(self) -> bool:
    if not self.alive or self.hyperspace_cd > 0:
        return False
    self.pos.update(random.uniform(80, S.SCREEN_WIDTH-80),
                    random.uniform(80, S.SCREEN_HEIGHT-80))
    self.vel.update(0, 0)
    self.hyperspace_cd = S.HYPERSPACE_COOLDOWN
    self.invuln = max(self.invuln, 0.4)
    return True
```

HUD shows a cooldown bar.

### Likely Qs

**"What if the player teleports into an asteroid?"** Then on the next
frame the collision check fires. The brief 0.4 s of invulnerability
gives them a chance to thrust away, but it's not a guarantee. That
risk is the price for the "free" teleport.

---

## Part 5 — Score combo / multiplier

### What it does

Quick consecutive kills build a combo from x1 up to x8. Each combo
hit applies the current multiplier to the score gained. Combo resets
if you go more than 2 seconds without a hit.

### Code (game.py)

```python
def _bump_combo(self) -> int:
    if self.combo_timer > 0:
        self.combo = min(self.combo + 1, S.COMBO_MAX_MULTIPLIER)
    else:
        self.combo = 1
    self.combo_timer = S.COMBO_WINDOW
    ...
    return self.combo

# At hit site:
multiplier = self._bump_combo()
self.score += asteroid.score_value * multiplier
```

HUD shows current combo and a decay bar.

### Likely Qs

**"Why cap at x8?"** Anything higher would dominate score balance and
turn the game into a combo-chase. x8 already feels punchy without
breaking the curve.

---

## Part 6 — Procedural sound effects (sfx.py)

Generated at startup with numpy + `pygame.sndarray.make_sound`. Three
generators:

- `_make_chirp` — sine with frequency sweep (shoot, UFO)
- `_make_noise` — low-pass noise with envelope (asteroid hit, death)
- `_make_arp` — short tone sequence (power-up, wave clear)

If the mixer init or numpy import fails, the library disables itself
silently — `play()` becomes a no-op. Mono samples are duplicated to
stereo when the mixer reports 2-channel init.

### Why no audio files

The brief forbids datasets. Audio files are a grey area. Synthesising
at runtime moves the implementation entirely into code constants —
clearly not a dataset.

---

## Part 7 — Particles (particles.py)

Short-lived coloured pixels with position, velocity, TTL, drag and a
fade based on `ttl / max_ttl`. Spawned by:

- Every asteroid destruction (small burst, hit-colour)
- Every UFO destruction (UFO-colour)
- Every boss destruction (large red burst)
- Player death (large red burst)
- Player thrust (continuous orange trail)
- Asteroid trail debris (faint grey)

---

## Part 8 — Screen shake (shake.py)

`ScreenShake.kick(magnitude, duration)` triggers; `offset()` returns a
decaying random (x, y) added to every entity draw call. Boss death
uses big magnitude and longer duration.

---

## Part 9 — Hit-stop

A `hit_stop` timer on the `Game`. Big asteroid death or boss death
sets it briefly (0.08 s and 0.18 s respectively). `_update` returns
early while it's running, so the simulation freezes for a few frames
while drawing continues. Big impacts feel weighty.

---

## Part 10 — Damage flash

Full-screen red tint when the player takes a hit. Alpha proportional
to remaining `flash_time`. Implemented as a single alpha-blit on top
of the world after entities are drawn.

---

## Part 11 — Wave-start banner

Large fading "WAVE N" text on a new wave; "WAVE N — BOSS!" on boss
waves, in red. Implemented as a `wave_banner` timer counting down
from `WAVE_BANNER_TIME`. Alpha fades in then out (peak at the middle).

---

## Part 12 — Pause + how-to-play overlays

- `STATE_PAUSED` — new state. `_update` returns early if state is
  anything other than PLAYING (which already gates game logic).
  Particles still animate (looked weird frozen).
- `self.show_help` — boolean toggled by `H`. Independent of state, so
  you can read help from the menu, play, or game-over.

---

## Part 13 — Animated menu

`self._menu_asteroids` is a small list of `Asteroid` instances that
animate on the title screen for ambience. They update every frame
regardless of state.

---

## Part 14 — Nebula background

Pre-rendered at startup in `starfield.py`. Soft tinted blobs drawn
with regular alpha blending (not additive — I tried additive first
and it blew out the whole screen). Three blobs of slightly different
hues, each made of concentric soft-edged rings. Drawn into a single
surface so per-frame cost is one blit.

---

## Part 15 — Refreshed HUD

- Score, BEST, WAVE, LIVES
- Combo `x#` + decay bar
- SHIELD / TRIPLE / BOMB / HYPER status chips with progress bars on
  the right side
- Bottom hint bar `X warp   B bomb   P pause   H help`

The status chip renderer is generic: text + a small progress bar to
its right. Same widget reused for every power-up.

---

## Part 16 — End-of-run stats

`RunStats` (`__slots__` class) tracks asteroids destroyed, UFOs
destroyed, bosses destroyed, shots fired/hit (for accuracy), max
combo, time alive, power-ups collected. Game-over screen renders
six labelled rows.

### Likely Qs

**"How is accuracy computed?"** `shots_hit / shots_fired`. Shots are
counted per `_player_fire` (each triple-shot fires 3, each counts).
Hits are counted only on entity-killing bullet-vs-target events.

---

## Part 17 — Named high scores + arcade-style name entry

`HighScores` now stores `{score, wave, ts, name}` per entry. On a
new top-score, the game enters a new state `STATE_NAME_ENTRY`. The
player types up to 8 characters; Enter commits; Backspace deletes;
Esc cancels and saves as "PLAYER".

A blinking cursor underscore is rendered next to the buffer.

---

## Part 18 — Achievements (achievements.py)

13 milestone events with toast notifications:

`first_blood, wave_5/10/15, shield_save, self_sniper, boss_killed,
ufo_killed, combo_4, smart_bomb, hyperspace, score_10k, score_25k`.

Stored in `~/.asteroid_commander_settings.json` (separate file from
high scores). When unlocked, a toast goes into a pending queue; the
HUD pops one at a time and displays it for 4 seconds with fade.

Menu shows `ACHIEVEMENTS  N/13`.

---

## Part 19 — Death-ghost replay

After game-over the game draws a fading trail of the player's last
~75 frames (about 1.25 s at 60 FPS), animated over time. Implemented
by recording `(x, y, angle)` into `player.position_history` (a
deque) on every update. On death the deque is copied to
`self.ghost_trail`, and `_draw_ghost_trail` paints the dots up to a
sliding index based on `self.ghost_play_time`.

### Likely Qs

**"Is this a full replay?"** No — only the player's *positions*. A
real replay would need to record every input or every entity's full
state per frame. This is a stylistic flourish, not a true replay
system, and that's fine for the scope.

---

## Part 20 — Cheat sheet (last-minute revision)

- Bullet wrap kills player. Arm time 0.25 s. Yellow → Red.
- Boss every 5 waves. HP bar. Shatters into 4 large asteroids. Drops
  smart-bomb.
- 3 power-ups: shield (1 hit), triple-shot (10 s, ±12°), smart-bomb
  (B key clears screen). 22 % drop chance.
- Hyperspace `X` — teleport, 6 s cooldown.
- Combo: 2 s window, up to x8 multiplier.
- UFO from wave 2: fires every 2.2 s at player position.
- Sounds: procedural (numpy → sndarray).
- Particles, screen shake, hit-stop, damage flash, wave banner.
- Pause `P`, help `H`, name entry on new high score.
- 13 achievements + toasts; counter on menu.
- End-of-run stats: kills / accuracy / max combo / time.
- Death-ghost replay traces last seconds after game-over.
- PyInstaller binary verified.

---

## How to demo in the viva

1. Boot the binary. Show menu with leaderboard.
2. Press Enter, play wave 1 normally. Show shooting, splitting,
   particles, screen shake.
3. Pick up a power-up if one drops. Otherwise mention them and move on.
4. Hit `H` to show the help overlay — points to every new feature.
5. Hit `P` to demonstrate pause.
6. Fire forward, drift, **let your own red bullet wrap and kill you**
   — biggest "wow" moment.
7. If you reach wave 5, show the boss with HP bar.
8. Hit `X` to demonstrate hyperspace.
9. Stack a combo with rapid hits, point at the multiplier bar.
10. Die intentionally to show end-of-run stats and the death-ghost
    trail.

Good luck. You built this.

---

# Appendix — Final polish pass (added late in the build)

## P1 — Score popups

When a kill happens, a floating "+N" or "+N x M" text spawns at the
kill site, drifts up, and fades. Implemented in
`popups.py` (`ScorePopup`). The Game's helper `_award_score(base,
multiplier, where, colour)` is the single place that increments the
score and queues a popup — every kill path (bullet vs asteroid,
bullet vs UFO, boss death, smart bomb) goes through it.

## P2 — Life icons

The HUD shows lives as small triangle ship icons instead of "LIVES 3".
Lost lives are drawn as outlined grey slots so you can see how many
you started with.

## P3 — Bullet trails

Each bullet drops a short-lived particle every ~40 ms (`Bullet.trail_emit_due`).
The trail particle uses the same colour the bullet is rendering as
(yellow when disarmed, red when armed, magenta for UFO bullets), so
a wrapping bullet leaves a visible "this is now dangerous" red streak.

## P4 — Low-life vignette

When `lives == 1`, a pulsing red glow draws around the screen edges.
Built from five alpha-blended border rectangles, intensity oscillating
at ~1.4 Hz. Tension cue.

## P5 — Boss warning banner

When a boss wave is queued, the boss doesn't spawn immediately —
instead `boss_warning_time` is set to 2 s. During that window a
flashing "WARNING - BOSS APPROACHING" plate is shown, the wave banner
is suppressed, and at countdown=0 the actual boss spawns.

## P6 — Menu demo

The title screen now runs a tiny autopilot simulation: a demo ship
drifts around firing bullets, with asteroids drifting in the
background. Implemented as `_update_menu_demo` / `_draw_menu_demo_ship`.

## P7 — Combo level-up bursts

When the combo crosses x4, x6, or x8, a celebration burst of pink
particles pops at the player's position.

## P8 — Asteroid colour variants

Each `Asteroid` picks one of four palettes (classic grey, icy blue,
rusty brown, basalt) at spawn. Drives `_fill`, `_outline`, and crater
shades.

## P9 — Subtle camera follow

`self.camera_offset` is lerped toward `player.vel * CAMERA_FOLLOW_FACTOR`
each frame. The world is drawn with `-camera_offset` so it parallaxes
*against* the ship's motion. Very subtle, but adds depth — particularly
when accelerating.

## P10 — Reload ring

A short orange arc draws around the player's ship while the shoot
cooldown is ticking down (under 180 ms). The arc shrinks back to zero
as the cooldown completes — the player can see how soon they can
fire again.

## P11 — Score-insert animation

On game-over the "FINAL SCORE  012450" line scales down from 1.6× to
1.0× and fades in. Pure visual flourish via `pygame.transform.smoothscale`.

## P12 — Ambient procedural music

`music.py` synthesises a 4-second drone (two detuned sines + slow
tremolo + subtle fifth) at startup and loops it forever. Volume
nudges up slightly per wave for tension. Falls back to silent if
numpy or the mixer aren't available.

## Likely Qs for the polish pass

**"Why have the boss warning instead of just spawning the boss?"**
> Telegraphs the threat so the player has a beat to brace. Standard
> arcade pacing — *Asteroids* didn't have it, but most modern shmups
> do. Also lets me re-use the existing wave banner code path while
> giving the boss a distinct identity.

**"Why a boolean for menu demo instead of treating the menu as a state
that runs a stub game?"**
> Cheap to render — a single drifting ship and three bullets in the
> background. Promoting it to a stub game would mean entirely separate
> spawn/collision logic. The boolean approach is the right tool for
> "ambient motion behind a menu."

**"How does ambient music coexist with sound effects?"**
> Pygame's mixer can play many sounds simultaneously. The music
> object holds its own `pygame.mixer.Sound` and calls `play(loops=-1)`,
> which streams indefinitely. Sound effects play through the same
> mixer on different channels. They don't interfere.

**"How does the camera follow not cause the world to slip off-screen?"**
> The offset is tiny — magnitude is bounded by `vel * 0.04`, so at
> max player speed (420 px/s) the offset is ~17 px. Within the 60 px
> screen-edge buffer the wrap logic already gives. It feels like
> parallax, not like the world is sliding away.
