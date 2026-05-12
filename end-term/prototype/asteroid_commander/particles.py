"""Short-lived coloured pixels for explosion effects.

Cheap visual punch — every destroyed asteroid (and the player on death)
spawns a burst of these. They drift outward, fade with their TTL, and
are culled when their lifetime ends.
"""
from __future__ import annotations

import math
import random

import pygame

from . import settings as S


class Particle:
    __slots__ = ("pos", "vel", "ttl", "max_ttl", "colour", "size")

    def __init__(self, pos: pygame.Vector2, vel: pygame.Vector2,
                 colour: tuple[int, int, int], ttl: float,
                 size: int = S.PARTICLE_SIZE) -> None:
        self.pos = pygame.Vector2(pos)
        self.vel = pygame.Vector2(vel)
        self.ttl = ttl
        self.max_ttl = ttl
        self.colour = colour
        self.size = size

    def update(self, dt: float) -> None:
        self.pos += self.vel * dt
        self.vel *= 0.97          # slight drag
        self.ttl -= dt

    @property
    def alive(self) -> bool:
        return self.ttl > 0

    def draw(self, surface: pygame.Surface,
             offset: tuple[int, int] = (0, 0)) -> None:
        # Fade by scaling brightness with remaining lifetime
        if self.max_ttl <= 0:
            return
        alpha = max(0.0, self.ttl / self.max_ttl)
        r = int(self.colour[0] * alpha)
        g = int(self.colour[1] * alpha)
        b = int(self.colour[2] * alpha)
        x = int(self.pos.x + offset[0])
        y = int(self.pos.y + offset[1])
        # Faint halo so particles glow rather than look like raw pixels
        if alpha > 0.25:
            halo_alpha = int(70 * alpha)
            halo_r = self.size + 2
            halo = pygame.Surface((halo_r * 2, halo_r * 2), pygame.SRCALPHA)
            pygame.draw.circle(
                halo, (r, g, b, halo_alpha),
                (halo_r, halo_r), halo_r,
            )
            surface.blit(
                halo, (x - halo_r + self.size // 2,
                       y - halo_r + self.size // 2),
                special_flags=pygame.BLEND_RGBA_ADD,
            )
        surface.fill((r, g, b), (x, y, self.size, self.size))


def burst(particles: list[Particle], pos: pygame.Vector2, *,
          count: int, colour: tuple[int, int, int]) -> None:
    """Append `count` new particles fanning out from `pos`."""
    for _ in range(count):
        angle = random.uniform(0, math.tau)
        speed = random.uniform(*S.PARTICLE_SPEED)
        vel = pygame.Vector2(math.cos(angle), math.sin(angle)) * speed
        ttl = random.uniform(*S.PARTICLE_LIFETIME)
        particles.append(Particle(pos, vel, colour, ttl))
