"""Window, keyboard input and the main loop."""

import pygame

from snake_game import config
from snake_game.game import Direction, GameStatus, SnakeGame
from snake_game.leaderboard import Leaderboard
from snake_game.renderer import Renderer

TURN_KEYS = {
    pygame.K_UP: Direction.UP,
    pygame.K_w: Direction.UP,
    pygame.K_DOWN: Direction.DOWN,
    pygame.K_s: Direction.DOWN,
    pygame.K_LEFT: Direction.LEFT,
    pygame.K_a: Direction.LEFT,
    pygame.K_RIGHT: Direction.RIGHT,
    pygame.K_d: Direction.RIGHT,
}
PAUSE_KEYS = {pygame.K_p, pygame.K_SPACE, pygame.K_KP_PLUS, pygame.K_PLUS}


def handle_key(game: SnakeGame, key: int, character: str = "") -> bool:
    """Apply one key press. Returns False when the player wants to quit."""
    if key in TURN_KEYS:
        game.turn(TURN_KEYS[key])
    elif key in PAUSE_KEYS or character == "+":
        game.toggle_pause()
    elif key == pygame.K_RETURN and game.is_finished:
        game.reset()
    elif key == pygame.K_ESCAPE:
        return False
    return True


def handle_events(game: SnakeGame) -> bool:
    """Process waiting events. Returns False when the game should close."""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            return False
        if event.type == pygame.KEYDOWN and not handle_key(game, event.key, event.unicode):
            return False
    return True


def run() -> None:
    pygame.init()
    try:
        screen = pygame.display.set_mode(config.WINDOW_SIZE)
        pygame.display.set_caption("Snake Game")
        clock = pygame.time.Clock()
        renderer = Renderer(screen)
        leaderboard = Leaderboard()
        game = SnakeGame()

        while handle_events(game):
            if game.status is GameStatus.RUNNING:
                game.step()
                if game.is_finished:
                    leaderboard.add(game.score)
            renderer.draw(game, leaderboard)
            pygame.display.flip()
            clock.tick(game.speed if game.status is GameStatus.RUNNING else config.IDLE_FPS)
    finally:
        pygame.quit()
