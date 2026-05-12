"""Main game orchestrator.

State machine, input routing, wave/boss spawning, collisions, HUD,
screen shake, hit-stop, damage flash, wave banner, combo system,
hyperspace, smart bomb, end-of-run stats, achievement toasts, and the
death-ghost replay. The single file that knows about every other module.
"""
from __future__ import annotations

import math
import random
import sys
import time

import pygame

from . import particles
from . import settings as S
from .achievements import Achievements
from .asteroid import Asteroid
from .boss import BossAsteroid
from .bullet import Bullet
from .highscore import HighScores
from .music import AmbientMusic
from .player import Player
from .popups import ScorePopup
from .powerup import PowerUp
from .sfx import SoundLibrary
from .shake import ScreenShake
from .starfield import Starfield
from .ufo import UFO
from .utils import angle_to_vector


# Game states
STATE_MENU = "menu"
STATE_PLAYING = "playing"
STATE_PAUSED = "paused"
STATE_GAME_OVER = "game_over"
STATE_NAME_ENTRY = "name_entry"   # asking the player to type their initials


# How a player's most recent run gets summarised at game-over.
class RunStats:
    __slots__ = (
        "asteroids_destroyed", "ufos_destroyed", "bosses_destroyed",
        "shots_fired", "shots_hit", "time_alive", "powerups_collected",
        "max_combo",
    )

    def __init__(self) -> None:
        self.asteroids_destroyed = 0
        self.ufos_destroyed = 0
        self.bosses_destroyed = 0
        self.shots_fired = 0
        self.shots_hit = 0
        self.time_alive = 0.0
        self.powerups_collected = 0
        self.max_combo = 0

    @property
    def accuracy(self) -> float:
        return (self.shots_hit / self.shots_fired) if self.shots_fired else 0.0


