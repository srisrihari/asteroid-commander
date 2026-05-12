"""Capture PNG screenshots of the end-term build, including the new
boss, smart-bomb, combo, ghost-trail, achievement toast and stats
features."""
from __future__ import annotations

import math
import os
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parent / "prototype"
sys.path.insert(0, str(ROOT))

import pygame  # noqa: E402

from asteroid_commander.game import (  # noqa: E402
    Game, STATE_MENU, STATE_PLAYING, STATE_PAUSED,
    STATE_GAME_OVER, STATE_NAME_ENTRY,
)
from asteroid_commander.asteroid import Asteroid  # noqa: E402
from asteroid_commander.boss import BossAsteroid  # noqa: E402
from asteroid_commander.bullet import Bullet  # noqa: E402
from asteroid_commander.powerup import PowerUp  # noqa: E402
from asteroid_commander.ufo import UFO  # noqa: E402
from asteroid_commander import particles as P  # noqa: E402
from asteroid_commander import settings as S  # noqa: E402


OUT_DIR = Path(__file__).resolve().parent / "screenshots"
OUT_DIR.mkdir(exist_ok=True)


def save(game: Game, name: str) -> Path:
    game._draw()
    path = OUT_DIR / name
    pygame.image.save(game.screen, str(path))
    print(f"  wrote {path}")
    return path


def isolate_home(game: Game) -> None:
    """Reroute Path.home so we don't touch the user's real home dir."""
    from pathlib import Path as _P
    tmp = _P(tempfile.mkdtemp())
    _P.home = staticmethod(lambda: tmp)
    from asteroid_commander.highscore import HighScores
    from asteroid_commander.achievements import Achievements
    game.highscores = HighScores()
    game.achievements = Achievements()


