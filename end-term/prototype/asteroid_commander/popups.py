"""Floating score popups — text that drifts upward and fades.

Spawned at the position of a destroyed entity. Carries the points
gained and the combo multiplier so the player can see exactly what
they earned.
"""
from __future__ import annotations

import pygame

from . import settings as S


class ScorePopup:
    __slots__ = ("pos", "vel", "ttl", "max_ttl", "text", "colour")

    def __init__(self, pos: pygame.Vector2, text: str,
                 colour: tuple[int, int, int]) -> None:
        self.pos = pygame.Vector2(pos)
        self.vel = pygame.Vector2(0, -S.SCORE_POPUP_RISE)
        self.ttl = S.SCORE_POPUP_LIFETIME
        self.max_ttl = S.SCORE_POPUP_LIFETIME
        self.text = text
        self.colour = colour

    def update(self, dt: float) -> None:
        self.pos += self.vel * dt
        # Decelerate as it floats up so it eases to a stop
        self.vel *= 0.94
        self.ttl -= dt

    @property
    def alive(self) -> bool:
        return self.ttl > 0

    def draw(self, surface: pygame.Surface, font: pygame.font.Font,
             offset: tuple[int, int] = (0, 0)) -> None:
        if self.max_ttl <= 0:
            return
        alpha = max(0.0, self.ttl / self.max_ttl)
        # Fade and slight scale-down at the very end
        text_surf = font.render(self.text, True, self.colour)
        text_surf.set_alpha(int(255 * alpha))
        x = int(self.pos.x + offset[0]) - text_surf.get_width() // 2
        y = int(self.pos.y + offset[1]) - text_surf.get_height() // 2
        surface.blit(text_surf, (x, y))
