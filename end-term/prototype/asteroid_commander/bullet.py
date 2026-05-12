"""Bullets — short-lived projectiles.

A player bullet that wraps around the screen and comes back can kill its
own ship. To stop the muzzle from instantly hitting the player on fire,
every bullet has an `arming_time` countdown — until it hits zero the
bullet can damage asteroids but not the player. Once armed, the bullet
draws in a different colour as a fairness cue.

UFO bullets are always armed against the player from the moment they
spawn.
"""
from __future__ import annotations

import pygame

from . import settings as S
from .utils import wrap_position


class Bullet:
    def __init__(self, pos: pygame.Vector2, vel: pygame.Vector2,
                 *, from_player: bool = True,
                 lifetime: float | None = None) -> None:
        self.pos = pygame.Vector2(pos)
        self.vel = pygame.Vector2(vel)
        self.ttl = lifetime if lifetime is not None else S.BULLET_LIFETIME
        self.radius = S.BULLET_RADIUS
        self.alive = True
        self.from_player = from_player
        # Player bullets need to clear the ship before they can hit it.
        # UFO bullets are dangerous from the moment they spawn.
        self.arming_time = S.BULLET_ARMING_TIME if from_player else 0.0
        # Trail timer — how long until we drop another trail dot
        self.trail_timer = 0.0

    def update(self, dt: float) -> None:
        self.pos += self.vel * dt
        wrap_position(self.pos)
        self.ttl -= dt
        if self.arming_time > 0:
            self.arming_time = max(0.0, self.arming_time - dt)
        if self.trail_timer > 0:
            self.trail_timer = max(0.0, self.trail_timer - dt)
        if self.ttl <= 0:
            self.alive = False

    def trail_emit_due(self) -> bool:
        if self.trail_timer > 0:
            return False
        self.trail_timer = S.BULLET_TRAIL_RATE
        return True

    def is_armed_against_player(self) -> bool:
        """Can this bullet currently damage the player?"""
        return self.arming_time <= 0

    def draw(self, surface: pygame.Surface,
             offset: tuple[int, int] = (0, 0)) -> None:
        from .draw_fx import draw_laser_bolt
        if not self.from_player:
            colour = S.COLOR_UFO_BULLET
        elif self.is_armed_against_player():
            colour = S.COLOR_BULLET_ARMED
        else:
            colour = S.COLOR_BULLET
        # Glow colour is a softer version of the bullet colour
        glow = tuple(min(255, c) for c in colour)
        draw_laser_bolt(
            surface,
            (self.pos.x + offset[0], self.pos.y + offset[1]),
            (self.vel.x, self.vel.y),
            colour, glow,
            length=12, width=3,
        )