def main() -> None:
    game = Game()
    isolate_home(game)
    # Seed a leaderboard
    for s, w, n in [
        (24180, 12, "SRIHARI"),
        (15400, 9, "ACE"),
        (8920, 6, "PILOT"),
        (4310, 4, "ROOKIE"),
        (1080, 2, "NEWBIE"),
    ]:
        game.highscores.add(s, w, name=n)
    # Seed some achievements
    for k in ("first_blood", "wave_5", "wave_10", "shield_save",
              "ufo_killed", "hyperspace"):
        game.achievements.notify(k)
    game.achievements.pending.clear()    # drop the toast queue

    # --- 1) Menu (now nicer background + leaderboard with names) ------
    game.state = STATE_MENU
    save(game, "01_menu.png")

    # --- 2) Mid-game action with everything visible --------------------
    game._reset_run()
    game.state = STATE_PLAYING
    game.score = 12480
    game.wave = 4

    game.player.pos = pygame.Vector2(280, 380)
    game.player.vel = pygame.Vector2(120, -60)
    game.player.angle = 35.0
    game.player.thrusting = True
    game.player.invuln = 0.0
    game.player.shield = True
    game.player.triple_time = 7.4
    game.player.smart_bombs = 2
    game.combo = 5
    game.combo_timer = 1.4
    game.stats.max_combo = 6

    game.asteroids = [
        Asteroid(pygame.Vector2(760, 180), stage=3,
                 vel=pygame.Vector2(-40, 30)),
        Asteroid(pygame.Vector2(620, 470), stage=2,
                 vel=pygame.Vector2(-80, -20)),
        Asteroid(pygame.Vector2(880, 520), stage=1,
                 vel=pygame.Vector2(-60, -40)),
        Asteroid(pygame.Vector2(420, 140), stage=2,
                 vel=pygame.Vector2(30, 70)),
        Asteroid(pygame.Vector2(160, 620), stage=1,
                 vel=pygame.Vector2(90, -30)),
    ]
    # Triple-shot bullet trail
    for step in range(4):
        for ang_off in (-S.PLAYER_TRIPLE_SHOT_SPREAD, 0,
                        S.PLAYER_TRIPLE_SHOT_SPREAD):
            angle = game.player.angle + ang_off
            d = pygame.Vector2(math.sin(math.radians(angle)),
                               -math.cos(math.radians(angle)))
            origin = game.player.pos + d * (game.player.radius + step * 36)
            game.bullets.append(Bullet(origin, d * S.BULLET_SPEED))

    # Thrust trail particles behind the ship
    for step in range(8):
        back = pygame.Vector2(
            -math.sin(math.radians(game.player.angle)),
            math.cos(math.radians(game.player.angle)),
        )
        spawn = game.player.pos + back * (game.player.radius + step * 6)
        ttl = 0.4 * (1 - step / 9)
        game.particles.append(
            P.Particle(spawn, back * 50, S.THRUST_TRAIL_COLOR,
                       ttl, size=2)
        )

    # Floating power-ups (one of each)
    game.powerups = [
        PowerUp(pygame.Vector2(500, 350), "shield"),
        PowerUp(pygame.Vector2(820, 360), "triple"),
        PowerUp(pygame.Vector2(700, 260), "smart"),
    ]
    # A UFO too
    game.ufos = [UFO(pygame.Vector2(870, 280),
                     pygame.Vector2(-S.UFO_SPEED, 0))]
    # Particle debris from a recent impact
    P.burst(game.particles, pygame.Vector2(450, 250),
            count=18, colour=S.COLOR_PARTICLE_HIT)
    # Toast in the corner
    game._toast = ("Saved By The Bell",
                   "Have a shield absorb a hit", S.ACHIEVEMENT_TOAST_TIME)
    # Some floating score popups too
    from asteroid_commander.popups import ScorePopup
    game.popups = [
        ScorePopup(pygame.Vector2(620, 470), "+150 x3", S.COLOR_HUD),
        ScorePopup(pygame.Vector2(420, 140), "+60 x2", S.COLOR_HUD),
        ScorePopup(pygame.Vector2(870, 280), "+600 x3", S.COLOR_UFO),
    ]
    save(game, "02_gameplay.png")
    game._toast = None

    # --- 3) Boss fight -----------------------------------------------
    game._reset_run()
    game.state = STATE_PLAYING
    game.score = 8420
    game.wave = 5
    game.combo = 3; game.combo_timer = 1.0
    game.player.pos = pygame.Vector2(280, 460)
    game.player.angle = -20
    game.player.invuln = 0.0
    game.player.triple_time = 4.2
    game.bosses = [BossAsteroid(pygame.Vector2(720, 280),
                                hp=S.BOSS_HP_BASE)]
    game.bosses[0].hp = 5     # damaged so the bar is half-full
    game.asteroids = [
        Asteroid(pygame.Vector2(180, 200), stage=2),
        Asteroid(pygame.Vector2(540, 590), stage=1),
        Asteroid(pygame.Vector2(900, 600), stage=2),
    ]
    # Bullets streaming toward the boss
    for step in range(5):
        d = pygame.Vector2(0.85, -0.5).normalize()
        origin = game.player.pos + d * (game.player.radius + step * 30)
        game.bullets.append(Bullet(origin, d * S.BULLET_SPEED))
    # Wave banner faintly visible
    game.wave_banner = 1.6
    save(game, "03_boss_fight.png")

    # --- 3b) Boss warning banner ----------------------------------
    game._reset_run()
    game.state = STATE_PLAYING
    game.score = 7140
    game.wave = 5
    game.player.pos = pygame.Vector2(500, 360)
    game.player.invuln = 0.0
    game.asteroids = [
        Asteroid(pygame.Vector2(180, 220), stage=3),
        Asteroid(pygame.Vector2(820, 460), stage=2),
    ]
    game.boss_warning_time = S.BOSS_WARNING_TIME * 0.6
    save(game, "03b_boss_warning.png")

    # --- 4) Bullet wrap-around demonstration -------------------------
    game._reset_run()
    game.state = STATE_PLAYING
    game.score = 3120
    game.wave = 6
    game.player.pos = pygame.Vector2(512, 360)
    game.player.angle = 0
    game.player.vel = pygame.Vector2(0, 0)
    game.player.thrusting = False
    game.player.invuln = 0.0

    armed_specs = [
        (pygame.Vector2(120, 200), pygame.Vector2(0, -300), True),
        (pygame.Vector2(900, 500), pygame.Vector2(0, 320), True),
        (pygame.Vector2(720, 100), pygame.Vector2(-300, 0), True),
        (pygame.Vector2(512, 330), pygame.Vector2(0, -300), False),
    ]
    for pos, vel, armed in armed_specs:
        b = Bullet(pos, vel, from_player=True)
        b.arming_time = 0.0 if armed else S.BULLET_ARMING_TIME
        game.bullets.append(b)
    game.asteroids = [
        Asteroid(pygame.Vector2(300, 240), stage=2),
        Asteroid(pygame.Vector2(680, 540), stage=3),
        Asteroid(pygame.Vector2(180, 580), stage=1),
    ]
    save(game, "04_bullet_wrap.png")

    # --- 5) How-to-play overlay --------------------------------------
    game._reset_run()
    game.state = STATE_PLAYING
    game.player.pos = pygame.Vector2(512, 360)
    game.player.invuln = 0.0
    game.show_help = True
    save(game, "05_help.png")
    game.show_help = False

    # --- 6) Game-over with run stats --------------------------------
    game._reset_run()
    game.state = STATE_PLAYING
    game.score = 22850
    game.wave = 11
    game.stats.asteroids_destroyed = 78
    game.stats.ufos_destroyed = 4
    game.stats.bosses_destroyed = 2
    game.stats.shots_fired = 180
    game.stats.shots_hit = 122
    game.stats.max_combo = 7
    game.stats.time_alive = 245.0
    game.lives = 0
    game.player.destroy()
    game.last_run_new_high = False
    game.last_run_rank = 2
    game.state = STATE_GAME_OVER
    # Background debris
    game.asteroids = [
        Asteroid(pygame.Vector2(180, 180), stage=3),
        Asteroid(pygame.Vector2(820, 240), stage=2),
        Asteroid(pygame.Vector2(480, 540), stage=1),
        Asteroid(pygame.Vector2(700, 480), stage=2),
    ]
    P.burst(game.particles, pygame.Vector2(512, 360),
            count=24, colour=S.COLOR_PARTICLE_DEATH)
    save(game, "06_game_over_stats.png")

    # --- 7) Name entry on new high score ----------------------------
    game._reset_run()
    game.state = STATE_NAME_ENTRY
    game.pending_name_score = 31420
    game.pending_name_wave = 13
    game.name_buffer = "SRIHARI"
    save(game, "07_name_entry.png")

    pygame.quit()


if __name__ == "__main__":
    main()
