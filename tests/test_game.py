import random
from collections import deque

import pytest

from snake_game import config
from snake_game.game import Direction, GameStatus, SnakeGame


@pytest.fixture
def game() -> SnakeGame:
    return SnakeGame(columns=10, rows=8, rng=random.Random(0))


def place(game: SnakeGame, cells: list[tuple[int, int]], food: tuple[int, int]) -> None:
    game.snake = deque(cells)
    game.food = food


def test_moves_forward_without_growing(game: SnakeGame) -> None:
    place(game, [(4, 4), (3, 4)], food=(0, 0))
    game.step()
    assert list(game.snake) == [(5, 4), (4, 4)]
    assert game.score == 0


def test_eating_grows_and_places_food_on_an_empty_cell(game: SnakeGame) -> None:
    place(game, [(4, 4), (3, 4)], food=(5, 4))
    game.step()
    assert list(game.snake) == [(5, 4), (4, 4), (3, 4)]
    assert game.score == 1
    assert game.food not in game.snake


@pytest.mark.parametrize(
    ("head", "direction"),
    [
        ((9, 4), Direction.RIGHT),
        ((0, 4), Direction.LEFT),
        ((4, 0), Direction.UP),
        ((4, 7), Direction.DOWN),
    ],
)
def test_walls_end_the_game(game: SnakeGame, head: tuple[int, int], direction: Direction) -> None:
    place(game, [head], food=(5, 5))
    game.direction = direction
    game.step()
    assert game.status is GameStatus.LOST
    assert list(game.snake) == [head]


def test_hitting_the_body_ends_the_game(game: SnakeGame) -> None:
    place(game, [(4, 4), (4, 5), (5, 5), (5, 4), (5, 3)], food=(0, 0))
    game.direction = Direction.RIGHT
    game.step()
    assert game.status is GameStatus.LOST


def test_head_may_follow_the_leaving_tail(game: SnakeGame) -> None:
    place(game, [(4, 4), (4, 5), (5, 5), (5, 4)], food=(0, 0))
    game.direction = Direction.RIGHT
    game.step()
    assert game.status is GameStatus.RUNNING
    assert game.snake[0] == (5, 4)


def test_reverse_turn_is_ignored(game: SnakeGame) -> None:
    game.turn(Direction.LEFT)
    game.step()
    assert game.direction is Direction.RIGHT


def test_two_quick_turns_are_applied_one_per_move(game: SnakeGame) -> None:
    place(game, [(4, 4), (3, 4)], food=(0, 0))
    game.turn(Direction.UP)
    game.turn(Direction.LEFT)
    game.step()
    game.step()
    assert game.snake[0] == (3, 3)
    assert game.status is GameStatus.RUNNING


def test_pause_stops_the_snake(game: SnakeGame) -> None:
    before = list(game.snake)
    game.toggle_pause()
    game.step()
    assert list(game.snake) == before
    game.toggle_pause()
    game.step()
    assert list(game.snake) != before


def test_finished_game_cannot_be_paused_but_can_restart(game: SnakeGame) -> None:
    game.status = GameStatus.LOST
    game.toggle_pause()
    assert game.status is GameStatus.LOST
    game.reset()
    assert game.status is GameStatus.RUNNING
    assert game.score == 0


def test_speed_rises_every_ten_points(game: SnakeGame) -> None:
    game.score = config.POINTS_PER_LEVEL - 1
    assert (game.level, game.speed) == (1, config.BASE_SPEED)
    game.score = config.POINTS_PER_LEVEL
    assert (game.level, game.speed) == (2, config.BASE_SPEED + 1)


def test_filling_the_board_wins() -> None:
    game = SnakeGame(columns=3, rows=1, rng=random.Random(0))
    place(game, [(1, 0), (0, 0)], food=(2, 0))
    game.step()
    assert game.status is GameStatus.WON
    assert game.food is None


def test_food_can_appear_in_every_row() -> None:
    game = SnakeGame(rng=random.Random(0))
    rows = {game._new_food()[1] for _ in range(2000)}
    assert rows == set(range(config.ROWS))
