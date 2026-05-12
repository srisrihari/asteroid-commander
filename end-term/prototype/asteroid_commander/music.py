"""Procedural ambient music — a slow drone that intensifies per wave.

Synthesises a few seconds of layered sine + slow LFO at startup, then
loops it. Volume increases (slightly) per wave to add tension. No
external audio files — same rationale as `sfx.py`.
"""
from __future__ import annotations

import math

import pygame

from . import settings as S
from .sfx import SAMPLE_RATE

try:
    import numpy as np
    _HAVE_NUMPY = True
except ImportError:                                              # pragma: no cover
    _HAVE_NUMPY = False


class AmbientMusic:
    """Looping low drone built from a couple of detuned sines."""

    def __init__(self) -> None:
        self._enabled = False
        self._sound: pygame.mixer.Sound | None = None
        if not _HAVE_NUMPY:
            return
        # The mixer was already initialised by SoundLibrary; if it isn't,
        # bail silently.
        if not pygame.mixer.get_init():
            return
        try:
            self._sound = self._build()
            self._enabled = True
        except Exception:                                        # pragma: no cover
            self._enabled = False

    def _build(self) -> pygame.mixer.Sound:
        duration = 4.0          # seconds — keeps the loop short to stay in memory
        n = int(SAMPLE_RATE * duration)
        t = np.linspace(0, duration, n, endpoint=False)

        # Two detuned sines at the base frequency + a slow tremolo
        base = S.MUSIC_BASE_FREQ
        sine1 = np.sin(2 * math.pi * base * t)
        sine2 = np.sin(2 * math.pi * (base * 1.005) * t)
        sine3 = 0.4 * np.sin(2 * math.pi * (base * 1.5) * t)   # subtle fifth
        tremolo = 0.7 + 0.3 * np.sin(2 * math.pi * 0.25 * t)
        wave = (sine1 + sine2 + sine3) * tremolo

        # Fade the very ends so the loop seam is inaudible
        fade_n = int(SAMPLE_RATE * 0.05)
        env = np.ones(n)
        env[:fade_n] = np.linspace(0, 1, fade_n)
        env[-fade_n:] = np.linspace(1, 0, fade_n)
        wave = wave * env

        # Normalise then convert to 16-bit
        peak = np.max(np.abs(wave))
        if peak > 0:
            wave = wave / peak
        pcm = (wave * 0.7 * 32767).astype(np.int16)

        init = pygame.mixer.get_init()
        channels = init[2] if init else 1
        if channels == 2:
            pcm = np.column_stack((pcm, pcm))

        return pygame.sndarray.make_sound(pcm)

    def play(self) -> None:
        if not self._enabled or self._sound is None:
            return
        self._sound.set_volume(S.MUSIC_VOLUME)
        self._sound.play(loops=-1)

    def set_intensity(self, wave: int) -> None:
        """Crank the volume slightly with progress for tension."""
        if not self._enabled or self._sound is None:
            return
        boost = min(0.18, 0.02 * wave)
        self._sound.set_volume(S.MUSIC_VOLUME + boost)

    def stop(self) -> None:
        if self._sound is not None:
            self._sound.stop()
