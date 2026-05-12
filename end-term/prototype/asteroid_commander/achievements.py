"""Achievements — small milestone events with toast notifications.

Tracks unlocked achievements across runs in a JSON file alongside the
high-score file. Each in-game event calls `notify()` with a key; if
that key hasn't been unlocked yet, the toast is queued and the file is
updated.
"""
from __future__ import annotations

import json
from pathlib import Path

from . import settings as S


ACHIEVEMENTS = {
    "first_blood": ("First Blood", "Destroy your first asteroid"),
    "wave_5": ("Veteran Pilot", "Reach wave 5"),
    "wave_10": ("Ace Commander", "Reach wave 10"),
    "wave_15": ("Legend", "Reach wave 15"),
    "shield_save": ("Saved By The Bell", "Have a shield absorb a hit"),
    "self_sniper": ("Friendly Fire", "Kill yourself with your own wrapped bullet"),
    "boss_killed": ("Rock Crusher", "Destroy a boss asteroid"),
    "ufo_killed": ("Saucer Slayer", "Destroy a UFO"),
    "combo_4": ("Quad-Tap", "Hit a x4 score combo"),
    "smart_bomb": ("Big Boom", "Detonate a smart bomb"),
    "hyperspace": ("Into The Void", "Use hyperspace jump"),
    "score_10k": ("Five-Digit Club", "Score 10,000 points in a single run"),
    "score_25k": ("Comet Hunter", "Score 25,000 points in a single run"),
}


class Achievements:
    def __init__(self) -> None:
        self.path = Path.home() / S.SETTINGS_FILE
        self.unlocked: set[str] = self._load()
        # Toasts queued for the HUD to display
        self.pending: list[tuple[str, str]] = []   # (title, description)

    # -- persistence ---------------------------------------------------
    def _load(self) -> set[str]:
        try:
            with self.path.open("r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict) and isinstance(data.get("achievements"), list):
                    return set(data["achievements"])
        except (OSError, json.JSONDecodeError, ValueError):
            pass
        return set()

    def _save(self) -> None:
        try:
            with self.path.open("w", encoding="utf-8") as f:
                json.dump({"achievements": sorted(self.unlocked)}, f, indent=2)
        except OSError:
            pass

    # -- public API ----------------------------------------------------
    def notify(self, key: str) -> bool:
        """Record an event. Returns True if a new achievement was unlocked."""
        if key not in ACHIEVEMENTS:
            return False
        if key in self.unlocked:
            return False
        self.unlocked.add(key)
        title, desc = ACHIEVEMENTS[key]
        self.pending.append((title, desc))
        self._save()
        return True

    def pop_toast(self) -> tuple[str, str] | None:
        if self.pending:
            return self.pending.pop(0)
        return None

    def is_unlocked(self, key: str) -> bool:
        return key in self.unlocked

    def all_unlocked_count(self) -> int:
        return len(self.unlocked)

    def total_count(self) -> int:
        return len(ACHIEVEMENTS)
