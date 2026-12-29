"""Draws the game state on a pygame surface."""

import pygame

from snake_game import config
from snake_game.game import Cell, GameStatus, SnakeGame
from snake_game.leaderboard import Leaderboard

TITLES = {
    GameStatus.PAUSED: ("Paused", config.WHITE, "P or +: continue"),
    GameStatus.LOST: ("Game over!", config.LIGHT_RED, "Enter: restart / Esc: quit"),
    GameStatus.WON: ("You filled the board!", config.LIGHT_GREEN, "Enter: restart / Esc: quit"),
}


class Renderer:
    def __init__(self, screen: pygame.Surface) -> None:
        self._screen = screen
        self._font = pygame.font.SysFont(config.FONT_NAME, config.FONT_SIZE)
        self._small_font = pygame.font.SysFont(config.FONT_NAME, config.SMALL_FONT_SIZE)

    def draw(self, game: SnakeGame, leaderboard: Leaderboard) -> None:
        self._screen.fill(config.BLACK)
        self._draw_signature()
        if game.food:
            self._draw_cell(game.food, config.RED)
        for index, cell in enumerate(game.snake):
            self._draw_cell(cell, config.GREEN if index else config.LIGHT_GREEN)
        self._draw_scoreboard(game, leaderboard)
        self._draw_border()
        if game.status in TITLES:
            self._draw_overlay(game.status, leaderboard)

    def _draw_cell(self, cell: Cell, color: tuple[int, int, int]) -> None:
        column, row = cell
        left = column * config.CELL_SIZE
        top = config.SCOREBOARD_HEIGHT + row * config.CELL_SIZE
        # One pixel smaller than the cell, so the segments of the snake stay visible.
        size = config.CELL_SIZE - 1
        pygame.draw.rect(self._screen, color, (left, top, size, size))

    def _draw_scoreboard(self, game: SnakeGame, leaderboard: Leaderboard) -> None:
        best = max(leaderboard.best_score, game.score)
        top = (config.SCOREBOARD_HEIGHT - self._font.get_height()) // 2
        score = self._font.render(f"Score: {game.score}", True, config.WHITE)
        middle = self._font.render(f"Best: {best}", True, config.YELLOW)
        speed = self._font.render(f"Speed: {game.level}", True, config.WHITE)
        self._screen.blit(score, (config.MARGIN, top))
        self._screen.blit(middle, ((config.BOARD_WIDTH - middle.get_width()) // 2, top))
        self._screen.blit(speed, (config.BOARD_WIDTH - speed.get_width() - config.MARGIN, top))

    def _draw_signature(self) -> None:
        text = self._small_font.render("Game by Batuhan", True, config.TURQUOISE)
        bottom = config.WINDOW_SIZE[1] - text.get_height() - config.MARGIN
        self._screen.blit(text, ((config.BOARD_WIDTH - text.get_width()) // 2, bottom))

    def _draw_border(self) -> None:
        board = pygame.Rect(0, config.SCOREBOARD_HEIGHT, config.BOARD_WIDTH, config.BOARD_HEIGHT)
        pygame.draw.rect(self._screen, config.YELLOW, board, config.BORDER_WIDTH)

    def _draw_overlay(self, status: GameStatus, leaderboard: Leaderboard) -> None:
        shade = pygame.Surface((config.BOARD_WIDTH, config.BOARD_HEIGHT), pygame.SRCALPHA)
        shade.fill((*config.BLACK, config.OVERLAY_ALPHA))
        self._screen.blit(shade, (0, config.SCOREBOARD_HEIGHT))

        title, color, hint = TITLES[status]
        lines = [(self._font, title, color), (self._small_font, hint, config.WHITE)]
        if leaderboard.entries:
            lines.append((self._font, "Top scores", config.YELLOW))
        for rank, entry in enumerate(leaderboard.entries, start=1):
            lines.append((self._small_font, f"{rank}. {entry.score} - {entry.date}", config.WHITE))

        top = (
            config.SCOREBOARD_HEIGHT + (config.BOARD_HEIGHT - len(lines) * config.LINE_HEIGHT) // 2
        )
        for index, (font, text, text_color) in enumerate(lines):
            surface = font.render(text, True, text_color)
            left = (config.BOARD_WIDTH - surface.get_width()) // 2
            self._screen.blit(surface, (left, top + index * config.LINE_HEIGHT))
