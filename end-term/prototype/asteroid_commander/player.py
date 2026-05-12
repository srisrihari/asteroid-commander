"""Player ship — physics, shooting, power-ups, hyperspace, smart-bomb, trails."""
from __future__ import annotations

import math
import random
from collections import deque

import pygame

from . import settings as S
from .draw_fx import draw_glow_circle, rotate_points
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
        # Power-ups
        self.shield = False              # ablative hit absorber
        self.triple_time = 0.0           # remaining seconds of triple-shot
        self.smart_bombs = S.PLAYER_SMART_INITIAL
        # Hyperspace
        self.hyperspace_cd = 0.0
        # Death-ghost trail (used by Game on death to play a short ghost)
        self.position_history: deque[tuple[float, float, float]] = deque(
            maxlen=S.GHOST_TRAIL_LENGTH,
        )
        # Thrust trail particle spawner timing
        self._thrust_emit_timer = 0.0

    # --- lifecycle -------------------------------------------------------
    def reset(self) -> None:
        self.pos.update(S.SCREEN_WIDTH / 2, S.SCREEN_HEIGHT / 2)
        self.vel.update(0, 0)
        self.angle = 0.0
        self.alive = True
        self.invuln = S.PLAYER_RESPAWN_INVULN
        self.shoot_cd = 0.0
        # Power-ups intentionally survive single-life respawns

    def full_reset(self) -> None:
        """Used by the Game when starting a brand-new run."""
        self.reset()
        self.shield = False
        self.triple_time = 0.0
        self.smart_bombs = S.PLAYER_SMART_INITIAL
        self.hyperspace_cd = 0.0
        self.position_history.clear()

    def is_vulnerable(self) -> bool:
        return self.alive and self.invuln <= 0

    # --- power-up effects -----------------------------------------------
    def grant(self, kind: str) -> None:
        if kind == "shield":
            self.shield = True
        elif kind == "triple":
            self.triple_time = S.PLAYER_TRIPLE_SHOT_TIME
        elif kind == "smart":
            self.smart_bombs += 1

    def absorb_hit(self) -> bool:
        """Consume the shield if we have one. Returns True if the hit was absorbed."""
        if self.shield:
            self.shield = False
            self.invuln = max(self.invuln, 1.0)
            return True
        return False

    def try_hyperspace(self) -> bool:
        """Teleport to a random location. Returns True if the jump fired."""
        if not self.alive or self.hyperspace_cd > 0:
            return False
        self.pos.update(
            random.uniform(80, S.SCREEN_WIDTH - 80),
            random.uniform(80, S.SCREEN_HEIGHT - 80),
        )
        self.vel.update(0, 0)
        self.hyperspace_cd = S.HYPERSPACE_COOLDOWN
        # Brief invulnerability so the player has a frame or two to react
        # to where they landed.
        self.invuln = max(self.invuln, 0.4)
        return True

    def try_smart_bomb(self) -> bool:
        """Consume one smart bomb. Returns True if one was available."""
        if self.smart_bombs <= 0:
            return False
        self.smart_bombs -= 1
        return True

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

        # Record a snapshot for the death-ghost trail
        self.position_history.append((self.pos.x, self.pos.y, self.angle))

        # Timers
        self.shoot_cd = max(0.0, self.shoot_cd - dt)
        self.invuln = max(0.0, self.invuln - dt)
        if self.triple_time > 0:
            self.triple_time = max(0.0, self.triple_time - dt)
        if self.hyperspace_cd > 0:
            self.hyperspace_cd = max(0.0, self.hyperspace_cd - dt)
        self._thrust_emit_timer = max(0.0, self._thrust_emit_timer - dt)

    def try_shoot(self) -> list[Bullet]:
        """Spawn one bullet (or three if triple-shot active)."""
        if not self.alive or self.shoot_cd > 0:
            return []
        self.shoot_cd = S.PLAYER_SHOOT_COOLDOWN

        if self.triple_time > 0:
            offsets = (-S.PLAYER_TRIPLE_SHOT_SPREAD, 0,
                       S.PLAYER_TRIPLE_SHOT_SPREAD)
        else:
            offsets = (0,)

        bullets: list[Bullet] = []
        for off in offsets:
            direction = angle_to_vector(self.angle + off)
            muzzle = self.pos + direction * self.radius
            bullets.append(Bullet(muzzle, direction * S.BULLET_SPEED + self.vel))
        return bullets

    def thrust_emit_due(self) -> bool:
        """Returns True when a new thrust trail particle should be spawned."""
        if not (self.thrusting and self.alive):
            return False
        if self._thrust_emit_timer > 0:
            return False
        self._thrust_emit_timer = S.THRUST_TRAIL_RATE
        return True

    def destroy(self) -> None:
        self.alive = False

    # --- rendering -------------------------------------------------------
    # Ship silhouette in model space (relative to centre). More refined
    # than a plain triangle: pointed nose, swept-back wings, indented stern.
    _SHIP_OUTER = [
        pygame.Vector2(0,                       -S.PLAYER_RADIUS * 1.5),  # nose
        pygame.Vector2(-S.PLAYER_RADIUS * 0.95,  S.PLAYER_RADIUS * 0.95), # left wing tip
        pygame.Vector2(-S.PLAYER_RADIUS * 0.30,  S.PLAYER_RADIUS * 0.55), # left stern inset
        pygame.Vector2(0,                        S.PLAYER_RADIUS * 0.8),  # rear notch
        pygame.Vector2( S.PLAYER_RADIUS * 0.30,  S.PLAYER_RADIUS * 0.55), # right stern inset
        pygame.Vector2( S.PLAYER_RADIUS * 0.95,  S.PLAYER_RADIUS * 0.95), # right wing tip
    ]
    # Inner accent (a smaller triangle for a "cockpit canopy" highlight).
    _SHIP_INNER = [
        pygame.Vector2(0,                       -S.PLAYER_RADIUS * 0.8),
        pygame.Vector2(-S.PLAYER_RADIUS * 0.35,  S.PLAYER_RADIUS * 0.1),
        pygame.Vector2( S.PLAYER_RADIUS * 0.35,  S.PLAYER_RADIUS * 0.1),
    ]

    def _outline_points(self, offset: tuple[int, int]) -> list[tuple[int, int]]:
        return rotate_points(self._SHIP_OUTER, self.angle, self.pos, offset)

    def draw(self, surface: pygame.Surface,
             offset: tuple[int, int] = (0, 0)) -> None:
        if not self.alive:
            return
        if self.invuln > 0 and int(self.invuln * 10) % 2 == 0:
            return

        cx = int(self.pos.x + offset[0])
        cy = int(self.pos.y + offset[1])

        # Thrust flame — drawn first so it sits behind the hull.
        if self.thrusting:
            self._draw_flame(surface, offset)

        outline = self._outline_points(offset)
        inner = rotate_points(self._SHIP_INNER, self.angle, self.pos, offset)

        # Soft glow halo for the ship
        draw_glow_circle(
            surface, (cx, cy), self.radius + 2, S.COLOR_PLAYER,
            layers=3, alpha_peak=55,
        )
        # Filled hull (dark interior to differentiate from a wireframe)
        pygame.draw.polygon(surface, (10, 22, 36), outline)
        # Inner accent (cockpit canopy)
        pygame.draw.polygon(surface, (35, 90, 130), inner)
        # Outline highlight
        pygame.draw.polygon(surface, S.COLOR_PLAYER, outline, width=2)
        # Cockpit dot
        nose_dot_x = cx + int(math.sin(math.radians(self.angle)) * -self.radius * 0.45)
        nose_dot_y = cy - int(math.cos(math.radians(self.angle)) * -self.radius * 0.45)
        pygame.draw.circle(surface, (220, 245, 255), (nose_dot_x, nose_dot_y), 2)

        # Shield ring with double-stroke for depth
        if self.shield:
            pygame.draw.circle(
                surface, S.COLOR_SHIELD, (cx, cy), self.radius + 9, width=1,
            )
            pygame.draw.circle(
                surface, S.COLOR_SHIELD, (cx, cy), self.radius + 6, width=2,
            )

        # Triple-shot indicator dots ahead of the nose
        if self.triple_time > 0:
            for ang in (-S.PLAYER_TRIPLE_SHOT_SPREAD, 0,
                        S.PLAYER_TRIPLE_SHOT_SPREAD):
                d = angle_to_vector(self.angle + ang) * (self.radius * 1.8)
                px = int(self.pos.x + d.x + offset[0])
                py = int(self.pos.y + d.y + offset[1])
                pygame.draw.circle(surface, S.COLOR_TRIPLE, (px, py), 2)

    def _draw_flame(self, surface: pygame.Surface,
                    offset: tuple[int, int]) -> None:
        """Animated thrust flame with two layered tongues that flicker."""
        # Flicker the length frame-to-frame so the flame feels alive
        flicker = 1.0 + random.uniform(-0.18, 0.18)
        outer = [
            pygame.Vector2(-S.PLAYER_RADIUS * 0.55,  S.PLAYER_RADIUS * 0.9),
            pygame.Vector2(0,
                            S.PLAYER_RADIUS * (1.55 + 0.4 * flicker)),
            pygame.Vector2( S.PLAYER_RADIUS * 0.55,  S.PLAYER_RADIUS * 0.9),
        ]
        inner = [
            pygame.Vector2(-S.PLAYER_RADIUS * 0.28,  S.PLAYER_RADIUS * 0.85),
            pygame.Vector2(0,
                            S.PLAYER_RADIUS * (1.25 + 0.3 * flicker)),
            pygame.Vector2( S.PLAYER_RADIUS * 0.28,  S.PLAYER_RADIUS * 0.85),
        ]
        outer_pts = rotate_points(outer, self.angle, self.pos, offset)
        inner_pts = rotate_points(inner, self.angle, self.pos, offset)
        pygame.draw.polygon(surface, (180, 60, 30), outer_pts)
        pygame.draw.polygon(surface, S.COLOR_PLAYER_THRUST, inner_pts)
        pygame.draw.polygon(surface, (255, 230, 140),
                            inner_pts, width=1)
