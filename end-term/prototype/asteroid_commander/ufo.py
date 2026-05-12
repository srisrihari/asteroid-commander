"""Hostile UFO — periodic enemy that flies across the screen and fires at the player.

Behaviour: pick a side of the screen, fly horizontally across with small
vertical jitter. Every UFO_FIRE_INTERVAL seconds it fires a bullet aimed
at the player's current position.
"""
from __future__ import annotations

import math
import random

import pygame

from . import settings as S
from .bullet import Bullet


class UFO:
    def __init__(self, pos: pygame.Vector2, vel: pygame.Vector2) -> None:
        self.pos = pygame.Vector2(pos)
        self.vel = pygame.Vector2(vel)
        self.radius = S.UFO_RADIUS
        self.fire_timer = S.UFO_FIRE_INTERVAL * random.uniform(0.5, 1.0)
        self.alive = True
        # Slight vertical wobble for character
        self.wobble_phase = random.uniform(0, math.tau)

    @classmethod
    def spawn(cls) -> "UFO":
        # Pick an edge (left or right) and a vertical position not too close
        # to the screen edges.
        from_left = random.random() < 0.5
        y = random.uniform(80, S.SCREEN_HEIGHT - 80)
        if from_left:
            pos = pygame.Vector2(-S.UFO_RADIUS - 4, y)
            vel = pygame.Vector2(S.UFO_SPEED, 0)
        else:
            pos = pygame.Vector2(S.SCREEN_WIDTH + S.UFO_RADIUS + 4, y)
            vel = pygame.Vector2(-S.UFO_SPEED, 0)
        return cls(pos, vel)

    def is_off_screen(self) -> bool:
        margin = self.radius + 20
        return (self.pos.x < -margin or self.pos.x > S.SCREEN_WIDTH + margin
                or self.pos.y < -margin or self.pos.y > S.SCREEN_HEIGHT + margin)

    def update(self, dt: float, player_pos: pygame.Vector2 | None) -> Bullet | None:
        self.pos += self.vel * dt
        # Vertical wobble
        self.wobble_phase += dt * 2.0
        self.pos.y += math.sin(self.wobble_phase) * 14 * dt

        if self.is_off_screen():
            self.alive = False
            return None

        # Fire periodically at the player's current position
        if player_pos is None:
            return None
        self.fire_timer -= dt
        if self.fire_timer <= 0:
            self.fire_timer = S.UFO_FIRE_INTERVAL
            return self._fire(player_pos)
        return None

    def _fire(self, target: pygame.Vector2) -> Bullet:
        direction = target - self.pos
        if direction.length_squared() == 0:
            direction = pygame.Vector2(1, 0)
        else:
            direction = direction.normalize()
        return Bullet(
            self.pos + direction * (self.radius + 2),
            direction * S.UFO_BULLET_SPEED,
            from_player=False,
            lifetime=S.UFO_BULLET_LIFETIME,
        )

    def collides_with(self, other_pos: pygame.Vector2,
                      other_radius: float) -> bool:
        return self.pos.distance_squared_to(other_pos) <= (
            self.radius + other_radius
        ) ** 2

    def draw(self, surface: pygame.Surface,
             offset: tuple[int, int] = (0, 0)) -> None:
        from .draw_fx import draw_glow_circle
        cx = int(self.pos.x + offset[0])
        cy = int(self.pos.y + offset[1])
        r = self.radius

        # Soft pink glow halo so it pops against dark space
        draw_glow_circle(
            surface, (cx, cy), r + 2, S.COLOR_UFO,
            layers=3, alpha_peak=60,
        )

        # Body: filled flat saucer
        saucer_rect = (cx - r, cy - r // 2, r * 2, r)
        pygame.draw.ellipse(surface, (50, 20, 45), saucer_rect)
        pygame.draw.ellipse(surface, S.COLOR_UFO, saucer_rect, width=2)

        # Dome: filled half-circle on top
        dome_rect = (cx - r // 2, cy - r + 2, r, r)
        pygame.draw.ellipse(surface, (80, 30, 70), dome_rect)
        pygame.draw.arc(
            surface, S.COLOR_UFO, dome_rect, 0, math.pi, 2,
        )

        # Bottom belt of pulsing cabin lights — number scales with size
        light_phase = (pygame.time.get_ticks() / 200.0)
        light_count = 4
        for i in range(light_count):
            lx = cx + int((i - (light_count - 1) / 2) * (r * 0.4))
            ly = cy + r // 4
            pulse = 0.4 + 0.6 * (0.5 + 0.5 * math.sin(light_phase + i))
            radius = max(1, int(2 + pulse))
            colour = (
                int(255 * pulse),
                int(220 * pulse),
                int(255 * pulse),
            )
            pygame.draw.circle(surface, colour, (lx, ly), radius)
