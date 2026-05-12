"""Camera shake — a decaying random offset applied to every drawn entity."""
from __future__ import annotations

import math
import random


class ScreenShake:
    def __init__(self) -> None:
        self.duration = 0.0
        self.max_duration = 1.0
        self.magnitude = 0.0

    def kick(self, magnitude: float, duration: float) -> None:
        """Trigger a new shake. Stacks with whichever is bigger."""
        if duration > self.duration:
            self.duration = duration
            self.max_duration = duration
        self.magnitude = max(self.magnitude, magnitude)

    def update(self, dt: float) -> None:
        if self.duration <= 0:
            return
        self.duration = max(0.0, self.duration - dt)
        if self.duration <= 0:
            self.magnitude = 0.0

    def offset(self) -> tuple[int, int]:
        if self.duration <= 0 or self.magnitude <= 0:
            return (0, 0)
        # Decay magnitude with remaining duration so the shake settles smoothly.
        scale = self.duration / max(self.max_duration, 1e-6)
        m = self.magnitude * scale
        return (
            int(random.uniform(-m, m)),
            int(random.uniform(-m, m)),
        )
