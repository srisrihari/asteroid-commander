"""Power-ups — floating pickups dropped occasionally by destroyed asteroids."""
from __future__ import annotations

import math
import random

import pygame

from . import settings as S
from .utils import wrap_position


class PowerUp:
    def __init__(self, pos: pygame.Vector2, kind: str) -> None:
        assert kind in S.POWERUP_TYPES, f"unknown power-up kind: {kind}"
        self.kind = kind
        self.pos = pygame.Vector2(pos)
        # Slow drift so the pickup feels alive but stays grabbable
        angle = random.uniform(0, math.tau)
        self.vel = pygame.Vector2(math.cos(angle), math.sin(angle)) * 30
        self.radius = S.POWERUP_RADIUS
        self.ttl = S.POWERUP_LIFETIME
        self.alive = True
        self.spin = 0.0

    def update(self, dt: float) -> None:
        self.pos += self.vel * dt
        wrap_position(self.pos)
        self.ttl -= dt
        self.spin = (self.spin + 120 * dt) % 360
        if self.ttl <= 0:
            self.alive = False

    def collides_with(self, other_pos: pygame.Vector2,
                      other_radius: float) -> bool:
        return self.pos.distance_squared_to(other_pos) <= (
            self.radius + other_radius
        ) ** 2

    def draw(self, surface: pygame.Surface,
             offset: tuple[int, int] = (0, 0)) -> None:
        # Blink during last 2 seconds as a visual cue that it's about to disappear
        if self.ttl < 2.0 and int(self.ttl * 8) % 2 == 0:
            return

        from .draw_fx import draw_glow_circle
        cx = int(self.pos.x + offset[0])
        cy = int(self.pos.y + offset[1])

        colour = {
            "shield": S.COLOR_SHIELD,
            "triple": S.COLOR_TRIPLE,
            "smart":  S.COLOR_SMART,
        }[self.kind]
        # Outer glow so power-ups feel like they're radiating energy
        draw_glow_circle(
            surface, (cx, cy), self.radius, colour,
            layers=4, alpha_peak=70,
        )
        pygame.draw.circle(surface, colour, (cx, cy), self.radius, width=2)

        # Inner glyph differs per kind so the player can tell them apart
        if self.kind == "shield":
            pygame.draw.circle(surface, colour, (cx, cy),
                               self.radius - 5, width=1)
        elif self.kind == "triple":
            for ang in (-30, 0, 30):
                rad = math.radians(ang + self.spin)
                px = cx + int(math.cos(rad) * 5)
                py = cy + int(math.sin(rad) * 5)
                pygame.draw.circle(surface, colour, (px, py), 2)
        else:  # smart bomb — pulsing inner dot
            pulse = int(2 + 3 * (0.5 + 0.5 * math.sin(self.spin * 0.1)))
            pygame.draw.circle(surface, colour, (cx, cy), pulse)
