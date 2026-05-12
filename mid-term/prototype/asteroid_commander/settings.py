"""Central configuration for Asteroid Commander.

All magic numbers live here so tuning the feel of the game is a
one-file change rather than a hunt through the codebase.
"""

# Window
SCREEN_WIDTH = 1024
SCREEN_HEIGHT = 720
FPS = 60
TITLE = "Asteroid Commander"

# Palette (retro vector arcade look)
COLOR_BG = (8, 10, 20)
COLOR_STAR = (180, 180, 220)
COLOR_PLAYER = (120, 230, 255)
COLOR_PLAYER_THRUST = (255, 180, 80)
COLOR_BULLET = (255, 240, 120)
COLOR_ASTEROID = (200, 200, 210)
COLOR_HUD = (220, 220, 240)
COLOR_ACCENT = (255, 90, 120)

# Player
PLAYER_RADIUS = 14
PLAYER_ROT_SPEED = 220          # degrees / second
PLAYER_ACCEL = 260              # pixels / second^2
PLAYER_FRICTION = 0.995         # per-frame velocity retention
PLAYER_MAX_SPEED = 420
PLAYER_LIVES = 3
PLAYER_RESPAWN_INVULN = 2.0     # seconds of invulnerability after respawn
PLAYER_SHOOT_COOLDOWN = 0.18    # seconds between shots

# Bullets
BULLET_SPEED = 620
BULLET_LIFETIME = 0.9           # seconds before it fades
BULLET_RADIUS = 2

# Asteroids
ASTEROID_SIZES = {              # stage -> (radius, score, speed range)
    3: (46, 20, (40, 90)),
    2: (28, 50, (60, 130)),
    1: (16, 100, (80, 180)),
}
ASTEROID_SPAWN_MARGIN = 80      # spawn this far from player
ASTEROID_VERTEX_COUNT = 11      # for jagged silhouette
ASTEROID_JAGGEDNESS = 0.35      # 0 = circle, 1 = very spiky

# Waves
STARTING_WAVE_COUNT = 3         # large asteroids in wave 1
WAVE_INCREMENT = 1              # +N large asteroids per wave
WAVE_CLEAR_DELAY = 1.5          # seconds between waves

# HUD
HUD_MARGIN = 18
HUD_FONT_SIZE = 22
TITLE_FONT_SIZE = 56
