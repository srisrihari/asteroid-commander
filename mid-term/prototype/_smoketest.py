"""Headless smoke test — simulate a few seconds of gameplay to catch crashes.

Runs with SDL's dummy video driver so no window opens, then drives the game
loop manually (input, update, draw) with simulated keypresses to exercise
movement, shooting, and collision paths.
"""
from __future__ import annotations

import os
import sys

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame  # noqa: E402

sys.path.insert(0, os.path.dirname(__file__))

from asteroid_commander.game import Game, STATE_PLAYING  # noqa: E402


def main() -> int:
    game = Game()
    game._reset_run()
    game.state = STATE_PLAYING

    # Force-spawn something to shoot at by running 3 seconds
    dt = 1.0 / 60.0
    for frame in range(180):
        pygame.event.pump()
        # Simulate input: thrust + rotate + shoot every 20 frames.
        # Use a defaultdict so any pygame.K_* lookup returns False by default.
        from collections import defaultdict
        keys_stub = defaultdict(bool)
        keys_stub[pygame.K_UP] = True
        keys_stub[pygame.K_RIGHT] = frame % 60 < 30
        # Bypass pygame.key.get_pressed by calling player.update directly
        game.player.update(dt, keys_stub)

        if frame % 20 == 0:
            b = game.player.try_shoot()
            if b is not None:
                game.bullets.append(b)

        for bullet in game.bullets:
            bullet.update(dt)
        for asteroid in game.asteroids:
            asteroid.update(dt)
        game._resolve_collisions()
        game.bullets = [b for b in game.bullets if b.alive]
        game.asteroids = [a for a in game.asteroids if a.alive]

        game._draw()

    print(
        f"smoketest OK: frames=180 score={game.score} lives={game.lives} "
        f"asteroids={len(game.asteroids)} bullets={len(game.bullets)}"
    )
    pygame.quit()
    return 0


if __name__ == "__main__":
    sys.exit(main())
