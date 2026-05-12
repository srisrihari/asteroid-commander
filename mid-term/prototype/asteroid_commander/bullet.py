"""Bullets — short-lived projectiles fired by the player."""
from __future__ import annotations

import pygame

from . import settings as S
from .utils import wrap_position


class Bullet:
    def __init__(self, pos: pygame.Vector2, vel: pygame.Vector2) -> None:
        self.pos = pygame.Vector2(pos)
        self.vel = pygame.Vector2(vel)
        self.ttl = S.BULLET_LIFETIME
        self.radius = S.BULLET_RADIUS
        self.alive = True

    def update(self, dt: float) -> None:
        self.pos += self.vel * dt
        wrap_position(self.pos)
        self.ttl -= dt
        if self.ttl <= 0:
            self.alive = False

    def draw(self, surface: pygame.Surface) -> None:
        pygame.draw.circle(
            surface, S.COLOR_BULLET, (int(self.pos.x), int(self.pos.y)), self.radius
        )
