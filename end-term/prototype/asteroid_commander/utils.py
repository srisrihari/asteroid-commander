"""Small helpers shared across game modules."""
from __future__ import annotations

import math
import pygame

from . import settings as S


def wrap_position(pos: pygame.Vector2) -> pygame.Vector2:
    """Toroidal screen wrapping — exit one edge, re-enter the opposite."""
    if pos.x < 0:
        pos.x += S.SCREEN_WIDTH
    elif pos.x >= S.SCREEN_WIDTH:
        pos.x -= S.SCREEN_WIDTH
    if pos.y < 0:
        pos.y += S.SCREEN_HEIGHT
    elif pos.y >= S.SCREEN_HEIGHT:
        pos.y -= S.SCREEN_HEIGHT
    return pos


def angle_to_vector(angle_deg: float) -> pygame.Vector2:
    """Unit vector for an angle measured clockwise from 'up' (12 o'clock)."""
    rad = math.radians(angle_deg)
    return pygame.Vector2(math.sin(rad), -math.cos(rad))
