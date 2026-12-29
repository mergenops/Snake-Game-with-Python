"""Best scores, stored in a small JSON file."""

import json
import logging
import os
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path

from snake_game import config

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class ScoreEntry:
    date: str
    score: int


class Leaderboard:
    def __init__(
        self, path: Path = config.LEADERBOARD_FILE, size: int = config.LEADERBOARD_SIZE
    ) -> None:
        self._path = path
        self._size = size
        self.entries = self._load()

    @property
    def best_score(self) -> int:
        return self.entries[0].score if self.entries else 0

    def add(self, score: int, when: datetime | None = None) -> None:
        """Store a finished game. Games without any point are not listed."""
        if score <= 0:
            return
        date = (when or datetime.now()).strftime(config.DATE_FORMAT)
        ranked = sorted(
            [*self.entries, ScoreEntry(date, score)], key=lambda entry: entry.score, reverse=True
        )
        self.entries = ranked[: self._size]
        self._save()

    def _load(self) -> list[ScoreEntry]:
        try:
            raw = json.loads(self._path.read_text(encoding="utf-8"))
            entries = [ScoreEntry(str(item["date"]), int(item["score"])) for item in raw]
        except FileNotFoundError:
            return []
        except (ValueError, KeyError, TypeError) as error:
            backup = self._path.with_suffix(".corrupt.json")
            os.replace(self._path, backup)
            logger.warning("Unreadable leaderboard (%s), moved to %s", error, backup)
            return []
        return sorted(entries, key=lambda entry: entry.score, reverse=True)[: self._size]

    def _save(self) -> None:
        # Write to a temporary file first, so a crash never leaves half a leaderboard.
        temporary = self._path.with_suffix(".tmp")
        temporary.write_text(
            json.dumps([asdict(entry) for entry in self.entries], indent=2), encoding="utf-8"
        )
        os.replace(temporary, self._path)
