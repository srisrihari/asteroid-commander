"""Boss asteroid — a stage-4 mega rock that takes multiple hits.

Spawns at multiples of BOSS_WAVE_INTERVAL. Drifts slowly, has a visible
HP bar, and shatters into four large stage-3 asteroids when destroyed.
"""
from __future__ import annotations

import math
import random

import pygame

from . import settings as S
from .asteroid import Asteroid
from .utils import wrap_position


class BossAsteroid:
    def __init__(self, pos: pygame.Vector2, hp: int = S.BOSS_HP_BASE) -> None:
        self.pos = pygame.Vector2(pos)
        angle = random.uniform(0, math.tau)
        self.vel = pygame.Vector2(math.cos(angle), math.sin(angle)) * S.BOSS_SPEED
        self.radius = S.BOSS_RADIUS
        self.hp = hp
        self.max_hp = hp
        self.alive = True
        self.rot = random.uniform(-20, 20)
        self.angle = random.uniform(0, 360)
        self.shape = self._build_shape()
        self.flash = 0.0       # brief white flash after being hit
        # Boss is "stage 4" semantically, but it's its own class so it
        # doesn't go through the normal split() path.
        self.score_value = S.BOSS_SCORE

    @staticmethod
    def _build_shape() -> list[pygame.Vector2]:
        pts: list[pygame.Vector2] = []
        n = 17  # more vertices for a more imposing silhouette
        for i in range(n):
            theta = (i / n) * math.tau
            jitter = 1.0 + random.uniform(-0.18, 0.18)
            r = S.BOSS_RADIUS * jitter
            pts.append(pygame.Vector2(math.cos(theta) * r, math.sin(theta) * r))
        return pts

    # --- frame update ---------------------------------------------------
    def update(self, dt: float) -> None:
        self.pos += self.vel * dt
        self.angle = (self.angle + self.rot * dt) % 360
        wrap_position(self.pos)
        if self.flash > 0:
            self.flash = max(0.0, self.flash - dt)

    # --- interaction ----------------------------------------------------
    def collides_with(self, other_pos: pygame.Vector2,
                      other_radius: float) -> bool:
        return self.pos.distance_squared_to(other_pos) <= (
            self.radius + other_radius
        ) ** 2

    def hit(self, damage: int = 1) -> bool:
        """Apply damage. Returns True if the boss is now dead."""
        self.hp = max(0, self.hp - damage)
        self.flash = 0.12
        if self.hp <= 0:
            self.alive = False
            return True
        return False

    def shatter(self) -> list[Asteroid]:
        """Spawn four large asteroids drifting outward."""
        children: list[Asteroid] = []
        for i in range(4):
            theta = (i / 4) * math.tau + random.uniform(-0.4, 0.4)
            direction = pygame.Vector2(math.cos(theta), math.sin(theta))
            new_vel = direction * random.uniform(80, 130)
            spawn = self.pos + direction * (self.radius * 0.6)
            children.append(Asteroid(spawn, stage=3, vel=new_vel))
        return children

    # --- rendering ------------------------------------------------------
    def draw(self, surface: pygame.Surface,
             offset: tuple[int, int] = (0, 0)) -> None:
        from .draw_fx import draw_glow_circle
        rad = math.radians(self.angle)
        cos_a, sin_a = math.cos(rad), math.sin(rad)
        ox, oy = offset
        cx = int(self.pos.x + ox)
        cy = int(self.pos.y + oy)

        # Menacing red glow halo
        draw_glow_circle(
            surface, (cx, cy), self.radius + 4, S.COLOR_BOSS,
            layers=5, alpha_peak=80,
        )

        # Filled body
        pts = [
            (
                int(self.pos.x + p.x * cos_a - p.y * sin_a + ox),
                int(self.pos.y + p.x * sin_a + p.y * cos_a + oy),
            )
            for p in self.shape
        ]
        # Darker core with a slight pulse based on HP fraction
        hp_frac = self.hp / self.max_hp if self.max_hp else 0
        core_colour = (
            int(70 + (255 - 70) * (1 - hp_frac) * 0.25),  # gets redder as it dies
            20, 30,
        )
        pygame.draw.polygon(surface, core_colour, pts)

        # Hit flash turns the outline white briefly
        outline_colour = (255, 255, 255) if self.flash > 0 else S.COLOR_BOSS
        pygame.draw.polygon(surface, outline_colour, pts, width=3)

        # Cracks: as HP drops, lines appear from the centre to the rim.
        # Each crack lasts for the rest of the boss's life; we make them
        # deterministic from `hits_taken` so they don't flicker.
        hits_taken = self.max_hp - self.hp
        for i in range(hits_taken):
            # Pseudo-random angle per crack index (stable for this boss)
            t = (i * 47 + 13) % 360
            crack_rad = math.radians(t)
            end_x = cx + int(math.cos(crack_rad) * self.radius * 0.85)
            end_y = cy + int(math.sin(crack_rad) * self.radius * 0.85)
            pygame.draw.line(surface, (255, 220, 200),
                             (cx, cy), (end_x, end_y), 2)
            # Branch lines for drama
            branch_rad = crack_rad + 0.4
            mid_x = cx + int(math.cos(crack_rad) * self.radius * 0.5)
            mid_y = cy + int(math.sin(crack_rad) * self.radius * 0.5)
            bend_x = mid_x + int(math.cos(branch_rad) * self.radius * 0.25)
            bend_y = mid_y + int(math.sin(branch_rad) * self.radius * 0.25)
            pygame.draw.line(surface, (255, 180, 160),
                             (mid_x, mid_y), (bend_x, bend_y), 1)

        # HP bar above the boss (thicker now, with rounded segments)
        bar_w = int(self.radius * 1.8)
        bar_h = 8
        bar_x = int(self.pos.x - bar_w // 2 + ox)
        bar_y = int(self.pos.y - self.radius - 22 + oy)
        pygame.draw.rect(surface, (30, 10, 20),
                         (bar_x - 1, bar_y - 1, bar_w + 2, bar_h + 2))
        pygame.draw.rect(surface, (60, 60, 80),
                         (bar_x, bar_y, bar_w, bar_h))
        if self.max_hp > 0:
            fill_w = int(bar_w * hp_frac)
            pygame.draw.rect(surface, S.COLOR_BOSS,
                             (bar_x, bar_y, fill_w, bar_h))
            # Small dividers per HP unit
            for i in range(1, self.max_hp):
                dx = bar_x + int(bar_w * (i / self.max_hp))
                pygame.draw.line(surface, (30, 10, 20),
                                 (dx, bar_y), (dx, bar_y + bar_h), 1)
        pygame.draw.rect(surface, (220, 220, 240),
                         (bar_x, bar_y, bar_w, bar_h), width=1)
