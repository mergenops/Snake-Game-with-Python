import json
from datetime import datetime
from pathlib import Path

from snake_game.leaderboard import Leaderboard


def test_scores_are_sorted_limited_and_stored(tmp_path: Path) -> None:
    path = tmp_path / "scores.json"
    board = Leaderboard(path, size=3)
    for score in (5, 20, 1, 10):
        board.add(score, datetime(2024, 1, 2, 3, 4, 5))

    reloaded = Leaderboard(path, size=3)
    assert [entry.score for entry in reloaded.entries] == [20, 10, 5]
    assert reloaded.entries[0].date == "2024-01-02 03:04:05"
    assert reloaded.best_score == 20


def test_empty_games_are_not_listed(tmp_path: Path) -> None:
    path = tmp_path / "scores.json"
    board = Leaderboard(path)
    board.add(0)
    assert board.entries == []
    assert board.best_score == 0
    assert not path.exists()


def test_broken_file_is_kept_aside(tmp_path: Path) -> None:
    path = tmp_path / "scores.json"
    path.write_text("{not json", encoding="utf-8")
    assert Leaderboard(path).entries == []
    assert (tmp_path / "scores.corrupt.json").read_text(encoding="utf-8") == "{not json"


def test_existing_score_format_is_readable(tmp_path: Path) -> None:
    path = tmp_path / "scores.json"
    path.write_text(json.dumps([{"date": "2023-05-25 10:00:00", "score": 7}]), encoding="utf-8")
    assert Leaderboard(path).best_score == 7
