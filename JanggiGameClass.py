# Author: Matthew DeMichele
# Description: The rules of Janggi (Korean chess).
"""Rules engine for Janggi.

Squares are named by column and row, 'a1' to 'i10'. Red starts on rows 1 to 4, Blue on rows
7 to 10, and Blue moves first. Inside the class a square is a (row, column) pair from (0, 0).
"""

ROWS, COLUMNS = 10, 9
ORTHOGONAL = [(1, 0), (-1, 0), (0, 1), (0, -1)]
DIAGONAL = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
FORWARD = {"R": 1, "B": -1}
PLAYERS = {"red": "R", "blue": "B"}

# The marked diagonals join each palace's center to its four corners, and nothing else.
PALACE_CENTERS = [(1, 4), (8, 4)]
PALACE = {(row + dr, col + dc) for row, col in PALACE_CENTERS for dr in (-1, 0, 1) for dc in (-1, 0, 1)}
PALACE_CORNERS = {(row + dr, col + dc) for row, col in PALACE_CENTERS for dr, dc in DIAGONAL}

LETTERS = {"General": "G", "Guard": "A", "Elephant": "E", "Horse": "H",
           "Chariot": "R", "Cannon": "C", "Soldier": "S"}


def to_square(name):
    """'a10' -> (9, 0). Returns None if there is no such square."""
    column, row = name[:1], name[1:]
    if column and column in "abcdefghi" and row in {str(n) for n in range(1, ROWS + 1)}:
        return int(row) - 1, "abcdefghi".index(column)
    return None


def to_name(square):
    """(9, 0) -> 'a10'"""
    return "abcdefghi"[square[1]] + str(square[0] + 1)


def on_board(square):
    return 0 <= square[0] < ROWS and 0 <= square[1] < COLUMNS


def step(square, direction, count=1):
    return square[0] + direction[0] * count, square[1] + direction[1] * count


def lines_from(square):
    """The directions a piece standing here may move along: straight, plus any palace diagonal."""
    lines = list(ORTHOGONAL)
    if square in PALACE_CENTERS or square in PALACE_CORNERS:
        lines += [d for d in DIAGONAL if step(square, d) in PALACE]
    return lines


