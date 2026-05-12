"""Capture PNG screenshots of the game in various states.

Runs pygame headlessly (SDL_VIDEODRIVER=dummy), drives the game loop manually
to set up visually informative frames, and saves them as PNGs for embedding
in the proposal PDF.

We curate the scenes manually rather than relying on random simulated
gameplay so that every screenshot clearly shows the mechanic it's meant
to illustrate (ship, asteroids of all sizes, bullets in flight, etc.).
"""
from __future__ import annotations

import math
import os
import sys
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parent.parent / "prototype"
sys.path.insert(0, str(ROOT))

import pygame  # noqa: E402

from asteroid_commander.game import Game, STATE_MENU, STATE_PLAYING, STATE_GAME_OVER  # noqa: E402
from asteroid_commander.asteroid import Asteroid  # noqa: E402
from asteroid_commander.bullet import Bullet  # noqa: E402

OUT_DIR = Path(__file__).resolve().parent / "screenshots"
OUT_DIR.mkdir(exist_ok=True)


def save(game: Game, name: str) -> Path:
    game._draw()
    path = OUT_DIR / name
    pygame.image.save(game.screen, str(path))
    print(f"  wrote {path}")
    return path


def bullet_towards(origin: pygame.Vector2, target: pygame.Vector2,
                   speed: float = 620.0) -> Bullet:
    direction = (target - origin)
    if direction.length_squared() > 0:
        direction = direction.normalize()
    return Bullet(origin, direction * speed)


def main() -> None:
    game = Game()

    # --- 1) Menu screen ------------------------------------------------
    game.state = STATE_MENU
    save(game, "01_menu.png")

    # --- 2) Mid-game action -------------------------------------------
    # Ship at left-centre, pointing up-right, thrusting; a spread of
    # asteroids across all three sizes; several bullets visibly streaming
    # from the ship toward the asteroids.
    game._reset_run()
    game.state = STATE_PLAYING
    game.score = 860
    game.wave = 3

    game.player.pos = pygame.Vector2(260, 380)
    game.player.vel = pygame.Vector2(120, -60)
    game.player.angle = 35.0            # up-right
    game.player.thrusting = True
    game.player.invuln = 0.0             # force visible (no blink)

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
    # Trail of bullets from the muzzle heading toward the right-side asteroids
    muzzle = game.player.pos + pygame.Vector2(
        math.sin(math.radians(game.player.angle)),
        -math.cos(math.radians(game.player.angle)),
    ) * game.player.radius
    for step in range(5):
        origin = muzzle - pygame.Vector2(
            math.sin(math.radians(game.player.angle)),
            -math.cos(math.radians(game.player.angle)),
        ) * (step * 40)
        game.bullets.append(bullet_towards(origin, pygame.Vector2(760, 180)))
    save(game, "02_gameplay.png")

    # --- 3) Split moment ----------------------------------------------
    # Show the splitting mechanic: a large asteroid in the middle, a bullet
    # about to hit it, and two freshly-split medium fragments from a
    # recent impact still close together. Ship visible off to the left.
    game._reset_run()
    game.state = STATE_PLAYING
    game.score = 1420
    game.wave = 4

    game.player.pos = pygame.Vector2(140, 420)
    game.player.vel = pygame.Vector2(0, 0)
    game.player.angle = 90.0          # pointing right
    game.player.thrusting = False
    game.player.invuln = 0.0

    # Recent split: one medium pair drifting apart from a common origin
    game.asteroids = [
        Asteroid(pygame.Vector2(500, 260), stage=2,
                 vel=pygame.Vector2(-90, -60)),
        Asteroid(pygame.Vector2(560, 300), stage=2,
                 vel=pygame.Vector2(110, 80)),
        # Large asteroid about to be hit
        Asteroid(pygame.Vector2(780, 440), stage=3,
                 vel=pygame.Vector2(-30, -10)),
        # Background stage-1 fragments
        Asteroid(pygame.Vector2(380, 560), stage=1,
                 vel=pygame.Vector2(-70, 30)),
        Asteroid(pygame.Vector2(870, 150), stage=1,
                 vel=pygame.Vector2(-50, 40)),
    ]
    # Bullet trail heading toward the large asteroid
    for step in range(4):
        origin = pygame.Vector2(300 + step * 100, 430 - step * 5)
        game.bullets.append(bullet_towards(origin, pygame.Vector2(780, 440)))
    save(game, "03_split_moment.png")

    # --- 4) Game over overlay -----------------------------------------
    game._reset_run()
    game.state = STATE_PLAYING
    game.score = 12450
    game.wave = 6
    game.lives = 0
    game.player.destroy()
    game.state = STATE_GAME_OVER
    game.asteroids = [
        Asteroid(pygame.Vector2(180, 180), stage=3),
        Asteroid(pygame.Vector2(820, 240), stage=2),
        Asteroid(pygame.Vector2(480, 540), stage=1),
        Asteroid(pygame.Vector2(700, 480), stage=2),
    ]
    save(game, "04_game_over.png")

    pygame.quit()


if __name__ == "__main__":
    main()
