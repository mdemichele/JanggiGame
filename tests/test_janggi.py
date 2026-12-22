import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from JanggiGameClass import JanggiGame, to_name, to_square  # noqa: E402

GAMES = json.loads((ROOT / "tests" / "reference_games.json").read_text())


def position(pieces, turn="blue"):
    """A game with only these pieces, e.g. {'e9': 'blue General'}."""
    game = JanggiGame()
    game._board = {to_square(sq): (p.split()[0][0].upper(), p.split()[1]) for sq, p in pieces.items()}
    game._turn = turn[0].upper()
    return game


def reach(game, square):
    return {end for start, end in game.legal_moves() if start == square}


# Generals in different columns, so they neither face each other nor get in the way.
GENERALS = {"d2": "red General", "f9": "blue General"}


class ReferenceGames(unittest.TestCase):
    """Whole games whose legal moves were worked out by a separate engine, Fairy-Stockfish."""

    def test_legal_moves_and_results_match(self):
        for number, reference in enumerate(GAMES):
            game, expected = JanggiGame(), dict(map(tuple, ((p, tuple(m)) for p, m in reference["legal"])))
            for ply in range(len(reference["moves"]) + 1):
                if ply in expected:
                    moves = sorted(a + b for a, b in game.legal_moves())
                    self.assertEqual(moves, sorted(expected[ply]), f"game {number}, move {ply}")
                if ply < len(reference["moves"]):
                    move = reference["moves"][ply]
                    split = 3 if move[2].isdigit() else 2
                    self.assertTrue(game.make_move(move[:split], move[split:]))
            self.assertEqual(game.get_game_state(), reference["result"], f"game {number}")


class OldBugs(unittest.TestCase):
    """Each of these was wrong in the 2021 version."""

    def test_chariot_moves(self):
        self.assertTrue(JanggiGame().make_move("a10", "a9"))

    def test_horse_can_open(self):
        self.assertTrue(JanggiGame().make_move("c10", "d8"))

    def test_fifth_soldier_follows_the_rules(self):
        self.assertFalse(JanggiGame().make_move("i7", "e2"))
        self.assertTrue(JanggiGame().make_move("i7", "i6"))

    def test_a10_to_a1_is_a_move_not_a_pass(self):
        game = JanggiGame()
        self.assertFalse(game.make_move("a10", "a1"))
        self.assertEqual(game.get_turn(), "blue")

    def test_checkmate_ends_the_game(self):
        game = position({"d1": "red General", "f9": "blue General", "i3": "blue Chariot",
                         "h2": "blue Chariot"})
        self.assertTrue(game.make_move("i3", "i1"))
        self.assertTrue(game.is_in_check("red"))
        self.assertEqual(game.get_game_state(), "BLUE_WON")
        self.assertFalse(game.make_move("d1", "d2"))


class Rules(unittest.TestCase):
    def test_soldier_goes_forward_sideways_and_diagonally_in_the_palace(self):
        game = position({**GENERALS, "d3": "blue Soldier", "d2": "red Guard", "f1": "red General"})
        self.assertEqual(reach(game, "d3"), {"c3", "e3", "d2", "e2"})

    def test_palace_diagonals_only_run_through_the_center(self):
        game = position({"d2": "red General", "e10": "blue General", "f9": "blue Guard"})
        self.assertEqual(reach(game, "f9"), {"f8", "e9", "f10"})

    def test_cannon_needs_one_piece_to_jump_and_never_a_cannon(self):
        game = position({**GENERALS, "a10": "blue Cannon", "a8": "blue Soldier", "a5": "red Horse",
                         "c10": "red Cannon", "c5": "red Soldier"})
        self.assertEqual(reach(game, "a10"), {"a7", "a6", "a5"})

    def test_elephant_is_blocked_along_its_path(self):
        pieces = {**GENERALS, "a5": "blue Elephant"}
        self.assertIn("c2", reach(position(pieces), "a5"))
        self.assertNotIn("c2", reach(position({**pieces, "b3": "red Soldier"}), "a5"))

    def test_cannot_expose_own_general(self):
        game = position({"d2": "red General", "e9": "blue General", "e8": "blue Horse", "e3": "red Chariot"})
        self.assertEqual(reach(game, "e8"), set())

    def test_cannot_pass_while_in_check(self):
        game = position({"d2": "red General", "e9": "blue General", "e3": "red Chariot"})
        self.assertFalse(game.make_move("e9", "e9"))

    def test_passing_changes_the_turn(self):
        game = JanggiGame()
        self.assertTrue(game.make_move("a4", "a4"))
        self.assertEqual(game.get_turn(), "red")

    def test_generals_left_facing_is_a_draw(self):
        pieces = {"e2": "red General", "f9": "blue General"}
        game = position(pieces)
        game.make_move("f9", "e9")
        self.assertEqual(game.get_game_state(), "UNFINISHED")
        game.make_move("e2", "e2")
        self.assertEqual(game.get_game_state(), "DRAW")
        game = position(pieces)
        game.make_move("f9", "e9")
        game.make_move("e2", "d2")
        self.assertEqual(game.get_game_state(), "UNFINISHED")

    def test_bad_squares_are_refused(self):
        for square in ("", "a", "a0", "a11", "j1", "a01", "zz"):
            self.assertFalse(JanggiGame().make_move("a7", square))

    def test_square_names_round_trip(self):
        self.assertTrue(all(to_square(to_name((r, c))) == (r, c) for r in range(10) for c in range(9)))


if __name__ == "__main__":
    unittest.main()