class JanggiGame:
    """A game of Janggi: the board, whose turn it is, and whether anyone has won."""

    def __init__(self):
        """Sets up the starting position."""
        self._state = "UNFINISHED"
        self._turn = "B"
        self._board = {}  # (row, column) -> (player, piece)
        red = ["Chariot", "Elephant", "Horse", "Guard", None, "Guard", "Elephant", "Horse", "Chariot"]
        blue = ["Chariot", "Elephant", "Horse", "Guard", None, "Guard", "Horse", "Elephant", "Chariot"]
        for player, back_row, back, general, cannons, soldiers in (
                ("R", red, 0, 1, 2, 3), ("B", blue, 9, 8, 7, 6)):
            for col, piece in enumerate(back_row):
                if piece:
                    self._board[back, col] = (player, piece)
            self._board[general, 4] = (player, "General")
            for col in (1, 7):
                self._board[cannons, col] = (player, "Cannon")
            for col in range(0, COLUMNS, 2):
                self._board[soldiers, col] = (player, "Soldier")

    # ---------- playing ----------

    def get_game_state(self):
        """Returns 'UNFINISHED', 'RED_WON', 'BLUE_WON' or 'DRAW'."""
        return self._state

    def get_turn(self):
        """Returns 'red' or 'blue'."""
        return "red" if self._turn == "R" else "blue"

    def get_piece(self, name):
        """Returns ('red' or 'blue', piece) for a square, or None if it is empty."""
        piece = self._board.get(to_square(name))
        return piece and ("red" if piece[0] == "R" else "blue", piece[1])

    def is_in_check(self, player):
        """Returns True if the general of 'red' or 'blue' could be captured next move."""
        return self._in_check(PLAYERS[player])

    def legal_moves(self):
        """Returns every (from, to) the current player can make. Passing is not included."""
        if self._state != "UNFINISHED":
            return []
        return [(to_name(a), to_name(b)) for a, b in self._legal_moves(self._turn)]

    def can_pass(self):
        """A player may pass at any time except when in check."""
        return self._state == "UNFINISHED" and not self._in_check(self._turn)

    def make_move(self, move_from, move_to):
        """Makes a move and returns True, or returns False and changes nothing if it is illegal.

        Moving to the same square passes the turn."""
        start, end = to_square(move_from), to_square(move_to)
        if self._state != "UNFINISHED" or start is None or end is None:
            return False
        facing_before = self._generals_facing()
        if start == end:
            if not self.can_pass():
                return False
        else:
            piece = self._board.get(start)
            if piece is None or piece[0] != self._turn or end not in self._targets(start):
                return False
            if not self._is_safe(start, end):
                return False
            self._board[end] = self._board.pop(start)
        self._turn = self._other(self._turn)
        self._update_state(facing_before)
        return True

    # ---------- rules ----------

    @staticmethod
    def _other(player):
        return "R" if player == "B" else "B"

    def _update_state(self, facing_before):
        """Checkmate wins. Generals left facing each other for a full turn is a draw (bikjang)."""
        if self._in_check(self._turn) and not self._legal_moves(self._turn):
            self._state = "RED_WON" if self._turn == "B" else "BLUE_WON"
        elif facing_before and self._generals_facing():
            self._state = "DRAW"

    def _find_general(self, player):
        return next(sq for sq, piece in self._board.items() if piece == (player, "General"))

    def _generals_facing(self):
        """True if the generals share a column with nothing between them."""
        red, blue = self._find_general("R"), self._find_general("B")
        return red[1] == blue[1] and not any((row, red[1]) in self._board for row in range(red[0] + 1, blue[0]))

    def _in_check(self, player):
        general = self._find_general(player)
        return any(general in self._targets(sq) for sq, piece in list(self._board.items()) if piece[0] != player)

    def _is_safe(self, start, end):
        """True if a move does not leave the mover's own general in check."""
        player, captured = self._board[start][0], self._board.get(end)
        self._board[end] = self._board.pop(start)
        safe = not self._in_check(player)
        self._board[start] = self._board.pop(end)
        if captured:
            self._board[end] = captured
        return safe

    def _legal_moves(self, player):
        return [(start, end) for start in [sq for sq, piece in self._board.items() if piece[0] == player]
                for end in self._targets(start) if self._is_safe(start, end)]

    def _targets(self, start):
        """Squares the piece on `start` can reach, ignoring whether that exposes its general."""
        player, piece = self._board[start]
        if piece in ("General", "Guard"):
            reach = [step(start, d) for d in lines_from(start) if step(start, d) in PALACE]
        elif piece == "Soldier":
            backward = -FORWARD[player]
            reach = [step(start, d) for d in lines_from(start) if d[0] != backward]
        elif piece == "Horse":
            reach = self._leaps(start, diagonal_steps=1)
        elif piece == "Elephant":
            reach = self._leaps(start, diagonal_steps=2)
        elif piece == "Chariot":
            reach = self._slides(start)
        else:
            reach = self._cannon_jumps(start)
        return [sq for sq in reach if on_board(sq) and self._board.get(sq, " ")[0] != player]

    def _leaps(self, start, diagonal_steps):
        """Horse and elephant: one step straight, then diagonally outward. Any piece on the way blocks."""
        reach = []
        for d in ORTHOGONAL:
            first = step(start, d)
            for out in DIAGONAL:
                if d[0] not in (0, out[0]) or d[1] not in (0, out[1]):
                    continue  # that diagonal turns back
                path = [first] + [step(first, out, n) for n in range(1, diagonal_steps)]
                if not any(sq in self._board for sq in path):
                    reach.append(step(first, out, diagonal_steps))
        return reach

    def _ray(self, start, direction):
        """Squares from `start` in a line, to the edge of the board or the end of the palace diagonal."""
        square = step(start, direction)
        while on_board(square) and (0 in direction or square in PALACE):
            yield square
            square = step(square, direction)

    def _slides(self, start):
        """Chariot: any distance along a line until something is in the way."""
        reach = []
        for d in lines_from(start):
            for square in self._ray(start, d):
                reach.append(square)
                if square in self._board:
                    break
        return reach

    def _cannon_jumps(self, start):
        """Cannon: must jump exactly one piece, and can neither jump nor capture another cannon."""
        reach = []
        for d in lines_from(start):
            jumped = False
            for square in self._ray(start, d):
                piece = self._board.get(square)
                if piece and piece[1] == "Cannon":
                    break
                if jumped:
                    reach.append(square)
                    if piece:
                        break
                elif piece:
                    jumped = True
        return reach

    # ---------- display ----------

    def print_board(self):
        """Prints the board. Blue pieces are capitals, Red pieces are lowercase."""
        print("     " + " ".join("abcdefghi"))
        for row in range(ROWS):
            cells = []
            for col in range(COLUMNS):
                piece = self._board.get((row, col))
                letter = LETTERS[piece[1]] if piece else "."
                cells.append(letter if piece and piece[0] == "B" else letter.lower())
            print(f"{row + 1:>3}  " + " ".join(cells))
