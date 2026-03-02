"""High-level game orchestration."""

from __future__ import annotations

import logging
from typing import Optional

from .board import BetType, Board, RollResult
from .player import Player

logger = logging.getLogger(__name__)


class CrapsGame:
    """Coordinate a player and board for a single-player craps game."""

    def __init__(self, player: Player, board: Optional[Board] = None) -> None:
        self._player = player
        self._board = board or Board()

    @property
    def player(self) -> Player:
        """Return the active player.

        :return: Player.
        :rtype: Player
        """

        return self._player

    @property
    def board(self) -> Board:
        """Return the game board.

        :return: Board.
        :rtype: Board
        """

        return self._board

    def place_bet(self, amount: float, bet_type: BetType = BetType.PASS_LINE, point: Optional[int] = None) -> None:
        """Place a bet for the player.

        :param amount: Bet amount.
        :type amount: float
        :param bet_type: Bet type.
        :type bet_type: BetType
        :param point: Optional point for point-based bets.
        :type point: int | None
        """

        self._board.place_bet(self._player, amount, bet_type, point)

    def roll(self) -> RollResult:
        """Roll the dice and resolve bets.

        :return: Roll result.
        :rtype: RollResult
        """

        result = self._board.roll_dice()
        logger.debug("Roll outcome: %s", result)
        return result
