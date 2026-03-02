"""Unit tests for craps game rules."""

from __future__ import annotations

import unittest
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from crapsgame import BetType, Board, Player


class SequenceDie:
    """Die that returns predetermined rolls."""

    def __init__(self, rolls: list[int]) -> None:
        self._rolls = list(rolls)

    def roll(self) -> int:
        if not self._rolls:
            raise RuntimeError("No more rolls configured.")
        return self._rolls.pop(0)


def make_board(die_one_rolls: list[int], die_two_rolls: list[int]) -> Board:
    return Board(die_one=SequenceDie(die_one_rolls), die_two=SequenceDie(die_two_rolls))


class CrapsRulesTests(unittest.TestCase):
    def test_pass_line_come_out_win(self) -> None:
        board = make_board([3], [4])
        player = Player("Alex", 100)
        board.place_bet(player, 10, BetType.PASS_LINE)

        result = board.roll_dice()

        self.assertEqual(result.outcome.value, "win")
        self.assertEqual(player.balance, 110)

    def test_dont_pass_push_on_twelve(self) -> None:
        board = make_board([6], [6])
        player = Player("Alex", 100)
        board.place_bet(player, 10, BetType.DONT_PASS)

        result = board.roll_dice()

        self.assertEqual(result.outcome.value, "push")
        self.assertEqual(player.balance, 100)

    def test_pass_line_odds_payout(self) -> None:
        board = make_board([2, 2], [2, 2])
        player = Player("Alex", 100)
        board.place_bet(player, 10, BetType.PASS_LINE)
        board.roll_dice()
        board.place_bet(player, 10, BetType.PASS_ODDS)

        board.roll_dice()

        self.assertEqual(player.balance, 130)

    def test_dont_pass_odds_payout(self) -> None:
        board = make_board([2, 3], [2, 4])
        player = Player("Alex", 100)
        board.place_bet(player, 10, BetType.DONT_PASS)
        board.roll_dice()
        board.place_bet(player, 10, BetType.DONT_PASS_ODDS)

        board.roll_dice()

        self.assertEqual(player.balance, 115)

    def test_come_bet_travels_and_wins(self) -> None:
        board = make_board([5, 3, 2], [5, 1, 2])
        player = Player("Alex", 100)
        board.place_bet(player, 10, BetType.PASS_LINE)
        board.roll_dice()
        board.place_bet(player, 10, BetType.COME)

        board.roll_dice()
        board.roll_dice()

        self.assertEqual(player.balance, 100)

    def test_place_bet_payout(self) -> None:
        board = make_board([3, 3], [3, 3])
        player = Player("Alex", 100)
        board.place_bet(player, 10, BetType.PASS_LINE)
        board.roll_dice()
        board.place_bet(player, 12, BetType.PLACE, point=6)

        board.roll_dice()

        self.assertEqual(player.balance, 124)

    def test_field_bet_payout(self) -> None:
        board = make_board([3, 1], [3, 1])
        player = Player("Alex", 100)
        board.place_bet(player, 10, BetType.PASS_LINE)
        board.roll_dice()
        board.place_bet(player, 10, BetType.FIELD)

        board.roll_dice()

        self.assertEqual(player.balance, 110)

    def test_seven_out_clears_bets(self) -> None:
        board = make_board([3, 2, 3], [3, 2, 4])
        player = Player("Alex", 100)
        board.place_bet(player, 10, BetType.PASS_LINE)
        board.roll_dice()
        board.place_bet(player, 10, BetType.COME)
        board.roll_dice()
        board.place_bet(player, 10, BetType.PLACE, point=8)

        board.roll_dice()

        self.assertEqual(player.balance, 70)


if __name__ == "__main__":
    unittest.main()