class Game:
    def __init__(self) -> None:
        pygame.init()
        pygame.display.set_caption(S.TITLE)
        # Start fullscreen by default so the game fills the laptop screen
        # regardless of resolution. SCALED scales the fixed 1024x720 logical
        # surface to the actual display with letterboxing — keeps rendering
        # crisp and identical on any monitor. F11 toggles to a windowed mode.
        #
        # The headless screenshot tool runs with SDL_VIDEODRIVER=dummy, which
        # doesn't support FULLSCREEN / SCALED. Detect that and fall back to
        # a plain surface.
        import os as _os
        headless = _os.environ.get("SDL_VIDEODRIVER") == "dummy"
        if headless:
            self._fullscreen = False
            self.screen = pygame.display.set_mode(
                (S.SCREEN_WIDTH, S.SCREEN_HEIGHT),
            )
        else:
            self._fullscreen = True
            self.screen = pygame.display.set_mode(
                (S.SCREEN_WIDTH, S.SCREEN_HEIGHT),
                pygame.SCALED | pygame.FULLSCREEN,
                vsync=1,
            )
        self.clock = pygame.time.Clock()

        self.hud_font = pygame.font.SysFont("consolas", S.HUD_FONT_SIZE, bold=True)
        self.small_font = pygame.font.SysFont("consolas", S.SMALL_FONT_SIZE)
        self.title_font = pygame.font.SysFont(
            "consolas", S.TITLE_FONT_SIZE, bold=True,
        )
        self.banner_font = pygame.font.SysFont("consolas", 72, bold=True)

        self.starfield = Starfield()
        self.sounds = SoundLibrary()
        self.shake = ScreenShake()
        self.highscores = HighScores()
        self.achievements = Achievements()
        # Ambient drone — loops forever once started
        self.music = AmbientMusic()
        self.music.play()

        # Long-lived flags
        self.show_help = False
        self.last_run_rank = 0
        self.last_run_new_high = False
        self.pending_name_score = 0
        self.pending_name_wave = 0

        # Active toast (title, description, ttl_remaining)
        self._toast: tuple[str, str, float] | None = None

        # Menu animation timer
        self.menu_anim_t = 0.0

        # Hit-stop freeze counter (suspends game logic but not visuals)
        self.hit_stop = 0.0

        # Damage flash timer (full-screen red tint)
        self.flash_time = 0.0

        # Wave banner ("WAVE N") fade timer
        self.wave_banner = 0.0

        # The death-ghost trail (replayed briefly after game-over)
        self.ghost_trail: list[tuple[float, float, float]] = []
        self.ghost_play_time = 0.0
        self.ghost_total_time = 0.0

        # Floating score popups
        self.popups: list[ScorePopup] = []
        self.popup_font = pygame.font.SysFont(
            "consolas", S.SMALL_FONT_SIZE + 2, bold=True,
        )

        # Boss warning banner — timer that counts down before the boss spawns
        self.boss_warning_time = 0.0
        # Whether we've armed a boss-spawn after the warning expires
        self._pending_boss = False

        # Camera follow offset (smoothed)
        self.camera_offset = pygame.Vector2(0, 0)

        # Score-insert animation on game-over (0..1 scalar)
        self.score_insert_t = 0.0

        # Name-entry buffer
        self.name_buffer = ""

        # Menu-only sample asteroids drifting around for ambience
        self._menu_asteroids: list[Asteroid] = []
        self._spawn_menu_asteroids()

        self.state = STATE_MENU
        self._reset_run()

    # --- run management --------------------------------------------------
    def _reset_run(self) -> None:
        self.player = Player()
        self.bullets: list[Bullet] = []
        self.asteroids: list[Asteroid] = []
        self.powerups: list[PowerUp] = []
        self.ufos: list[UFO] = []
        self.bosses: list[BossAsteroid] = []
        self.particles: list[particles.Particle] = []
        self.popups = []
        self.score = 0
        self.lives = S.PLAYER_LIVES
        self.wave = 0
        self.wave_timer = 0.0
        self.ufo_spawn_timer = random.uniform(*S.UFO_SPAWN_INTERVAL)
        # Combo
        self.combo = 0
        self.combo_timer = 0.0
        # End-of-run stats
        self.stats = RunStats()
        # Reset transient effects
        self.flash_time = 0.0
        self.wave_banner = 0.0
        self.hit_stop = 0.0
        self.boss_warning_time = 0.0
        self._pending_boss = False
        self.ghost_trail = []
        self.ghost_play_time = 0.0
        self.last_run_rank = 0
        self.last_run_new_high = False
        self.camera_offset.update(0, 0)
        self.score_insert_t = 0.0
        # Per-run timer
        self._run_start = time.time()
        self._spawn_wave()

    def _spawn_menu_asteroids(self) -> None:
        """A handful of asteroids and an autopilot ship + bullets for the menu."""
        self._menu_asteroids = [
            Asteroid(
                pygame.Vector2(
                    random.uniform(0, S.SCREEN_WIDTH),
                    random.uniform(0, S.SCREEN_HEIGHT),
                ),
                stage=random.choice((2, 2, 3)),
            )
            for _ in range(7)
        ]
        # Autopilot ship that drifts and rotates lazily across the menu
        self._menu_ship_pos = pygame.Vector2(
            S.SCREEN_WIDTH * 0.25, S.SCREEN_HEIGHT * 0.78,
        )
        self._menu_ship_angle = random.uniform(0, 360)
        self._menu_ship_vel = pygame.Vector2(40, -20)
        self._menu_bullets: list[Bullet] = []
        self._menu_fire_timer = 0.0

    def _update_menu_demo(self, dt: float) -> None:
        """Animate the demo ship + bullets behind the title."""
        # Slow rotation
        self._menu_ship_angle = (self._menu_ship_angle + 18 * dt) % 360
        self._menu_ship_pos += self._menu_ship_vel * dt
        # Wrap and gently steer back toward the centre to keep it on-screen
        if self._menu_ship_pos.x < 80:
            self._menu_ship_vel.x = abs(self._menu_ship_vel.x)
        elif self._menu_ship_pos.x > S.SCREEN_WIDTH - 80:
            self._menu_ship_vel.x = -abs(self._menu_ship_vel.x)
        if self._menu_ship_pos.y < 80:
            self._menu_ship_vel.y = abs(self._menu_ship_vel.y)
        elif self._menu_ship_pos.y > S.SCREEN_HEIGHT - 80:
            self._menu_ship_vel.y = -abs(self._menu_ship_vel.y)
        # Periodically fire a couple of demo bullets
        self._menu_fire_timer -= dt
        if self._menu_fire_timer <= 0:
            self._menu_fire_timer = random.uniform(0.7, 1.4)
            d = angle_to_vector(self._menu_ship_angle)
            self._menu_bullets.append(
                Bullet(self._menu_ship_pos + d * 18,
                       d * S.BULLET_SPEED * 0.6),
            )
        for b in self._menu_bullets:
            b.update(dt)
        self._menu_bullets = [b for b in self._menu_bullets if b.alive]

    def _draw_menu_demo_ship(self, offset: tuple[int, int]) -> None:
        """Render the autopilot demo ship + bullets."""
        # Demo bullets first
        for b in self._menu_bullets:
            b.draw(self.screen, offset)
        # Build the ship outline from the same shape Player uses but at this
        # transient position/angle. Cheap inline path.
        rad = math.radians(self._menu_ship_angle)
        cos_a, sin_a = math.cos(rad), math.sin(rad)
        ox, oy = offset
        pts = [
            (
                int(self._menu_ship_pos.x + p.x * cos_a - p.y * sin_a + ox),
                int(self._menu_ship_pos.y + p.x * sin_a + p.y * cos_a + oy),
            )
            for p in Player._SHIP_OUTER
        ]
        pygame.draw.polygon(self.screen, (10, 22, 36), pts)
        pygame.draw.polygon(self.screen, S.COLOR_PLAYER, pts, width=2)

    def _spawn_wave(self) -> None:
        self.wave += 1
        # Boss waves are special — fewer regular asteroids + a boss with
        # a brief "WARNING" banner before the boss actually appears.
        if self.wave % S.BOSS_WAVE_INTERVAL == 0:
            for _ in range(max(2, S.STARTING_WAVE_COUNT - 1)):
                self.asteroids.append(self._spawn_large_asteroid())
            self.boss_warning_time = S.BOSS_WARNING_TIME
            self._pending_boss = True
        else:
            count = S.STARTING_WAVE_COUNT + (self.wave - 1) * S.WAVE_INCREMENT
            for _ in range(count):
                self.asteroids.append(self._spawn_large_asteroid())
        self.wave_banner = S.WAVE_BANNER_TIME
        # Music gets a touch louder with each wave for tension
        self.music.set_intensity(self.wave)

    def _spawn_large_asteroid(self) -> Asteroid:
        while True:
            x = random.uniform(0, S.SCREEN_WIDTH)
            y = random.uniform(0, S.SCREEN_HEIGHT)
            if pygame.Vector2(x, y).distance_to(self.player.pos) > S.ASTEROID_SPAWN_MARGIN * 2:
                return Asteroid(pygame.Vector2(x, y), stage=3)

    def _spawn_boss(self) -> BossAsteroid:
        # Spawn from an edge so it drifts in dramatically
        side = random.choice(("top", "bottom", "left", "right"))
        if side == "top":
            pos = pygame.Vector2(S.SCREEN_WIDTH / 2, -S.BOSS_RADIUS - 10)
        elif side == "bottom":
            pos = pygame.Vector2(S.SCREEN_WIDTH / 2, S.SCREEN_HEIGHT + S.BOSS_RADIUS + 10)
        elif side == "left":
            pos = pygame.Vector2(-S.BOSS_RADIUS - 10, S.SCREEN_HEIGHT / 2)
        else:
            pos = pygame.Vector2(S.SCREEN_WIDTH + S.BOSS_RADIUS + 10, S.SCREEN_HEIGHT / 2)
        # HP scales with wave so later bosses are tougher
        hp = S.BOSS_HP_BASE + (self.wave // S.BOSS_WAVE_INTERVAL) - 1
        return BossAsteroid(pos, hp=hp)

    # --- main loop -------------------------------------------------------
    def run(self) -> None:
        while True:
            dt = self.clock.tick(S.FPS) / 1000.0
            self._handle_events()
            self._update(dt)
            self._draw()

    # --- events ----------------------------------------------------------
    def _handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self._quit()
                return

            if event.type != pygame.KEYDOWN:
                continue

            # Name-entry has its own input rules
            if self.state == STATE_NAME_ENTRY:
                self._name_entry_key(event)
                continue

            if event.key == pygame.K_ESCAPE:
                if self.state == STATE_MENU:
                    self._quit()
                elif self.state == STATE_PAUSED:
                    self.state = STATE_PLAYING
                else:
                    self.state = STATE_MENU
                continue

            if event.key == pygame.K_F11:
                self._toggle_fullscreen()
                continue

            if event.key == pygame.K_h:
                self.show_help = not self.show_help
                continue

            if self.state == STATE_MENU:
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    self._reset_run()
                    self.state = STATE_PLAYING
            elif self.state == STATE_GAME_OVER:
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    self._reset_run()
                    self.state = STATE_PLAYING
            elif self.state == STATE_PLAYING:
                if event.key == pygame.K_p:
                    self.state = STATE_PAUSED
                elif event.key == pygame.K_SPACE:
                    self._player_fire()
                elif event.key == pygame.K_x:
                    if self.player.try_hyperspace():
                        self.sounds.play("powerup", 0.5)
                        self.achievements.notify("hyperspace")
                elif event.key == pygame.K_b:
                    self._detonate_smart_bomb()
            elif self.state == STATE_PAUSED:
                if event.key == pygame.K_p:
                    self.state = STATE_PLAYING

    def _player_fire(self) -> None:
        new = self.player.try_shoot()
        if new:
            self.bullets.extend(new)
            self.stats.shots_fired += len(new)
            self.sounds.play("shoot", 0.35)

    def _detonate_smart_bomb(self) -> None:
        if not self.player.try_smart_bomb():
            return
        # Kill all asteroids and UFOs within a generous radius (full screen by default)
        radius_sq = S.SMART_BOMB_RADIUS ** 2 * 8   # generously huge — typically whole screen
        # Asteroids
        for asteroid in list(self.asteroids):
            if not asteroid.alive:
                continue
            if asteroid.pos.distance_squared_to(self.player.pos) <= radius_sq:
                self._award_score(asteroid.score_value, 1, asteroid.pos,
                                  colour=S.COLOR_SMART)
                self.stats.asteroids_destroyed += 1
                self._on_asteroid_destroyed(asteroid)
                self.asteroids.extend(asteroid.split())
                asteroid.alive = False
        # UFOs
        for ufo in self.ufos:
            if not ufo.alive:
                continue
            if ufo.pos.distance_squared_to(self.player.pos) <= radius_sq:
                ufo.alive = False
                self._award_score(S.UFO_SCORE, 1, ufo.pos,
                                  colour=S.COLOR_SMART)
                self.stats.ufos_destroyed += 1
                self.achievements.notify("ufo_killed")
                particles.burst(self.particles, ufo.pos,
                                count=S.PARTICLE_COUNT_ASTEROID,
                                colour=S.COLOR_UFO)
        # Bosses take some damage but not insta-die
        for boss in self.bosses:
            if not boss.alive:
                continue
            if boss.hit(damage=3):
                self._on_boss_killed(boss)
        self.sounds.play("death", 0.6)
        self.shake.kick(S.SHAKE_MAGNITUDE_BIG, S.SHAKE_DURATION_BIG)
        self.flash_time = S.DAMAGE_FLASH_TIME * 0.6
        self.achievements.notify("smart_bomb")

    def _quit(self) -> None:
        pygame.quit()
        sys.exit(0)

    def _toggle_fullscreen(self) -> None:
        """Switch between SCALED fullscreen and a windowed SCALED+RESIZABLE mode."""
        self._fullscreen = not self._fullscreen
        flags = pygame.SCALED | (
            pygame.FULLSCREEN if self._fullscreen else pygame.RESIZABLE
        )
        self.screen = pygame.display.set_mode(
            (S.SCREEN_WIDTH, S.SCREEN_HEIGHT), flags, vsync=1,
        )

    # --- name entry -----------------------------------------------------
    def _name_entry_key(self, event: pygame.event.Event) -> None:
        if event.key == pygame.K_RETURN:
            # Commit and proceed to game-over
            name = self.name_buffer.strip().upper() or "PLAYER"
            self.last_run_rank = self.highscores.add(
                self.pending_name_score, self.pending_name_wave, name=name,
            )
            self.state = STATE_GAME_OVER
            return
        if event.key == pygame.K_BACKSPACE:
            self.name_buffer = self.name_buffer[:-1]
            return
        if event.key == pygame.K_ESCAPE:
            # Cancel — save with default name
            self.last_run_rank = self.highscores.add(
                self.pending_name_score, self.pending_name_wave, name="PLAYER",
            )
            self.state = STATE_GAME_OVER
            return
        ch = event.unicode
        if ch and ch.isprintable() and len(self.name_buffer) < S.PLAYER_NAME_MAX_LEN:
            # Keep it readable — uppercase, no spaces in the middle
            if ch != " " or self.name_buffer:
                self.name_buffer += ch.upper()

    # --- update ----------------------------------------------------------
    def _update(self, dt: float) -> None:
        # Pump menu animation no matter what state we're in
        self.menu_anim_t += dt
        for a in self._menu_asteroids:
            a.update(dt)
        if self.state == STATE_MENU:
            self._update_menu_demo(dt)

        self.shake.update(dt)
        if self.flash_time > 0:
            self.flash_time = max(0.0, self.flash_time - dt)
        if self.wave_banner > 0:
            self.wave_banner = max(0.0, self.wave_banner - dt)
        if self.boss_warning_time > 0:
            self.boss_warning_time = max(0.0, self.boss_warning_time - dt)
            if self.boss_warning_time <= 0 and self._pending_boss:
                self.bosses.append(self._spawn_boss())
                self._pending_boss = False
                self.sounds.play("ufo", 0.5)
                self.shake.kick(S.SHAKE_MAGNITUDE_BIG * 0.6,
                                S.SHAKE_DURATION_SMALL)

        # Update popups
        for p in self.popups:
            p.update(dt)
        self.popups = [p for p in self.popups if p.alive]

        # Score-insert animation on game-over screen
        if self.state == STATE_GAME_OVER and self.score_insert_t < 1.0:
            self.score_insert_t = min(1.0, self.score_insert_t + dt * 1.6)

        # Particles animate in every state (avoids freeze-frame weirdness)
        for p in self.particles:
            p.update(dt)
        self.particles = [p for p in self.particles if p.alive]

        # Toast countdown
        if self._toast is not None:
            title, desc, ttl = self._toast
            ttl -= dt
            if ttl <= 0:
                self._toast = None
            else:
                self._toast = (title, desc, ttl)
        # Pop a new toast if no current one
        if self._toast is None:
            new_toast = self.achievements.pop_toast()
            if new_toast is not None:
                self._toast = (new_toast[0], new_toast[1], S.ACHIEVEMENT_TOAST_TIME)

        # Game-over: play the death-ghost trail
        if self.state == STATE_GAME_OVER and self.ghost_total_time > 0:
            self.ghost_play_time = min(
                self.ghost_total_time, self.ghost_play_time + dt,
            )

        # If a hit-stop is active, skip the rest of the simulation
        if self.hit_stop > 0:
            self.hit_stop = max(0.0, self.hit_stop - dt)
            return

        if self.state != STATE_PLAYING:
            return

        # Combo decay
        if self.combo > 0:
            self.combo_timer -= dt
            if self.combo_timer <= 0:
                self.combo = 0

        self.stats.time_alive += dt

        # Smooth camera follow — small offset based on player velocity
        target = self.player.vel * S.CAMERA_FOLLOW_FACTOR
        self.camera_offset += (target - self.camera_offset) * min(1.0, dt * 6)

        keys = pygame.key.get_pressed()
        self.player.update(dt, keys)
        if keys[pygame.K_SPACE]:
            self._player_fire()

        # Spawn thrust trail particles
        if self.player.thrust_emit_due():
            ttl = random.uniform(*S.THRUST_TRAIL_LIFETIME)
            # Spawn the particle slightly behind the ship
            from .utils import angle_to_vector
            back = angle_to_vector(self.player.angle) * -1
            spawn = self.player.pos + back * (self.player.radius * 0.9)
            jitter = pygame.Vector2(
                random.uniform(-15, 15), random.uniform(-15, 15),
            )
            self.particles.append(
                particles.Particle(
                    spawn,
                    back * random.uniform(30, 80) + jitter,
                    S.THRUST_TRAIL_COLOR, ttl,
                )
            )

        # Asteroid trail debris (very subtle)
        for asteroid in self.asteroids:
            if random.random() < S.ASTEROID_TRAIL_CHANCE * dt * 60:
                self.particles.append(
                    particles.Particle(
                        asteroid.pos,
                        -asteroid.vel * 0.1
                        + pygame.Vector2(random.uniform(-15, 15),
                                         random.uniform(-15, 15)),
                        (90, 90, 110), random.uniform(0.15, 0.3),
                    )
                )

        for bullet in self.bullets:
            bullet.update(dt)
            # Drop a small fading trail dot behind each bullet
            if bullet.alive and bullet.trail_emit_due():
                colour = (
                    S.COLOR_BULLET_ARMED if (bullet.from_player
                                             and bullet.is_armed_against_player())
                    else S.COLOR_UFO_BULLET if not bullet.from_player
                    else S.COLOR_BULLET
                )
                self.particles.append(
                    particles.Particle(
                        bullet.pos, bullet.vel * -0.05,
                        colour, S.BULLET_TRAIL_LIFETIME, size=2,
                    )
                )
        for asteroid in self.asteroids:
            asteroid.update(dt)
        for powerup in self.powerups:
            powerup.update(dt)
        for boss in self.bosses:
            boss.update(dt)
        self._update_ufos(dt)

        self._resolve_collisions()

        # Cull dead entities
        self.bullets = [b for b in self.bullets if b.alive]
        self.asteroids = [a for a in self.asteroids if a.alive]
        self.powerups = [p for p in self.powerups if p.alive]
        self.ufos = [u for u in self.ufos if u.alive]
        self.bosses = [b for b in self.bosses if b.alive]

        # Wave progression — needs both asteroids and any boss cleared
        if not self.asteroids and not self.bosses:
            self.wave_timer += dt
            if self.wave_timer >= S.WAVE_CLEAR_DELAY:
                self.wave_timer = 0.0
                self.sounds.play("wave_clear", 0.45)
                self._spawn_wave()
                # Wave-reached achievements
                if self.wave == 5:
                    self.achievements.notify("wave_5")
                elif self.wave == 10:
                    self.achievements.notify("wave_10")
                elif self.wave == 15:
                    self.achievements.notify("wave_15")

        # Score-threshold achievements
        if self.score >= 10000:
            self.achievements.notify("score_10k")
        if self.score >= 25000:
            self.achievements.notify("score_25k")

    def _update_ufos(self, dt: float) -> None:
        if (self.wave >= S.UFO_SPAWN_MIN_WAVE and not self.ufos):
            self.ufo_spawn_timer -= dt
            if self.ufo_spawn_timer <= 0:
                self.ufos.append(UFO.spawn())
                self.sounds.play("ufo", 0.3)
                self.ufo_spawn_timer = random.uniform(*S.UFO_SPAWN_INTERVAL)

        for ufo in self.ufos:
            new_bullet = ufo.update(
                dt, self.player.pos if self.player.alive else None,
            )
            if new_bullet is not None:
                self.bullets.append(new_bullet)
                self.sounds.play("ufo_shoot", 0.3)

    # --- combo ----------------------------------------------------------
    def _bump_combo(self) -> int:
        """Register a hit; returns the score multiplier to apply."""
        prev = self.combo
        if self.combo_timer > 0:
            self.combo = min(self.combo + 1, S.COMBO_MAX_MULTIPLIER)
        else:
            self.combo = 1
        self.combo_timer = S.COMBO_WINDOW
        if self.combo > self.stats.max_combo:
            self.stats.max_combo = self.combo
        if self.combo >= 4:
            self.achievements.notify("combo_4")
        # Celebration burst when crossing a milestone multiplier
        if self.combo > prev and self.combo in (4, 6, 8):
            particles.burst(
                self.particles, self.player.pos,
                count=18, colour=S.COLOR_ACCENT,
            )
        return self.combo

    def _award_score(self, base: int, multiplier: int,
                     where: pygame.Vector2,
                     colour: tuple[int, int, int] = S.COLOR_HUD) -> None:
        """Add to score and spawn a floating popup at the kill site."""
        gained = base * multiplier
        self.score += gained
        suffix = f" x{multiplier}" if multiplier > 1 else ""
        self.popups.append(
            ScorePopup(where, f"+{gained}{suffix}", colour),
        )

    # --- collisions -----------------------------------------------------
    def _resolve_collisions(self) -> None:
        # 1) Player bullets vs asteroids
        for bullet in self.bullets:
            if not bullet.alive or not bullet.from_player:
                continue
            for asteroid in self.asteroids:
                if not asteroid.alive:
                    continue
                if asteroid.collides_with(bullet.pos, bullet.radius):
                    bullet.alive = False
                    multiplier = self._bump_combo()
                    self._award_score(asteroid.score_value, multiplier,
                                      asteroid.pos, colour=S.COLOR_HUD)
                    self.stats.asteroids_destroyed += 1
                    self.stats.shots_hit += 1
                    self.achievements.notify("first_blood")
                    self._on_asteroid_destroyed(asteroid)
                    self.asteroids.extend(asteroid.split())
                    break

        # 2) Player bullets vs UFOs
        for bullet in self.bullets:
            if not bullet.alive or not bullet.from_player:
                continue
            for ufo in self.ufos:
                if not ufo.alive:
                    continue
                if ufo.collides_with(bullet.pos, bullet.radius):
                    bullet.alive = False
                    ufo.alive = False
                    multiplier = self._bump_combo()
                    self._award_score(S.UFO_SCORE, multiplier,
                                      ufo.pos, colour=S.COLOR_UFO)
                    self.stats.ufos_destroyed += 1
                    self.stats.shots_hit += 1
                    self.achievements.notify("ufo_killed")
                    particles.burst(self.particles, ufo.pos,
                                    count=S.PARTICLE_COUNT_ASTEROID,
                                    colour=S.COLOR_UFO)
                    self.sounds.play("asteroid_hit", 0.5)
                    self.shake.kick(S.SHAKE_MAGNITUDE_SMALL,
                                    S.SHAKE_DURATION_SMALL)
                    break

        # 3) Player bullets vs bosses
        for bullet in self.bullets:
            if not bullet.alive or not bullet.from_player:
                continue
            for boss in self.bosses:
                if not boss.alive:
                    continue
                if boss.collides_with(bullet.pos, bullet.radius):
                    bullet.alive = False
                    self.stats.shots_hit += 1
                    if boss.hit():
                        self._on_boss_killed(boss)
                    else:
                        # Glancing hit — small shake, no combo bump
                        self.shake.kick(S.SHAKE_MAGNITUDE_SMALL * 0.6,
                                        S.SHAKE_DURATION_SMALL * 0.5)
                        self.sounds.play("asteroid_hit", 0.35)
                    break

        if not self.player.is_vulnerable():
            self._collect_powerups()
            return

        # 4) Player vs asteroids
        for asteroid in self.asteroids:
            if asteroid.collides_with(self.player.pos, self.player.radius):
                if self.player.absorb_hit():
                    self.sounds.play("powerup", 0.4)
                    self.shake.kick(S.SHAKE_MAGNITUDE_SMALL,
                                    S.SHAKE_DURATION_SMALL)
                    self.achievements.notify("shield_save")
                else:
                    self._on_player_hit(cause="asteroid")
                return

        # 5) Player vs boss body
        for boss in self.bosses:
            if boss.collides_with(self.player.pos, self.player.radius):
                if self.player.absorb_hit():
                    self.sounds.play("powerup", 0.4)
                    self.achievements.notify("shield_save")
                else:
                    self._on_player_hit(cause="boss")
                return

        # 6) Player vs UFO body
        for ufo in self.ufos:
            if ufo.collides_with(self.player.pos, self.player.radius):
                if self.player.absorb_hit():
                    self.sounds.play("powerup", 0.4)
                    self.achievements.notify("shield_save")
                else:
                    self._on_player_hit(cause="ufo")
                return

        # 7) Player vs armed bullets (own wrapped or UFO)
        for bullet in self.bullets:
            if not bullet.alive:
                continue
            if bullet.from_player and not bullet.is_armed_against_player():
                continue
            if pygame.Vector2(bullet.pos).distance_squared_to(self.player.pos) \
                    <= (self.player.radius + bullet.radius) ** 2:
                bullet.alive = False
                if self.player.absorb_hit():
                    self.sounds.play("powerup", 0.4)
                    self.achievements.notify("shield_save")
                else:
                    self._on_player_hit(
                        cause="self_bullet" if bullet.from_player else "ufo_bullet"
                    )
                return

        self._collect_powerups()

    def _collect_powerups(self) -> None:
        for powerup in self.powerups:
            if not powerup.alive:
                continue
            if powerup.collides_with(self.player.pos, self.player.radius):
                powerup.alive = False
                self.player.grant(powerup.kind)
                self.stats.powerups_collected += 1
                self.sounds.play("powerup", 0.6)
                return

    # --- event hooks ----------------------------------------------------
    def _on_asteroid_destroyed(self, asteroid: Asteroid) -> None:
        particles.burst(self.particles, asteroid.pos,
                        count=S.PARTICLE_COUNT_ASTEROID,
                        colour=S.COLOR_PARTICLE_HIT)
        self.sounds.play("asteroid_hit", 0.45)
        if asteroid.stage == 3:
            self.shake.kick(S.SHAKE_MAGNITUDE_BIG * 0.5,
                            S.SHAKE_DURATION_SMALL)
            self.hit_stop = max(self.hit_stop, S.HIT_STOP_BIG)
        else:
            self.shake.kick(S.SHAKE_MAGNITUDE_SMALL,
                            S.SHAKE_DURATION_SMALL)
        # Power-up drop chance
        if random.random() < S.POWERUP_DROP_CHANCE:
            kind = random.choices(S.POWERUP_TYPES,
                                  weights=S.POWERUP_TYPE_WEIGHTS, k=1)[0]
            self.powerups.append(PowerUp(asteroid.pos, kind))

    def _on_boss_killed(self, boss: BossAsteroid) -> None:
        multiplier = self._bump_combo()
        self._award_score(boss.score_value, multiplier,
                          boss.pos, colour=S.COLOR_BOSS)
        self.stats.bosses_destroyed += 1
        self.achievements.notify("boss_killed")
        particles.burst(self.particles, boss.pos,
                        count=S.PARTICLE_COUNT_DEATH * 2,
                        colour=S.COLOR_BOSS)
        self.sounds.play("death", 0.7)
        self.shake.kick(S.SHAKE_MAGNITUDE_BIG, S.SHAKE_DURATION_BIG)
        self.hit_stop = max(self.hit_stop, S.HIT_STOP_BOSS)
        # Boss shatters into 4 large asteroids
        self.asteroids.extend(boss.shatter())
        # Always drops a smart bomb (rare and earned)
        self.powerups.append(PowerUp(boss.pos, "smart"))

    def _on_player_hit(self, cause: str) -> None:
        self.lives -= 1
        particles.burst(self.particles, self.player.pos,
                        count=S.PARTICLE_COUNT_DEATH,
                        colour=S.COLOR_PARTICLE_DEATH)
        self.sounds.play("death", 0.7)
        self.shake.kick(S.SHAKE_MAGNITUDE_BIG, S.SHAKE_DURATION_BIG)
        self.flash_time = S.DAMAGE_FLASH_TIME
        if cause == "self_bullet":
            self.achievements.notify("self_sniper")
        if self.lives <= 0:
            self.player.destroy()
            # Capture the death-ghost trail before resetting things
            self.ghost_trail = list(self.player.position_history)
            self.ghost_total_time = max(0.001, len(self.ghost_trail) / S.FPS)
            self.ghost_play_time = 0.0
            self._record_high_score()
        else:
            self.player.reset()

    def _record_high_score(self) -> None:
        if self.highscores.is_new_high(self.score):
            self.last_run_new_high = True
        if self.last_run_new_high:
            # Ask the player to type their name
            self.pending_name_score = self.score
            self.pending_name_wave = self.wave
            self.name_buffer = ""
            self.state = STATE_NAME_ENTRY
        else:
            self.last_run_rank = self.highscores.add(self.score, self.wave)
            self.state = STATE_GAME_OVER

    # --- draw ------------------------------------------------------------
    def _draw(self) -> None:
        shake = self.shake.offset()
        # Camera offset is the *opposite* of the player's velocity direction —
        # i.e. the world parallaxes against the ship's motion so it feels
        # like the world reacts to the player.
        cam_x = int(-self.camera_offset.x)
        cam_y = int(-self.camera_offset.y)
        offset = (shake[0] + cam_x, shake[1] + cam_y)
        self.starfield.draw(self.screen)

        if self.state == STATE_MENU:
            self._draw_menu_world(offset)
        else:
            self._draw_world(offset)

        # Damage flash (red tint) on top of the world
        if self.flash_time > 0:
            self._red_flash()

        # State-specific overlays / HUD
        if self.state == STATE_MENU:
            self._draw_menu_ui()
        elif self.state == STATE_PLAYING:
            self._draw_hud()
            self._draw_wave_banner()
            self._draw_low_life_vignette()
            self._draw_boss_warning()
        elif self.state == STATE_PAUSED:
            self._draw_hud()
            self._draw_paused()
        elif self.state == STATE_GAME_OVER:
            self._draw_hud()
            self._draw_ghost_trail(offset)
            self._draw_game_over()
        elif self.state == STATE_NAME_ENTRY:
            self._draw_hud()
            self._draw_name_entry()

        if self.show_help:
            self._draw_help()

        self._draw_toast()

        pygame.display.flip()

    def _draw_world(self, offset: tuple[int, int]) -> None:
        for asteroid in self.asteroids:
            asteroid.draw(self.screen, offset)
        for boss in self.bosses:
            boss.draw(self.screen, offset)
        for powerup in self.powerups:
            powerup.draw(self.screen, offset)
        for ufo in self.ufos:
            ufo.draw(self.screen, offset)
        for bullet in self.bullets:
            bullet.draw(self.screen, offset)
        for particle in self.particles:
            particle.draw(self.screen, offset)
        # Reload ring around the player when shoot cooldown is active
        self._draw_reload_ring(offset)
        self.player.draw(self.screen, offset)
        # Floating score popups sit above everything in-world
        for popup in self.popups:
            popup.draw(self.screen, self.popup_font, offset)

    def _draw_reload_ring(self, offset: tuple[int, int]) -> None:
        if not self.player.alive or self.player.shoot_cd <= 0:
            return
        fraction = max(0.0, min(1.0, self.player.shoot_cd / S.PLAYER_SHOOT_COOLDOWN))
        cx = int(self.player.pos.x + offset[0])
        cy = int(self.player.pos.y + offset[1])
        # Draw an arc that shrinks back to zero as the cooldown drops to 0.
        # `pygame.draw.arc` uses radians; full circle is 0 to 2π.
        # We start at the top (−π/2) and sweep clockwise proportional to fraction.
        if fraction < 0.05:
            return
        rect = (
            cx - S.RELOAD_RING_RADIUS, cy - S.RELOAD_RING_RADIUS,
            S.RELOAD_RING_RADIUS * 2, S.RELOAD_RING_RADIUS * 2,
        )
        import math as _m
        start = -_m.pi / 2
        end = start + 2 * _m.pi * fraction
        pygame.draw.arc(self.screen, S.COLOR_PLAYER_THRUST,
                        rect, start, end, 2)

    def _draw_menu_world(self, offset: tuple[int, int]) -> None:
        for a in self._menu_asteroids:
            a.draw(self.screen, offset)
        self._draw_menu_demo_ship(offset)

    def _red_flash(self) -> None:
        # Alpha proportional to remaining flash time
        alpha = int(120 * (self.flash_time / S.DAMAGE_FLASH_TIME))
        surf = pygame.Surface(
            (S.SCREEN_WIDTH, S.SCREEN_HEIGHT), pygame.SRCALPHA,
        )
        surf.fill((*S.DAMAGE_FLASH_COLOR, alpha))
        self.screen.blit(surf, (0, 0))

    # --- HUD / overlays -------------------------------------------------
    def _draw_hud(self) -> None:
        score_surf = self.hud_font.render(
            f"SCORE  {self.score:06d}", True, S.COLOR_HUD,
        )
        self.screen.blit(score_surf, (S.HUD_MARGIN, S.HUD_MARGIN))

        wave_surf = self.hud_font.render(
            f"WAVE  {self.wave:02d}", True, S.COLOR_HUD,
        )
        self.screen.blit(
            wave_surf,
            (S.SCREEN_WIDTH // 2 - wave_surf.get_width() // 2, S.HUD_MARGIN),
        )

        # Lives: small ship icons instead of a numeric readout
        self._draw_life_icons()

        # Best score
        best = self.highscores.best()
        if best > 0:
            best_surf = self.small_font.render(
                f"BEST  {best:06d}", True, S.COLOR_HUD,
            )
            self.screen.blit(
                best_surf,
                (S.HUD_MARGIN, S.HUD_MARGIN + S.HUD_FONT_SIZE + 4),
            )

        # Combo
        if self.combo >= 2:
            combo_surf = self.hud_font.render(
                f"x{self.combo}", True, S.COLOR_ACCENT,
            )
            self.screen.blit(
                combo_surf,
                (S.HUD_MARGIN,
                 S.HUD_MARGIN + S.HUD_FONT_SIZE + S.SMALL_FONT_SIZE + 8),
            )
            # Combo decay bar
            bar_w = 90
            bar_h = 4
            fill = max(0, int(bar_w * self.combo_timer / S.COMBO_WINDOW))
            bar_y = S.HUD_MARGIN + S.HUD_FONT_SIZE + S.SMALL_FONT_SIZE + 8 + S.HUD_FONT_SIZE + 2
            pygame.draw.rect(self.screen, (60, 60, 80),
                             (S.HUD_MARGIN, bar_y, bar_w, bar_h))
            pygame.draw.rect(self.screen, S.COLOR_ACCENT,
                             (S.HUD_MARGIN, bar_y, fill, bar_h))

        # Power-up bars (right side under lives)
        bar_y = S.HUD_MARGIN + S.HUD_FONT_SIZE + 6
        if self.player.shield:
            self._draw_status_chip(
                "SHIELD", S.COLOR_SHIELD, full=1.0, y=bar_y,
            )
            bar_y += S.SMALL_FONT_SIZE + 10
        if self.player.triple_time > 0:
            self._draw_status_chip(
                "TRIPLE", S.COLOR_TRIPLE,
                full=self.player.triple_time / S.PLAYER_TRIPLE_SHOT_TIME,
                y=bar_y,
            )
            bar_y += S.SMALL_FONT_SIZE + 10
        if self.player.smart_bombs > 0:
            text = f"BOMB x{self.player.smart_bombs}"
            self._draw_status_chip(text, S.COLOR_SMART, full=1.0, y=bar_y)
            bar_y += S.SMALL_FONT_SIZE + 10
        if self.player.hyperspace_cd > 0:
            self._draw_status_chip(
                "HYPER", (140, 140, 180),
                full=1 - (self.player.hyperspace_cd / S.HYPERSPACE_COOLDOWN),
                y=bar_y,
            )

        # Bottom hint
        hint = self.small_font.render(
            "X warp   B bomb   P pause   H help   F11 fullscreen",
            True, (120, 130, 150),
        )
        self.screen.blit(
            hint,
            (S.SCREEN_WIDTH // 2 - hint.get_width() // 2,
             S.SCREEN_HEIGHT - S.SMALL_FONT_SIZE - 8),
        )

    def _draw_life_icons(self) -> None:
        """Render remaining lives as small triangle ship icons."""
        label = self.small_font.render("LIVES", True, S.COLOR_HUD)
        label_x = S.SCREEN_WIDTH - S.HUD_MARGIN - 14 * 3 - 8 - label.get_width()
        self.screen.blit(label, (label_x, S.HUD_MARGIN + 2))

        icon_y = S.HUD_MARGIN + S.HUD_FONT_SIZE // 2 - 6
        for i in range(self.lives):
            x = S.SCREEN_WIDTH - S.HUD_MARGIN - (i + 1) * 16
            pts = [
                (x, icon_y),
                (x - 6, icon_y + 12),
                (x + 6, icon_y + 12),
            ]
            pygame.draw.polygon(self.screen, S.COLOR_PLAYER, pts, width=2)
        # Empty slots greyed out to show original life count
        for i in range(self.lives, S.PLAYER_LIVES):
            x = S.SCREEN_WIDTH - S.HUD_MARGIN - (i + 1) * 16
            pts = [
                (x, icon_y),
                (x - 6, icon_y + 12),
                (x + 6, icon_y + 12),
            ]
            pygame.draw.polygon(self.screen, (60, 70, 90), pts, width=1)

    def _draw_low_life_vignette(self) -> None:
        """Pulsing red glow around the screen edges when on last life."""
        if self.state != STATE_PLAYING or self.lives > 1 or not self.player.alive:
            return
        # Pulse intensity from 0.4 to 1.0
        phase = (pygame.time.get_ticks() / 1000.0) * S.LOW_LIFE_VIGNETTE_PULSE
        intensity = 0.4 + 0.6 * (0.5 + 0.5 * math.sin(phase * 2 * math.pi))
        # Build a vignette: alpha is high at the edges, low in the centre.
        # Cheap version: 4 thick coloured rectangles around the edges with
        # decreasing alpha toward the centre.
        layers = 5
        for i in range(layers, 0, -1):
            alpha = int(35 * (i / layers) * intensity)
            thickness = 12 + (layers - i) * 18
            colour = (220, 30, 30, alpha)
            surf = pygame.Surface(
                (S.SCREEN_WIDTH, S.SCREEN_HEIGHT), pygame.SRCALPHA,
            )
            pygame.draw.rect(
                surf, colour,
                (0, 0, S.SCREEN_WIDTH, S.SCREEN_HEIGHT),
                width=thickness,
            )
            self.screen.blit(surf, (0, 0))

    def _draw_boss_warning(self) -> None:
        if self.boss_warning_time <= 0:
            return
        phase = self.boss_warning_time / S.BOSS_WARNING_TIME
        # Pulse text alpha between 140 and 255 — always legible, never harsh.
        flash_alpha = int(140 + 115 * (0.5 + 0.5 * math.sin(phase * 8)))
        # Use the smaller title font (56pt) instead of banner_font (72pt)
        # so the text fits inside the warning plate.
        warning_font = self.title_font
        text = "WARNING - BOSS APPROACHING"
        surf = warning_font.render(text, True, S.COLOR_BOSS)
        surf.set_alpha(flash_alpha)
        rect_w = surf.get_width() + 80
        rect_h = surf.get_height() + 24
        rect_x = S.SCREEN_WIDTH // 2 - rect_w // 2
        rect_y = S.SCREEN_HEIGHT // 2 - rect_h // 2 - 60
        # Background plate — semi-transparent dark red with bright outline
        bg = pygame.Surface((rect_w, rect_h), pygame.SRCALPHA)
        bg.fill((30, 0, 10, 200))
        pygame.draw.rect(bg, S.COLOR_BOSS,
                         (0, 0, rect_w, rect_h), width=3)
        self.screen.blit(bg, (rect_x, rect_y))
        self.screen.blit(
            surf,
            (S.SCREEN_WIDTH // 2 - surf.get_width() // 2, rect_y + 12),
        )

    def _draw_status_chip(self, text: str, colour: tuple[int, int, int],
                          *, full: float, y: int) -> None:
        """One-line power-up readout with a small progress bar to the right."""
        text_surf = self.small_font.render(text, True, colour)
        bar_w = 80
        bar_h = 5
        total_w = text_surf.get_width() + 10 + bar_w
        x = S.SCREEN_WIDTH - S.HUD_MARGIN - total_w
        self.screen.blit(text_surf, (x, y))
        bx = x + text_surf.get_width() + 10
        by = y + (S.SMALL_FONT_SIZE // 2) - 2
        pygame.draw.rect(self.screen, (60, 60, 80), (bx, by, bar_w, bar_h))
        fill = max(0, min(1.0, full))
        pygame.draw.rect(self.screen, colour,
                         (bx, by, int(bar_w * fill), bar_h))

    def _draw_wave_banner(self) -> None:
        if self.wave_banner <= 0:
            return
        # Skip the wave banner while a boss warning is on so they don't overlap.
        if self.boss_warning_time > 0:
            return
        alpha_t = self.wave_banner / S.WAVE_BANNER_TIME
        # Fade in then out (peak in the middle)
        alpha = int(255 * min(1.0, 1.0 - abs(alpha_t - 0.5) * 1.5))
        if alpha <= 0:
            return
        is_boss = (self.wave % S.BOSS_WAVE_INTERVAL == 0)
        text = f"WAVE  {self.wave:02d}" + ("   BOSS!" if is_boss else "")
        colour = S.COLOR_BOSS if is_boss else S.COLOR_PLAYER
        surf = self.banner_font.render(text, True, colour)
        surf.set_alpha(alpha)
        self.screen.blit(
            surf,
            (S.SCREEN_WIDTH // 2 - surf.get_width() // 2,
             S.SCREEN_HEIGHT // 2 - surf.get_height() // 2 - 80),
        )

    def _draw_menu_ui(self) -> None:
        # Title bobs slightly to feel alive
        bob = int(6 * (1 + (self.menu_anim_t * 1.2) % 2 - 1))  # subtle
        self._draw_center_title("ASTEROID COMMANDER",
                                y_offset=-110 + bob // 2)
        prompt = self.hud_font.render(
            "ARROWS/WASD: move   SPACE: fire   X: warp   B: bomb",
            True, S.COLOR_HUD,
        )
        self.screen.blit(
            prompt,
            (S.SCREEN_WIDTH // 2 - prompt.get_width() // 2,
             S.SCREEN_HEIGHT // 2 - 30),
        )
        prompt2 = self.small_font.render(
            "P pause   H help   ESC quit", True, (160, 170, 190),
        )
        self.screen.blit(
            prompt2,
            (S.SCREEN_WIDTH // 2 - prompt2.get_width() // 2,
             S.SCREEN_HEIGHT // 2 - 5),
        )
        start = self.hud_font.render(
            "PRESS ENTER TO START", True, S.COLOR_ACCENT,
        )
        self.screen.blit(
            start,
            (S.SCREEN_WIDTH // 2 - start.get_width() // 2,
             S.SCREEN_HEIGHT // 2 + 30),
        )

        top = self.highscores.top()
        if top:
            heading = self.small_font.render(
                "HIGH SCORES", True, S.COLOR_HUD,
            )
            self.screen.blit(
                heading,
                (S.SCREEN_WIDTH // 2 - heading.get_width() // 2,
                 S.SCREEN_HEIGHT // 2 + 80),
            )
            for i, entry in enumerate(top[:5]):
                name = entry.get("name", "PLAYER")
                line = self.small_font.render(
                    f"{i + 1}.  {name:<8}  {entry['score']:06d}    W{entry['wave']:02d}",
                    True, S.COLOR_HUD,
                )
                self.screen.blit(
                    line,
                    (S.SCREEN_WIDTH // 2 - line.get_width() // 2,
                     S.SCREEN_HEIGHT // 2 + 105
                     + i * (S.SMALL_FONT_SIZE + 4)),
                )

        ach_line = self.small_font.render(
            f"ACHIEVEMENTS  {self.achievements.all_unlocked_count()}/"
            f"{self.achievements.total_count()}",
            True, (160, 170, 190),
        )
        self.screen.blit(
            ach_line,
            (S.SCREEN_WIDTH // 2 - ach_line.get_width() // 2,
             S.SCREEN_HEIGHT - 30),
        )

    def _draw_paused(self) -> None:
        self._dim_overlay(120)
        self._draw_center_title("PAUSED", y_offset=-10)
        prompt = self.hud_font.render(
            "Press P to resume   ESC to menu", True, S.COLOR_HUD,
        )
        self.screen.blit(
            prompt,
            (S.SCREEN_WIDTH // 2 - prompt.get_width() // 2,
             S.SCREEN_HEIGHT // 2 + 50),
        )

    def _draw_game_over(self) -> None:
        self._dim_overlay(140)
        self._draw_center_title("GAME OVER", y_offset=-140,
                                color=S.COLOR_ACCENT)
        # Animate the score in — alpha fades, scale eases from 1.5x to 1.0x
        t = self.score_insert_t
        final = self.hud_font.render(
            f"FINAL SCORE  {self.score:06d}", True, S.COLOR_HUD,
        )
        if t < 1.0:
            scale = 1.0 + (1.0 - t) * 0.6
            new_size = (
                int(final.get_width() * scale),
                int(final.get_height() * scale),
            )
            final = pygame.transform.smoothscale(final, new_size)
            final.set_alpha(int(255 * t))
        self.screen.blit(
            final,
            (S.SCREEN_WIDTH // 2 - final.get_width() // 2,
             S.SCREEN_HEIGHT // 2 - 70 - (final.get_height() - 22) // 2),
        )

        if self.last_run_new_high:
            tag = self.hud_font.render(
                "NEW HIGH SCORE!", True, S.COLOR_TRIPLE,
            )
            self.screen.blit(
                tag,
                (S.SCREEN_WIDTH // 2 - tag.get_width() // 2,
                 S.SCREEN_HEIGHT // 2 - 40),
            )
        elif self.last_run_rank:
            tag = self.small_font.render(
                f"Ranked #{self.last_run_rank} on the leaderboard.",
                True, S.COLOR_HUD,
            )
            self.screen.blit(
                tag,
                (S.SCREEN_WIDTH // 2 - tag.get_width() // 2,
                 S.SCREEN_HEIGHT // 2 - 35),
            )

        # End-of-run stats
        acc_pct = int(self.stats.accuracy * 100)
        lines = [
            ("Asteroids", str(self.stats.asteroids_destroyed)),
            ("UFOs",      str(self.stats.ufos_destroyed)),
            ("Bosses",    str(self.stats.bosses_destroyed)),
            ("Accuracy",  f"{acc_pct}%"),
            ("Max combo", f"x{self.stats.max_combo}"),
            ("Time",      f"{int(self.stats.time_alive):d}s"),
        ]
        block_y = S.SCREEN_HEIGHT // 2 - 5
        for i, (label, value) in enumerate(lines):
            l = self.small_font.render(label, True, S.COLOR_HUD)
            v = self.small_font.render(value, True, S.COLOR_TRIPLE)
            row_y = block_y + i * (S.SMALL_FONT_SIZE + 4)
            self.screen.blit(l, (S.SCREEN_WIDTH // 2 - 110, row_y))
            self.screen.blit(
                v,
                (S.SCREEN_WIDTH // 2 + 110 - v.get_width(), row_y),
            )

        again = self.hud_font.render(
            "PRESS ENTER TO PLAY AGAIN", True, S.COLOR_HUD,
        )
        self.screen.blit(
            again,
            (S.SCREEN_WIDTH // 2 - again.get_width() // 2,
             S.SCREEN_HEIGHT - 90),
        )

    def _draw_ghost_trail(self, offset: tuple[int, int]) -> None:
        """Animate a 'ghost' tracing the last few seconds of the player's path."""
        if not self.ghost_trail:
            return
        # We play back across ghost_total_time seconds, advancing through
        # ghost_play_time fraction of the trail.
        fraction = min(1.0, self.ghost_play_time / max(self.ghost_total_time, 1e-6))
        index = int(fraction * (len(self.ghost_trail) - 1))
        # Draw the older portion as a fading line
        for i in range(0, index, 2):
            x, y, _a = self.ghost_trail[i]
            alpha = int(180 * (i / max(index, 1)))
            r = max(1, int(2 + 3 * (i / max(index, 1))))
            pygame.draw.circle(self.screen, (alpha, alpha, alpha),
                               (int(x + offset[0]), int(y + offset[1])), r)
        # Marker at current ghost position
        if 0 <= index < len(self.ghost_trail):
            gx, gy, _ = self.ghost_trail[index]
            pygame.draw.circle(self.screen, S.COLOR_PLAYER,
                               (int(gx + offset[0]),
                                int(gy + offset[1])), 4, width=1)

    def _draw_name_entry(self) -> None:
        self._dim_overlay(170)
        self._draw_center_title("NEW HIGH SCORE!",
                                y_offset=-80, color=S.COLOR_TRIPLE)
        prompt = self.hud_font.render(
            f"SCORE {self.pending_name_score:06d}   ENTER YOUR NAME",
            True, S.COLOR_HUD,
        )
        self.screen.blit(
            prompt,
            (S.SCREEN_WIDTH // 2 - prompt.get_width() // 2,
             S.SCREEN_HEIGHT // 2 - 10),
        )
        # Show the buffer with a blinking cursor
        cursor = "_" if int(time.time() * 2) % 2 == 0 else " "
        display = self.name_buffer + cursor
        if not display:
            display = cursor
        name_surf = self.title_font.render(display, True, S.COLOR_TRIPLE)
        self.screen.blit(
            name_surf,
            (S.SCREEN_WIDTH // 2 - name_surf.get_width() // 2,
             S.SCREEN_HEIGHT // 2 + 30),
        )
        hint = self.small_font.render(
            "ENTER to confirm   BACKSPACE to delete   ESC to skip",
            True, S.COLOR_HUD,
        )
        self.screen.blit(
            hint,
            (S.SCREEN_WIDTH // 2 - hint.get_width() // 2,
             S.SCREEN_HEIGHT // 2 + 110),
        )

    def _draw_help(self) -> None:
        self._dim_overlay(190)
        title = self.title_font.render("HOW TO PLAY", True, S.COLOR_PLAYER)
        self.screen.blit(
            title,
            (S.SCREEN_WIDTH // 2 - title.get_width() // 2, 60),
        )

        lines = [
            ("ARROWS / WASD", "Rotate and thrust your ship"),
            ("SPACE", "Fire bullets (hold to auto-fire)"),
            ("X", "Hyperspace jump (random teleport)"),
            ("B", "Detonate smart bomb (if you have any)"),
            ("P", "Pause / resume"),
            ("H", "Toggle this overlay"),
            ("F11", "Toggle fullscreen / windowed"),
            ("ENTER", "Start / restart"),
            ("ESC", "Quit from menu, or back to menu"),
            ("", ""),
            ("BULLET WRAP", "Your own red bullets CAN kill you on return"),
            ("SHIELD",      "Absorbs one hit (cyan ring)"),
            ("TRIPLE-SHOT", "Three bullets at once for 10 s"),
            ("SMART BOMB",  "Clears the screen on press B"),
            ("UFO",         "Hostile saucer that fires at you"),
            ("BOSS",        "Mega-rock every 5 waves; takes many hits"),
            ("COMBO",       "Quick hits multiply your score up to x8"),
        ]
        y = 150
        for left, right in lines:
            if not left and not right:
                y += 6
                continue
            left_surf = self.hud_font.render(left, True, S.COLOR_TRIPLE)
            right_surf = self.hud_font.render(right, True, S.COLOR_HUD)
            self.screen.blit(left_surf, (S.SCREEN_WIDTH // 2 - 360, y))
            self.screen.blit(right_surf, (S.SCREEN_WIDTH // 2 - 80, y))
            y += S.HUD_FONT_SIZE + 4

        footer = self.small_font.render(
            "Press H again to close.", True, S.COLOR_HUD,
        )
        self.screen.blit(
            footer,
            (S.SCREEN_WIDTH // 2 - footer.get_width() // 2,
             S.SCREEN_HEIGHT - 50),
        )

    def _draw_toast(self) -> None:
        if self._toast is None:
            return
        title, desc, ttl = self._toast
        alpha = min(1.0, ttl / 0.4)
        chip_w = 420
        chip_h = 56
        chip_x = S.SCREEN_WIDTH - chip_w - S.HUD_MARGIN
        chip_y = S.SCREEN_HEIGHT - chip_h - 40
        surf = pygame.Surface((chip_w, chip_h), pygame.SRCALPHA)
        surf.fill((25, 30, 55, int(220 * alpha)))
        pygame.draw.rect(
            surf, (*S.COLOR_TRIPLE, int(255 * alpha)),
            (0, 0, chip_w, chip_h), width=2,
        )
        title_s = self.hud_font.render("ACHIEVEMENT", True, S.COLOR_TRIPLE)
        ach_s = self.small_font.render(f"{title} — {desc}", True, S.COLOR_HUD)
        surf.blit(title_s, (10, 6))
        surf.blit(ach_s, (10, 6 + S.HUD_FONT_SIZE + 4))
        self.screen.blit(surf, (chip_x, chip_y))

    def _dim_overlay(self, alpha: int) -> None:
        overlay = pygame.Surface(
            (S.SCREEN_WIDTH, S.SCREEN_HEIGHT), pygame.SRCALPHA,
        )
        overlay.fill((0, 0, 0, alpha))
        self.screen.blit(overlay, (0, 0))

    def _draw_center_title(self, text: str, y_offset: int = 0,
                           color: tuple[int, int, int] = S.COLOR_PLAYER) -> None:
        surf = self.title_font.render(text, True, color)
        self.screen.blit(
            surf,
            (S.SCREEN_WIDTH // 2 - surf.get_width() // 2,
             S.SCREEN_HEIGHT // 2 - surf.get_height() // 2 + y_offset),
        )
