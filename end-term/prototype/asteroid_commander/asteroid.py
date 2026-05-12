"""Asteroids — jagged polygons that drift across the screen and split when shot.

Visual polish: filled interior, a darker shadow side, a brighter highlight
arc, and a handful of pre-computed "craters" so they read as rock rather
than wireframe.
"""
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

        self.rot = random.uniform(-30, 30)
        self.angle = random.uniform(0, 360)
        self.alive = True
        self.shape = self._build_shape()
        self.craters = self._build_craters()
        # Pick a visual variant so the field doesn't read as monochrome rock
        (self._fill, self._outline,
         self._crater_dark, self._crater_light) = random.choice(S.ASTEROID_VARIANTS)

    def _build_shape(self) -> list[pygame.Vector2]:
        pts: list[pygame.Vector2] = []
        n = S.ASTEROID_VERTEX_COUNT
        for i in range(n):
            theta = (i / n) * math.tau
            jitter = 1.0 + random.uniform(-S.ASTEROID_JAGGEDNESS, S.ASTEROID_JAGGEDNESS)
            r = self.radius * jitter
            pts.append(pygame.Vector2(math.cos(theta) * r,
                                      math.sin(theta) * r))
        return pts

    def _build_craters(self) -> list[tuple[pygame.Vector2, int]]:
        """A handful of small crater spots — pre-computed positions/sizes."""
        n = max(2, self.radius // 12)
        out: list[tuple[pygame.Vector2, int]] = []
        for _ in range(n):
            theta = random.uniform(0, math.tau)
            dist = random.uniform(0.1, 0.55) * self.radius
            size = max(1, int(self.radius * random.uniform(0.07, 0.17)))
            out.append((pygame.Vector2(math.cos(theta) * dist,
                                       math.sin(theta) * dist), size))
        return out

    # --- frame update ---------------------------------------------------
    def update(self, dt: float) -> None:
        self.pos += self.vel * dt
        self.angle = (self.angle + self.rot * dt) % 360
        wrap_position(self.pos)

    # --- interaction ----------------------------------------------------
    def collides_with(self, other_pos: pygame.Vector2,
                      other_radius: float) -> bool:
        return self.pos.distance_squared_to(other_pos) <= (
            self.radius + other_radius
        ) ** 2

    def split(self) -> list["Asteroid"]:
        self.alive = False
        if self.stage <= 1:
            return []
        children: list[Asteroid] = []
        for _ in range(2):
            spread = random.uniform(-0.6, 0.6)
            new_vel = self.vel.rotate_rad(spread) * random.uniform(1.1, 1.4)
            children.append(Asteroid(self.pos, stage=self.stage - 1, vel=new_vel))
        return children

    # --- rendering ------------------------------------------------------
    def draw(self, surface: pygame.Surface,
             offset: tuple[int, int] = (0, 0)) -> None:
        rad = math.radians(self.angle)
        cos_a, sin_a = math.cos(rad), math.sin(rad)
        ox, oy = offset
        pts = [
            (
                int(self.pos.x + p.x * cos_a - p.y * sin_a + ox),
                int(self.pos.y + p.x * sin_a + p.y * cos_a + oy),
            )
            for p in self.shape
        ]
        # Filled interior so it doesn't read as pure wireframe
        pygame.draw.polygon(surface, self._fill, pts)
        pygame.draw.polygon(surface, self._outline, pts, width=2)

        # Crater speckles — rotated and offset with the body
        for local, size in self.craters:
            rx = local.x * cos_a - local.y * sin_a
            ry = local.x * sin_a + local.y * cos_a
            px = int(self.pos.x + rx + ox)
            py = int(self.pos.y + ry + oy)
            pygame.draw.circle(surface, self._crater_dark, (px, py), size)
            pygame.draw.circle(surface, self._crater_light,
                               (px - max(1, size // 3),
                                py - max(1, size // 3)),
                               max(1, size // 3))
