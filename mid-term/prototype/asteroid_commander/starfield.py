"""Parallax starfield — cheap ambience, pure cosmetic."""
from __future__ import annotations

import random
import pygame

from . import settings as S


class Starfield:
    def __init__(self, count: int = 120) -> None:
        self.stars = [
            (
                random.uniform(0, S.SCREEN_WIDTH),
                random.uniform(0, S.SCREEN_HEIGHT),
                random.choice((1, 1, 1, 2)),
            )
            for _ in range(count)
        ]

    def draw(self, surface: pygame.Surface) -> None:
        for x, y, size in self.stars:
            surface.fill(S.COLOR_STAR, (int(x), int(y), size, size))
