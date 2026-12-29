# Snake Game with Python

The classic snake game, written with [pygame-ce](https://pyga.me).

| Game | Game over and top scores |
|---|---|
| ![Game](docs/game.png) | ![Top scores](docs/leaderboard.png) |

## Run

Requires Python 3.11 or newer.

```sh
pip install -r requirements.txt
python main.py
```

## Controls

| Key | Action |
|---|---|
| Arrow keys or W A S D | Turn |
| P, Space or + | Pause and show the top scores |
| Enter | Restart after the game ends |
| Esc | Quit |

The snake gets faster every 10 points. The 10 best scores are kept in `leaderboard.json`.

## Code

| File | Content |
|---|---|
| `snake_game/game.py` | Game rules, independent of pygame |
| `snake_game/leaderboard.py` | Loading and saving the top scores |
| `snake_game/renderer.py` | Drawing |
| `snake_game/app.py` | Window, keyboard and main loop |
| `snake_game/config.py` | Sizes, colors, speed |

## Tests

The tests run without opening a window.

```sh
pip install -r requirements-dev.txt
pytest
```

## License

[MIT](LICENSE). pygame-ce is a separate package under the LGPL 2.1.
