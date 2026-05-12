"""Top-N high-score persistence.

Stores a small JSON file in the user's home directory so scores survive
across runs. Cross-platform (uses pathlib's home()). Fails silently if
the file can't be read or written — high scores are nice-to-have, not
load-bearing.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

from . import settings as S


class HighScores:
    def __init__(self) -> None:
        self.path = Path.home() / S.HIGHSCORE_FILE
        self.scores: list[dict] = self._load()

    # -- persistence ----------------------------------------------------
    def _load(self) -> list[dict]:
        try:
            with self.path.open("r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list):
                    return [
                        d for d in data
                        if isinstance(d, dict) and "score" in d
                    ][: S.HIGHSCORE_TOP_N]
        except (OSError, json.JSONDecodeError, ValueError):
            pass
        return []

    def _save(self) -> None:
        try:
            with self.path.open("w", encoding="utf-8") as f:
                json.dump(self.scores, f, indent=2)
        except OSError:
            pass

    # -- public API -----------------------------------------------------
    def top(self) -> list[dict]:
        return list(self.scores)

    def best(self) -> int:
        return self.scores[0]["score"] if self.scores else 0

    def is_new_high(self, score: int) -> bool:
        if score <= 0:
            return False
        if len(self.scores) < S.HIGHSCORE_TOP_N:
            return True
        return score > self.scores[-1]["score"]

    def add(self, score: int, wave: int, name: str = "PLAYER") -> int:
        """Insert a new score; return its 1-indexed rank (0 if not in top-N)."""
        if score <= 0:
            return 0
        entry = {
            "score": int(score),
            "wave": int(wave),
            "ts": int(time.time()),
            "name": str(name)[:S.PLAYER_NAME_MAX_LEN] if name else "PLAYER",
        }
        self.scores.append(entry)
        self.scores.sort(key=lambda d: d["score"], reverse=True)
        self.scores = self.scores[: S.HIGHSCORE_TOP_N]
        self._save()
        try:
            return self.scores.index(entry) + 1
        except ValueError:
            return 0
