"""Asteroids — jagged polygons that drift across the screen and split when shot."""
from __future__ import annotations

import math
import random
import pygame

from . import settings as S
from .utils import wrap_position


class Asteroid:
    def __init__(self, pos: pygame.Vector2, stage: int = 3,
                 vel: pygame.Vector2 | None = None) -> None:
        self.stage = stage
        radius, self.score_value, (spd_min, spd_max) = S.ASTEROID_SIZES[stage]
        self.radius = radius
        self.pos = pygame.Vector2(pos)

        if vel is None:
            angle = random.uniform(0, math.tau)
            speed = random.uniform(spd_min, spd_max)
            vel = pygame.Vector2(math.cos(angle), math.sin(angle)) * speed
        self.vel = pygame.Vector2(vel)

        self.rot = random.uniform(-30, 30)  # degrees per second
        self.angle = random.uniform(0, 360)
        self.alive = True
        self.shape = self._build_shape()

    def _build_shape(self) -> list[pygame.Vector2]:
        """Pre-compute jagged vertex offsets — cheap per-frame rendering."""
        pts: list[pygame.Vector2] = []
        n = S.ASTEROID_VERTEX_COUNT
        for i in range(n):
            theta = (i / n) * math.tau
            jitter = 1.0 + random.uniform(-S.ASTEROID_JAGGEDNESS, S.ASTEROID_JAGGEDNESS)
            r = self.radius * jitter
            pts.append(pygame.Vector2(math.cos(theta) * r, math.sin(theta) * r))
        return pts

    # --- frame update ----------------------------------------------------
    def update(self, dt: float) -> None:
        self.pos += self.vel * dt
        self.angle = (self.angle + self.rot * dt) % 360
        wrap_position(self.pos)

    # --- interaction -----------------------------------------------------
    def collides_with(self, other_pos: pygame.Vector2, other_radius: float) -> bool:
        # Circle-based broad-phase — good enough for arcade feel
        return self.pos.distance_squared_to(other_pos) <= (self.radius + other_radius) ** 2

    def split(self) -> list["Asteroid"]:
        """Return the child asteroids produced when this one is destroyed."""
        self.alive = False
        if self.stage <= 1:
            return []
        children: list[Asteroid] = []
        for _ in range(2):
            spread = random.uniform(-0.6, 0.6)
            new_vel = self.vel.rotate_rad(spread) * random.uniform(1.1, 1.4)
            children.append(Asteroid(self.pos, stage=self.stage - 1, vel=new_vel))
        return children

    # --- rendering -------------------------------------------------------
    def draw(self, surface: pygame.Surface) -> None:
        rad = math.radians(self.angle)
        cos_a, sin_a = math.cos(rad), math.sin(rad)
        pts = [
            (
                int(self.pos.x + p.x * cos_a - p.y * sin_a),
                int(self.pos.y + p.x * sin_a + p.y * cos_a),
            )
            for p in self.shape
        ]
        pygame.draw.polygon(surface, S.COLOR_ASTEROID, pts, width=2)
