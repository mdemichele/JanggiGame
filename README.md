# Janggi

Janggi is Korean chess, a two-player strategy game. If it's new to you,
[Wikipedia has a good explanation of the rules](https://en.wikipedia.org/wiki/Janggi).

I started this as my portfolio project for CS 162 (Introduction to Computer Science II) at
Oregon State University in 2021 and left it unfinished. In 2026 I came back and finished it
with Claude.

## Play in the browser

Download or clone the repo and open `index.html`. It's one file with no server, no install and
no internet needed. Two players share the screen. Click a piece to see where it can go.

## Play in the terminal

```bash
python3 JanggiGameMain.py
```

Needs Python 3 and nothing else. Blue moves first. Type moves like `a7 a6`, or `pass`.

## Use the engine

```python
from JanggiGameClass import JanggiGame

game = JanggiGame()
game.make_move("a7", "a6")   # True if the move was legal and made
game.make_move("a4", "a4")   # moving to the same square passes the turn
game.is_in_check("blue")     # False
game.get_game_state()        # UNFINISHED, RED_WON, BLUE_WON or DRAW
game.legal_moves()           # every (from, to) for the current player
```

## Rules covered

- All seven pieces, including blocked horses and elephants, cannon jumps and the palace diagonals
- Check and checkmate. You can't make a move that leaves your own general in check
- Passing, except when you're in check
- Bikjang: if the generals face each other and the next player leaves it that way, it's a draw

Not covered: draws by repetition, tournament scoring by points, and choosing your own horse and
elephant setup before the game.

## Tests

```bash
python3 -m unittest discover -s tests
node --test tests/test_browser_engine.mjs
```

The browser has its own JavaScript copy of the rules, so a rule change has to be made in both
places. The Python rules are tested one by one, and both versions are tested against 20 full games in `tests/reference_games.json`.
The legal moves in those games come from
[Fairy-Stockfish](https://github.com/fairy-stockfish/Fairy-Stockfish), a separate engine.
