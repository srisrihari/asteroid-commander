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
COLOR_BULLET_ARMED = (255, 90, 90)       # bullet turns red once it can hurt the player
COLOR_ASTEROID = (200, 200, 210)
COLOR_HUD = (220, 220, 240)
COLOR_ACCENT = (255, 90, 120)
COLOR_SHIELD = (120, 230, 255)
COLOR_TRIPLE = (255, 200, 100)
COLOR_UFO = (255, 120, 220)
COLOR_UFO_BULLET = (255, 120, 220)
COLOR_PARTICLE_HIT = (255, 200, 120)
COLOR_PARTICLE_DEATH = (255, 120, 120)

# Player
PLAYER_RADIUS = 14
PLAYER_ROT_SPEED = 220          # degrees / second
PLAYER_ACCEL = 260              # pixels / second^2
PLAYER_FRICTION = 0.995         # per-frame velocity retention
PLAYER_MAX_SPEED = 420
PLAYER_LIVES = 3
PLAYER_RESPAWN_INVULN = 2.0     # seconds of invulnerability after respawn
PLAYER_SHOOT_COOLDOWN = 0.18    # seconds between shots
PLAYER_TRIPLE_SHOT_TIME = 10.0  # seconds the triple-shot pickup lasts
PLAYER_TRIPLE_SHOT_SPREAD = 12  # degrees between each of the 3 bullets

# Bullets
BULLET_SPEED = 620
BULLET_LIFETIME = 1.4           # longer so the wrap-around mechanic feels meaningful
BULLET_RADIUS = 2
BULLET_ARMING_TIME = 0.25       # seconds before a bullet can hurt the player

# Asteroids
ASTEROID_SIZES = {              # stage -> (radius, score, speed range)
    3: (46, 20, (40, 90)),
    2: (28, 50, (60, 130)),
    1: (16, 100, (80, 180)),
}
ASTEROID_SPAWN_MARGIN = 80      # spawn this far from player
ASTEROID_VERTEX_COUNT = 11      # for jagged silhouette
ASTEROID_JAGGEDNESS = 0.35      # 0 = circle, 1 = very spiky

# Power-ups
POWERUP_RADIUS = 12
POWERUP_LIFETIME = 12.0         # seconds before a dropped power-up disappears
POWERUP_DROP_CHANCE = 0.22      # probability a destroyed asteroid drops one
POWERUP_TYPES = ("shield", "triple", "smart")
POWERUP_TYPE_WEIGHTS = (0.45, 0.45, 0.10)   # smart-bomb is rarer

# UFO
UFO_RADIUS = 16
UFO_SPEED = 130
UFO_SPAWN_MIN_WAVE = 2          # UFOs start appearing from wave 2
UFO_SPAWN_INTERVAL = (12.0, 22.0)  # min/max seconds between spawn attempts
UFO_FIRE_INTERVAL = 2.2         # seconds between UFO shots
UFO_BULLET_SPEED = 280
UFO_BULLET_LIFETIME = 4.0
UFO_SCORE = 200

# Particles
PARTICLE_COUNT_ASTEROID = 14
PARTICLE_COUNT_DEATH = 26
PARTICLE_SPEED = (60, 220)
PARTICLE_LIFETIME = (0.35, 0.9)
PARTICLE_SIZE = 2

# Screen shake
SHAKE_DURATION_SMALL = 0.18
SHAKE_DURATION_BIG = 0.45
SHAKE_MAGNITUDE_SMALL = 4
SHAKE_MAGNITUDE_BIG = 14

# Waves
STARTING_WAVE_COUNT = 3         # large asteroids in wave 1
WAVE_INCREMENT = 1              # +N large asteroids per wave
WAVE_CLEAR_DELAY = 1.5          # seconds between waves

# HUD
HUD_MARGIN = 18
HUD_FONT_SIZE = 22
TITLE_FONT_SIZE = 56
SMALL_FONT_SIZE = 16

# High-score persistence
HIGHSCORE_FILE = ".asteroid_commander_scores.json"   # in user home dir
HIGHSCORE_TOP_N = 10
PLAYER_NAME_MAX_LEN = 8

# Achievements / settings persistence (separate file)
SETTINGS_FILE = ".asteroid_commander_settings.json"

# Wave banner
WAVE_BANNER_TIME = 2.0          # seconds the "WAVE N" banner stays on screen

# Damage flash
DAMAGE_FLASH_TIME = 0.35
DAMAGE_FLASH_COLOR = (220, 30, 30)

# Hit-stop (micro-freeze on big impacts)
HIT_STOP_BIG = 0.08             # seconds frozen when a stage-3 asteroid dies
HIT_STOP_BOSS = 0.18            # seconds frozen on boss death

# Nebula background (large soft radial blobs)
NEBULA_BLOB_COUNT = 3

# Combo system
COMBO_WINDOW = 2.0              # seconds between hits before combo resets
COMBO_MAX_MULTIPLIER = 8        # cap the multiplier

# Hyperspace
HYPERSPACE_COOLDOWN = 6.0
HYPERSPACE_DANGER_RADIUS = 70   # if we land within this of an asteroid, we explode

# Smart bomb
SMART_BOMB_RADIUS = 280
COLOR_SMART = (180, 120, 255)
PLAYER_SMART_INITIAL = 0        # smart bombs you start with

# Ship thrust trail
THRUST_TRAIL_COLOR = (255, 140, 60)
THRUST_TRAIL_RATE = 0.018       # seconds between spawned trail particles
THRUST_TRAIL_LIFETIME = (0.18, 0.35)

# Asteroid trail debris
ASTEROID_TRAIL_CHANCE = 0.12    # per-frame chance per asteroid

# Boss
BOSS_WAVE_INTERVAL = 5          # boss spawns at waves 5, 10, 15, ...
BOSS_RADIUS = 90
BOSS_HP_BASE = 8                # hit points
BOSS_SCORE = 1500
BOSS_SPEED = 70
COLOR_BOSS = (255, 100, 100)

# Achievements
ACHIEVEMENT_TOAST_TIME = 4.0    # seconds a toast stays on screen

# Replay / death-ghost trail
GHOST_TRAIL_LENGTH = 75         # number of recent positions remembered

# Score popups (floating "+N" text spawned at kill sites)
SCORE_POPUP_LIFETIME = 1.0
SCORE_POPUP_RISE = 38           # pixels the popup floats upward over its lifetime

# Bullet trails
BULLET_TRAIL_RATE = 0.04        # seconds between trail dots
BULLET_TRAIL_LIFETIME = 0.25

# Boss warning banner (shown before boss spawn)
BOSS_WARNING_TIME = 2.0

# Damage vignette
LOW_LIFE_VIGNETTE_PULSE = 1.4   # cycles per second

# Camera follow (very subtle parallax)
CAMERA_FOLLOW_FACTOR = 0.04     # 0 = locked, 1 = locked to player

# Reload ring
RELOAD_RING_RADIUS = 22

# Asteroid colour variants (filled-interior, outline, crater dark, crater light)
ASTEROID_VARIANTS = (
    ((55, 55, 70), (200, 200, 210), (35, 35, 45), (75, 75, 90)),   # classic grey
    ((45, 65, 80), (170, 215, 230), (28, 42, 55), (90, 130, 150)), # icy
    ((75, 50, 40), (210, 160, 130), (45, 28, 22), (130, 88, 70)),  # rusty
    ((60, 60, 55), (230, 220, 200), (40, 40, 36), (130, 125, 110)),# basalt
)

# Ambient music (procedural drone)
MUSIC_VOLUME = 0.18
MUSIC_BASE_FREQ = 65            # Hz, low drone
