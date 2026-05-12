"""Background ambience — starfield + soft nebula blobs.

Both are pure cosmetic. Drawn once into a pre-rendered surface at
startup so the per-frame cost is just one blit.
"""
from __future__ import annotations

import random

import pygame

from . import settings as S


class Starfield:
    def __init__(self, count: int = 140) -> None:
        # Pre-render the whole background — nebula + stars — into a single
        # surface. The game loop then just blits this surface each frame.
        self._bg = pygame.Surface((S.SCREEN_WIDTH, S.SCREEN_HEIGHT))
        self._bg.fill(S.COLOR_BG)
        self._paint_nebula(self._bg)
        self._paint_stars(self._bg, count)

    @staticmethod
    def _paint_nebula(surface: pygame.Surface) -> None:
        """Soft tinted blobs to break up the flat black background.

        We use *regular* alpha-blending (not additive) and very low
        alpha values so the effect is subtle — barely-there hints of
        colour rather than a glowing fog. Additive blending tends to
        wash everything out very quickly when blobs overlap.
        """
        palette = [
            (30, 18, 50),     # dim purple
            (16, 28, 50),     # dim blue
            (40, 22, 45),     # dim magenta
        ]
        for _ in range(S.NEBULA_BLOB_COUNT):
            cx = random.uniform(0, S.SCREEN_WIDTH)
            cy = random.uniform(0, S.SCREEN_HEIGHT)
            colour = random.choice(palette)
            base_r = random.randint(180, 320)
            steps = 6
            for i in range(steps, 0, -1):
                r = int(base_r * (i / steps))
                alpha = int(20 * (i / steps) ** 2)
                blob = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
                pygame.draw.circle(
                    blob, (*colour, alpha), (r, r), r,
                )
                surface.blit(blob, (int(cx - r), int(cy - r)))

    @staticmethod
    def _paint_stars(surface: pygame.Surface, count: int) -> None:
        for _ in range(count):
            x = random.randint(0, S.SCREEN_WIDTH - 1)
            y = random.randint(0, S.SCREEN_HEIGHT - 1)
            # Vary brightness so stars feel layered
            shade = random.choice((90, 130, 170, 200, 230))
            size = random.choice((1, 1, 1, 2))
            surface.fill((shade, shade, shade + 20 if shade < 230 else shade),
                         (x, y, size, size))

    def draw(self, surface: pygame.Surface) -> None:
        surface.blit(self._bg, (0, 0))
