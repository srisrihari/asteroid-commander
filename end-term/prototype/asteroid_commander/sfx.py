"""Procedurally generated sound effects.

The course rules forbid external datasets, so instead of shipping audio
files I synthesise short waveforms at startup using numpy and hand them
to pygame.sndarray.make_sound. This keeps the only external dependency
strictly pygame (which already bundles numpy).

If sound init fails for any reason (no audio hardware, etc.) the module
gracefully degrades into a no-op so the game still runs.
"""
from __future__ import annotations

import math

import pygame

try:
    import numpy as np
    _HAVE_NUMPY = True
except ImportError:                                          # pragma: no cover
    _HAVE_NUMPY = False


SAMPLE_RATE = 44100


class SoundLibrary:
    """Lazily synthesises and caches the small set of effects the game needs."""

    def __init__(self) -> None:
        self._sounds: dict[str, pygame.mixer.Sound | None] = {}
        self._enabled = False
        try:
            pygame.mixer.pre_init(SAMPLE_RATE, -16, 1, 256)
            pygame.mixer.init()
            self._enabled = _HAVE_NUMPY
        except pygame.error:
            self._enabled = False

        if self._enabled:
            self._build_all()

    # -- public API -----------------------------------------------------
    def play(self, name: str, volume: float = 0.6) -> None:
        if not self._enabled:
            return
        snd = self._sounds.get(name)
        if snd is None:
            return
        snd.set_volume(volume)
        snd.play()

    # -- synthesis ------------------------------------------------------
    def _build_all(self) -> None:
        self._sounds["shoot"] = self._make_chirp(880, 220, 0.08, decay=0.985)
        self._sounds["asteroid_hit"] = self._make_noise(0.18, low_pass=0.45,
                                                        env_attack=0.005,
                                                        env_release=0.18)
        self._sounds["death"] = self._make_noise(0.45, low_pass=0.25,
                                                 env_attack=0.01,
                                                 env_release=0.45)
        self._sounds["wave_clear"] = self._make_arp([440, 554, 659, 880], 0.6)
        self._sounds["powerup"] = self._make_arp([523, 659, 784, 1046], 0.35)
        self._sounds["ufo"] = self._make_chirp(420, 220, 0.18, decay=0.9994)
        self._sounds["ufo_shoot"] = self._make_chirp(220, 440, 0.12, decay=0.99)

    @staticmethod
    def _to_sound(samples: "np.ndarray") -> pygame.mixer.Sound:
        # Clip then convert to 16-bit signed. The mixer may be running in
        # stereo even though pre_init asked for mono, so duplicate the
        # mono channel into stereo if needed.
        samples = np.clip(samples, -1.0, 1.0)
        pcm = (samples * 32767).astype(np.int16)
        init = pygame.mixer.get_init()
        channels = init[2] if init else 1
        if channels == 2 and pcm.ndim == 1:
            pcm = np.column_stack((pcm, pcm))
        return pygame.sndarray.make_sound(pcm)

    def _make_chirp(self, freq_start: float, freq_end: float,
                    duration: float, decay: float = 0.99) -> pygame.mixer.Sound:
        n = int(SAMPLE_RATE * duration)
        t = np.linspace(0, duration, n, endpoint=False)
        freq = np.linspace(freq_start, freq_end, n)
        phase = np.cumsum(2 * math.pi * freq / SAMPLE_RATE)
        wave = np.sin(phase)
        # Exponential decay envelope
        env = decay ** np.arange(n)
        return self._to_sound(wave * env * 0.6)

    def _make_noise(self, duration: float, low_pass: float = 0.5,
                    env_attack: float = 0.01,
                    env_release: float = 0.2) -> pygame.mixer.Sound:
        n = int(SAMPLE_RATE * duration)
        white = np.random.uniform(-1.0, 1.0, n)

        # Crude one-pole low-pass filter, lp in (0, 1) where smaller = darker
        out = np.empty_like(white)
        prev = 0.0
        for i in range(n):
            prev = prev + low_pass * (white[i] - prev)
            out[i] = prev

        # Attack-release envelope
        env = np.ones(n)
        attack_n = max(1, int(env_attack * SAMPLE_RATE))
        release_n = max(1, int(env_release * SAMPLE_RATE))
        env[:attack_n] = np.linspace(0, 1, attack_n)
        if release_n < n:
            env[-release_n:] = np.linspace(1, 0, release_n)
        return self._to_sound(out * env * 0.6)

    def _make_arp(self, freqs: list[float],
                  total_duration: float) -> pygame.mixer.Sound:
        n_total = int(SAMPLE_RATE * total_duration)
        out = np.zeros(n_total)
        slot = n_total // len(freqs)
        for i, f in enumerate(freqs):
            t = np.linspace(0, slot / SAMPLE_RATE, slot, endpoint=False)
            tone = np.sin(2 * math.pi * f * t)
            env = np.ones(slot)
            fade = max(1, slot // 8)
            env[:fade] = np.linspace(0, 1, fade)
            env[-fade:] = np.linspace(1, 0, fade)
            out[i * slot:(i + 1) * slot] = tone * env
        return self._to_sound(out * 0.5)
