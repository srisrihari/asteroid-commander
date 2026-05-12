"""Shared drawing helpers for visual polish.

Glow effects, rotated polygon helpers, and laser-bolt rendering live
here so every entity type can use the same idiom.
"""
from __future__ import annotations

import math

import pygame


def rotate_points(points: list[pygame.Vector2], angle_deg: float,
                  pos: pygame.Vector2,
                  offset: tuple[int, int] = (0, 0)) -> list[tuple[int, int]]:
    """Rotate model-space points and translate them to screen space."""
    rad = math.radians(angle_deg)
    cos_a, sin_a = math.cos(rad), math.sin(rad)
    ox, oy = offset
    out: list[tuple[int, int]] = []
    for p in points:
        rx = p.x * cos_a - p.y * sin_a
        ry = p.x * sin_a + p.y * cos_a
        out.append((int(pos.x + rx + ox), int(pos.y + ry + oy)))
    return out


def draw_glow_circle(surface: pygame.Surface, centre: tuple[int, int],
                     radius: int, colour: tuple[int, int, int],
                     *, layers: int = 4, alpha_peak: int = 90) -> None:
    """Draw a soft additive glow at `centre` with given peak alpha.

    Cheap: 4–5 alpha-blended circle layers of decreasing alpha and
    increasing radius give a convincing soft halo without expensive
    blurring.
    """
    for i in range(layers, 0, -1):
        r = int(radius * (1 + 0.45 * (i / layers)))
        alpha = int(alpha_peak * (i / layers) ** 2)
        glow = pygame.Surface((r * 2 + 2, r * 2 + 2), pygame.SRCALPHA)
        pygame.draw.circle(glow, (*colour, alpha), (r + 1, r + 1), r)
        surface.blit(
            glow, (centre[0] - r - 1, centre[1] - r - 1),
            special_flags=pygame.BLEND_RGBA_ADD,
        )


def draw_laser_bolt(surface: pygame.Surface,
                    pos: tuple[float, float],
                    vel: tuple[float, float],
                    colour: tuple[int, int, int],
                    glow_colour: tuple[int, int, int],
                    *, length: int = 10, width: int = 3) -> None:
    """Elongated laser bolt with a soft glow behind it."""
    vx, vy = vel
    speed = math.hypot(vx, vy)
    if speed < 1e-3:
        # Fallback to a small dot if velocity is zero
        cx, cy = int(pos[0]), int(pos[1])
        draw_glow_circle(surface, (cx, cy), width + 1, glow_colour,
                         layers=3, alpha_peak=110)
        pygame.draw.circle(surface, colour, (cx, cy), width)
        return
    dx, dy = vx / speed, vy / speed
    head = (pos[0] + dx * length * 0.5, pos[1] + dy * length * 0.5)
    tail = (pos[0] - dx * length * 0.5, pos[1] - dy * length * 0.5)
    # Glow around the bolt
    cx, cy = int(pos[0]), int(pos[1])
    draw_glow_circle(surface, (cx, cy), width + 2, glow_colour,
                     layers=4, alpha_peak=90)
    pygame.draw.line(surface, colour, head, tail, width)
    pygame.draw.circle(surface, colour,
                       (int(head[0]), int(head[1])),
                       max(1, width // 2 + 1))
