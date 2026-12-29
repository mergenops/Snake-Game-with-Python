"""Named constants shared by the game rules and the user interface."""

from pathlib import Path

# Board
COLUMNS = 32
ROWS = 24
START_LENGTH = 2
MAX_QUEUED_TURNS = 2

# Speed, in moves per second
BASE_SPEED = 10
POINTS_PER_LEVEL = 10

# Leaderboard
LEADERBOARD_FILE = Path(__file__).resolve().parent.parent / "leaderboard.json"
LEADERBOARD_SIZE = 10
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

# Window, in pixels
CELL_SIZE = 20
SCOREBOARD_HEIGHT = 40
BOARD_WIDTH = COLUMNS * CELL_SIZE
BOARD_HEIGHT = ROWS * CELL_SIZE
WINDOW_SIZE = (BOARD_WIDTH, BOARD_HEIGHT + SCOREBOARD_HEIGHT)
BORDER_WIDTH = 2
MARGIN = 10
FONT_NAME = "trebuchetms"
FONT_SIZE = 26
SMALL_FONT_SIZE = 20
LINE_HEIGHT = 30
IDLE_FPS = 30
OVERLAY_ALPHA = 190

# Colors
BLACK = (0, 0, 0)
GREEN = (0, 200, 0)
LIGHT_GREEN = (120, 255, 120)
RED = (255, 0, 0)
WHITE = (255, 255, 255)
TURQUOISE = (0, 199, 200)
LIGHT_RED = (255, 100, 100)
YELLOW = (255, 255, 0)
