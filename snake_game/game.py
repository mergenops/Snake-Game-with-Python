"""Game rules. This module knows nothing about pygame, so it can be tested on its own."""

import random
from collections import deque
from enum import Enum

from snake_game import config

Cell = tuple[int, int]


class Direction(Enum):
    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)

    def is_opposite(self, other: "Direction") -> bool:
        return self.value[0] == -other.value[0] and self.value[1] == -other.value[1]


class GameStatus(Enum):
    RUNNING = "running"
    PAUSED = "paused"
    LOST = "lost"
    WON = "won"


FINISHED = frozenset({GameStatus.LOST, GameStatus.WON})


class SnakeGame:
    """State of one game on a grid of ``columns`` x ``rows`` cells."""

    def __init__(
        self,
        columns: int = config.COLUMNS,
        rows: int = config.ROWS,
        rng: random.Random | None = None,
    ) -> None:
        self.columns = columns
        self.rows = rows
        # Unseeded on purpose: food must be unpredictable for the player. Tests pass a seeded one.
        self._rng = rng or random.Random()
        self.reset()

    def reset(self) -> None:
        head_column = min(self.columns - 1, config.START_LENGTH + 2)
        middle = self.rows // 2
        self.snake: deque[Cell] = deque(
            (head_column - offset, middle) for offset in range(config.START_LENGTH)
        )
        self.direction = Direction.RIGHT
        self._turns: deque[Direction] = deque(maxlen=config.MAX_QUEUED_TURNS)
        self.score = 0
        self.status = GameStatus.RUNNING
        self.food = self._new_food()

    @property
    def level(self) -> int:
        return 1 + self.score // config.POINTS_PER_LEVEL

    @property
    def speed(self) -> int:
        """Moves per second."""
        return config.BASE_SPEED + self.level - 1

    @property
    def is_finished(self) -> bool:
        return self.status in FINISHED

    def turn(self, direction: Direction) -> None:
        """Queue a turn, so two quick key presses are both applied, one per move."""
        if self.status is not GameStatus.RUNNING or len(self._turns) == self._turns.maxlen:
            return
        previous = self._turns[-1] if self._turns else self.direction
        if direction is not previous and not direction.is_opposite(previous):
            self._turns.append(direction)

    def toggle_pause(self) -> None:
        if self.status is GameStatus.RUNNING:
            self.status = GameStatus.PAUSED
        elif self.status is GameStatus.PAUSED:
            self.status = GameStatus.RUNNING

    def step(self) -> None:
        """Move the snake by one cell."""
        if self.status is not GameStatus.RUNNING:
            return
        if self._turns:
            self.direction = self._turns.popleft()

        column, row = self.snake[0]
        head = (column + self.direction.value[0], row + self.direction.value[1])
        eats = head == self.food
        if not eats:
            # The tail leaves its cell in this move, so the head may enter it.
            tail = self.snake.pop()
        if not self._is_free(head):
            if not eats:
                self.snake.append(tail)
            self.status = GameStatus.LOST
            return

        self.snake.appendleft(head)
        if eats:
            self.score += 1
            self.food = self._new_food()
            if self.food is None:
                self.status = GameStatus.WON

    def _is_free(self, cell: Cell) -> bool:
        column, row = cell
        inside = 0 <= column < self.columns and 0 <= row < self.rows
        return inside and cell not in self.snake

    def _new_food(self) -> Cell | None:
        """Pick a random empty cell, or None when the snake fills the board."""
        occupied = set(self.snake)
        empty = [
            (column, row)
            for row in range(self.rows)
            for column in range(self.columns)
            if (column, row) not in occupied
        ]
        return self._rng.choice(empty) if empty else None
