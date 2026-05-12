"""Player ship — rotation, thrust with inertia, shooting, respawn invulnerability."""
from __future__ import annotations

import math
import pygame

from . import settings as S
from .utils import angle_to_vector, wrap_position
from .bullet import Bullet


class Player:
    def __init__(self) -> None:
        self.pos = pygame.Vector2(S.SCREEN_WIDTH / 2, S.SCREEN_HEIGHT / 2)
        self.vel = pygame.Vector2(0, 0)
        self.angle = 0.0                  # degrees, 0 = pointing up
        self.radius = S.PLAYER_RADIUS
        self.alive = True
        self.thrusting = False
        self.shoot_cd = 0.0
        self.invuln = S.PLAYER_RESPAWN_INVULN

    # --- lifecycle -------------------------------------------------------
    def reset(self) -> None:
        self.pos.update(S.SCREEN_WIDTH / 2, S.SCREEN_HEIGHT / 2)
        self.vel.update(0, 0)
        self.angle = 0.0
        self.alive = True
        self.invuln = S.PLAYER_RESPAWN_INVULN
        self.shoot_cd = 0.0

    def is_vulnerable(self) -> bool:
        return self.alive and self.invuln <= 0

    # --- frame update ----------------------------------------------------
    def update(self, dt: float, keys) -> None:
        if not self.alive:
            return

        # Rotation
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.angle -= S.PLAYER_ROT_SPEED * dt
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.angle += S.PLAYER_ROT_SPEED * dt

        # Thrust
        self.thrusting = keys[pygame.K_UP] or keys[pygame.K_w]
        if self.thrusting:
            self.vel += angle_to_vector(self.angle) * S.PLAYER_ACCEL * dt

        # Friction + clamp
        self.vel *= S.PLAYER_FRICTION
        if self.vel.length_squared() > S.PLAYER_MAX_SPEED ** 2:
            self.vel.scale_to_length(S.PLAYER_MAX_SPEED)

        self.pos += self.vel * dt
        wrap_position(self.pos)

        # Timers
        self.shoot_cd = max(0.0, self.shoot_cd - dt)
        self.invuln = max(0.0, self.invuln - dt)

    def try_shoot(self) -> Bullet | None:
        """Spawn a bullet if the cooldown has elapsed."""
        if not self.alive or self.shoot_cd > 0:
            return None
        self.shoot_cd = S.PLAYER_SHOOT_COOLDOWN
        direction = angle_to_vector(self.angle)
        muzzle = self.pos + direction * self.radius
        return Bullet(muzzle, direction * S.BULLET_SPEED + self.vel)

    def destroy(self) -> None:
        self.alive = False

    # --- rendering -------------------------------------------------------
    def _ship_points(self) -> list[pygame.Vector2]:
        """Triangle silhouette, transformed to current position + angle."""
        nose = pygame.Vector2(0, -self.radius * 1.4)
        left = pygame.Vector2(-self.radius * 0.9, self.radius * 0.9)
        right = pygame.Vector2(self.radius * 0.9, self.radius * 0.9)
        pts = []
        rad = math.radians(self.angle)
        cos_a, sin_a = math.cos(rad), math.sin(rad)
        for p in (nose, left, right):
            rx = p.x * cos_a - p.y * sin_a
            ry = p.x * sin_a + p.y * cos_a
            pts.append(pygame.Vector2(self.pos.x + rx, self.pos.y + ry))
        return pts

    def draw(self, surface: pygame.Surface) -> None:
        if not self.alive:
            return
        # Blink while invulnerable
        if self.invuln > 0 and int(self.invuln * 10) % 2 == 0:
            return

        pts = self._ship_points()
        pygame.draw.polygon(surface, S.COLOR_PLAYER, pts, width=2)

        if self.thrusting:
            # Flame behind the ship
            back = (pts[1] + pts[2]) * 0.5
            flame_dir = angle_to_vector(self.angle) * -1
            tip = back + flame_dir * (self.radius * 0.9)
            pygame.draw.polygon(
                surface,
                S.COLOR_PLAYER_THRUST,
                [pts[1] * 0.7 + pts[2] * 0.3, tip, pts[2] * 0.7 + pts[1] * 0.3],
                width=2,
            )
