"""Runs the real window code on SDL's dummy driver, so no window or sound is opened."""

import os
import random
from collections.abc import Iterator
from pathlib import Path

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame  # noqa: E402
import pytest  # noqa: E402

from snake_game import app, config  # noqa: E402
from snake_game.game import Direction, GameStatus, SnakeGame  # noqa: E402
from snake_game.leaderboard import Leaderboard  # noqa: E402
from snake_game.renderer import Renderer  # noqa: E402


@pytest.fixture
def screen() -> Iterator[pygame.Surface]:
    pygame.init()
    yield pygame.display.set_mode(config.WINDOW_SIZE)
    pygame.quit()


@pytest.fixture
def game() -> SnakeGame:
    return SnakeGame(rng=random.Random(0))


def test_keys_control_the_game(game: SnakeGame) -> None:
    assert app.handle_key(game, pygame.K_w)
    game.step()
    assert game.direction is Direction.UP

    assert app.handle_key(game, pygame.K_p)
    assert game.status is GameStatus.PAUSED
    assert app.handle_key(game, pygame.K_4, "+")
    assert game.status is GameStatus.RUNNING

    game.status = GameStatus.LOST
    assert app.handle_key(game, pygame.K_RETURN)
    assert game.status is GameStatus.RUNNING
    assert not app.handle_key(game, pygame.K_ESCAPE)


def test_food_is_drawn_inside_the_board(
    screen: pygame.Surface, game: SnakeGame, tmp_path: Path
) -> None:
    renderer = Renderer(screen)
    leaderboard = Leaderboard(tmp_path / "scores.json")
    game.food = (config.COLUMNS - 1, config.ROWS - 1)
    renderer.draw(game, leaderboard)
    center = (
        config.WINDOW_SIZE[0] - config.CELL_SIZE // 2,
        config.WINDOW_SIZE[1] - config.CELL_SIZE // 2,
    )
    assert screen.get_at(center)[:3] == config.RED


def test_run_saves_the_score_once_and_quits(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    path = tmp_path / "scores.json"
    monkeypatch.setattr(app, "Leaderboard", lambda: Leaderboard(path))
    monkeypatch.setattr(config, "BASE_SPEED", 1000)
    monkeypatch.setattr(config, "IDLE_FPS", 1000)

    class ScriptedGame(SnakeGame):
        def reset(self) -> None:
            super().reset()
            self.score = 3

    monkeypatch.setattr(app, "SnakeGame", ScriptedGame)
    frames = iter(range(60))
    original = app.handle_events
    monkeypatch.setattr(
        app, "handle_events", lambda game: next(frames, None) is not None and original(game)
    )

    app.run()
    assert len(Leaderboard(path).entries) == 1
