"""Main game orchestrator — state machine, input routing, wave spawning."""
from __future__ import annotations

import math
import random
import sys
import pygame

from . import settings as S
from .asteroid import Asteroid
from .bullet import Bullet
from .player import Player
from .starfield import Starfield


# Game states
STATE_MENU = "menu"
STATE_PLAYING = "playing"
STATE_GAME_OVER = "game_over"


class Game:
    def __init__(self) -> None:
        pygame.init()
        pygame.display.set_caption(S.TITLE)
        self.screen = pygame.display.set_mode((S.SCREEN_WIDTH, S.SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()

        self.hud_font = pygame.font.SysFont("consolas", S.HUD_FONT_SIZE, bold=True)
        self.title_font = pygame.font.SysFont("consolas", S.TITLE_FONT_SIZE, bold=True)

        self.starfield = Starfield()
        self.state = STATE_MENU
        self._reset_run()

    # --- run management --------------------------------------------------
    def _reset_run(self) -> None:
        self.player = Player()
        self.bullets: list[Bullet] = []
        self.asteroids: list[Asteroid] = []
        self.score = 0
        self.lives = S.PLAYER_LIVES
        self.wave = 0
        self.wave_timer = 0.0
        self._spawn_wave()

    def _spawn_wave(self) -> None:
        self.wave += 1
        count = S.STARTING_WAVE_COUNT + (self.wave - 1) * S.WAVE_INCREMENT
        for _ in range(count):
            self.asteroids.append(self._spawn_large_asteroid())

    def _spawn_large_asteroid(self) -> Asteroid:
        # Spawn outside a safety circle around the player to avoid unfair deaths
        while True:
            x = random.uniform(0, S.SCREEN_WIDTH)
            y = random.uniform(0, S.SCREEN_HEIGHT)
            if pygame.Vector2(x, y).distance_to(self.player.pos) > S.ASTEROID_SPAWN_MARGIN * 2:
                return Asteroid(pygame.Vector2(x, y), stage=3)

    # --- main loop -------------------------------------------------------
    def run(self) -> None:
        while True:
            dt = self.clock.tick(S.FPS) / 1000.0
            self._handle_events()
            self._update(dt)
            self._draw()

    # --- events ----------------------------------------------------------
    def _handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit(0)
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit(0)
                if self.state == STATE_MENU and event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    self._reset_run()
                    self.state = STATE_PLAYING
                elif self.state == STATE_GAME_OVER and event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    self._reset_run()
                    self.state = STATE_PLAYING
                elif self.state == STATE_PLAYING and event.key == pygame.K_SPACE:
                    b = self.player.try_shoot()
                    if b is not None:
                        self.bullets.append(b)

    # --- update ----------------------------------------------------------
    def _update(self, dt: float) -> None:
        if self.state != STATE_PLAYING:
            return

        keys = pygame.key.get_pressed()
        self.player.update(dt, keys)

        # Hold-to-fire feels better than tap-only
        if keys[pygame.K_SPACE]:
            b = self.player.try_shoot()
            if b is not None:
                self.bullets.append(b)

        for bullet in self.bullets:
            bullet.update(dt)
        for asteroid in self.asteroids:
            asteroid.update(dt)

        self._resolve_collisions()

        # Cull dead entities
        self.bullets = [b for b in self.bullets if b.alive]
        self.asteroids = [a for a in self.asteroids if a.alive]

        # Wave progression
        if not self.asteroids:
            self.wave_timer += dt
            if self.wave_timer >= S.WAVE_CLEAR_DELAY:
                self.wave_timer = 0.0
                self._spawn_wave()

    def _resolve_collisions(self) -> None:
        # Bullets vs asteroids
        for bullet in self.bullets:
            if not bullet.alive:
                continue
            for asteroid in self.asteroids:
                if not asteroid.alive:
                    continue
                if asteroid.collides_with(bullet.pos, bullet.radius):
                    bullet.alive = False
                    self.score += asteroid.score_value
                    self.asteroids.extend(asteroid.split())
                    break

        # Player vs asteroids
        if self.player.is_vulnerable():
            for asteroid in self.asteroids:
                if asteroid.collides_with(self.player.pos, self.player.radius):
                    self._on_player_hit()
                    break

    def _on_player_hit(self) -> None:
        self.lives -= 1
        if self.lives <= 0:
            self.player.destroy()
            self.state = STATE_GAME_OVER
        else:
            self.player.reset()

    # --- draw ------------------------------------------------------------
    def _draw(self) -> None:
        self.screen.fill(S.COLOR_BG)
        self.starfield.draw(self.screen)

        for asteroid in self.asteroids:
            asteroid.draw(self.screen)
        for bullet in self.bullets:
            bullet.draw(self.screen)
        self.player.draw(self.screen)

        if self.state == STATE_MENU:
            self._draw_menu()
        elif self.state == STATE_PLAYING:
            self._draw_hud()
        elif self.state == STATE_GAME_OVER:
            self._draw_hud()
            self._draw_game_over()

        pygame.display.flip()

    def _draw_hud(self) -> None:
        score_surf = self.hud_font.render(f"SCORE  {self.score:06d}", True, S.COLOR_HUD)
        self.screen.blit(score_surf, (S.HUD_MARGIN, S.HUD_MARGIN))

        wave_surf = self.hud_font.render(f"WAVE  {self.wave:02d}", True, S.COLOR_HUD)
        self.screen.blit(
            wave_surf,
            (S.SCREEN_WIDTH // 2 - wave_surf.get_width() // 2, S.HUD_MARGIN),
        )

        lives_surf = self.hud_font.render(f"LIVES  {self.lives}", True, S.COLOR_HUD)
        self.screen.blit(
            lives_surf,
            (S.SCREEN_WIDTH - lives_surf.get_width() - S.HUD_MARGIN, S.HUD_MARGIN),
        )

    def _draw_menu(self) -> None:
        self._draw_center_title("ASTEROID COMMANDER", y_offset=-80)
        prompt = self.hud_font.render(
            "ARROWS / WASD: move   SPACE: fire   ESC: quit", True, S.COLOR_HUD
        )
        self.screen.blit(
            prompt,
            (S.SCREEN_WIDTH // 2 - prompt.get_width() // 2, S.SCREEN_HEIGHT // 2 + 20),
        )
        start = self.hud_font.render("PRESS ENTER TO START", True, S.COLOR_ACCENT)
        self.screen.blit(
            start,
            (S.SCREEN_WIDTH // 2 - start.get_width() // 2, S.SCREEN_HEIGHT // 2 + 70),
        )

    def _draw_game_over(self) -> None:
        overlay = pygame.Surface((S.SCREEN_WIDTH, S.SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 140))
        self.screen.blit(overlay, (0, 0))
        self._draw_center_title("GAME OVER", y_offset=-40, color=S.COLOR_ACCENT)
        final = self.hud_font.render(
            f"FINAL SCORE  {self.score:06d}", True, S.COLOR_HUD
        )
        self.screen.blit(
            final,
            (S.SCREEN_WIDTH // 2 - final.get_width() // 2, S.SCREEN_HEIGHT // 2 + 30),
        )
        again = self.hud_font.render("PRESS ENTER TO PLAY AGAIN", True, S.COLOR_HUD)
        self.screen.blit(
            again,
            (S.SCREEN_WIDTH // 2 - again.get_width() // 2, S.SCREEN_HEIGHT // 2 + 70),
        )

    def _draw_center_title(self, text: str, y_offset: int = 0,
                           color: tuple[int, int, int] = S.COLOR_PLAYER) -> None:
        surf = self.title_font.render(text, True, color)
        self.screen.blit(
            surf,
            (S.SCREEN_WIDTH // 2 - surf.get_width() // 2,
             S.SCREEN_HEIGHT // 2 - surf.get_height() // 2 + y_offset),
        )
