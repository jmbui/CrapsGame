"""Command-line interface for playing Craps."""

from __future__ import annotations

import logging
from typing import Optional

from .board import BetType, Board, RollResult
from .player import Player

logger = logging.getLogger(__name__)


def main() -> None:
    """Run an interactive CLI session for the craps game."""

    logging.basicConfig(level=logging.INFO, format="%(message)s")
    logger.info("Welcome to Craps.")

    name = _prompt_text("Player name")
    balance = _prompt_float("Starting balance", minimum=1.0)
    player = Player(name, balance)
    board = Board()

    while True:
        _show_status(player, board)
        _show_options(board)
        command = _prompt_text("Command").lower()
        if command in {"quit", "exit"}:
            logger.info("Goodbye.")
            return
        if command == "bet":
            _handle_bet(player, board)
            continue
        if command == "roll":
            _handle_roll(board)
            continue

        logger.info("Unknown command. Choose one of the listed options.")


def _handle_bet(player: Player, board: Board) -> None:
    if board.line_bet is None:
        bet_type = _prompt_bet_type(
            "Line bet type",
            [BetType.PASS_LINE, BetType.DONT_PASS],
        )
        amount = _prompt_float("Line bet amount", minimum=1.0, maximum=player.balance)
        board.place_bet(player, amount, bet_type)
        return

    bet_type = _prompt_bet_type(
        "Bet type",
        [
            BetType.PASS_ODDS,
            BetType.DONT_PASS_ODDS,
            BetType.COME,
            BetType.DONT_COME,
            BetType.COME_ODDS,
            BetType.DONT_COME_ODDS,
            BetType.PLACE,
            BetType.FIELD,
        ],
    )

    amount = _prompt_float("Bet amount", minimum=1.0, maximum=player.balance)
    point = None
    if bet_type in {BetType.COME_ODDS, BetType.DONT_COME_ODDS, BetType.PLACE}:
        point = _prompt_point("Point (4,5,6,8,9,10)")

    board.place_bet(player, amount, bet_type, point)


def _handle_roll(board: Board) -> None:
    try:
        result = board.roll_dice()
    except RuntimeError as exc:
        logger.info(str(exc))
        return

    _describe_roll(result)


def _show_status(player: Player, board: Board) -> None:
    point = board.point
    phase = board.phase.value
    line = board.line_bet.bet_type.value if board.line_bet else "none"
    logger.info("\nBalance: %.2f | Phase: %s | Point: %s | Line bet: %s", player.balance, phase, point, line)


def _show_options(board: Board) -> None:
    logger.info("\nOptions:")
    logger.info("  bet  - place a bet")
    logger.info("  roll - roll the dice")
    logger.info("  quit - exit the game")
    if board.line_bet is None:
        logger.info("Note: You must place a line bet before rolling.")


def _describe_roll(result: RollResult) -> None:
    logger.info(
        "Rolled %s + %s = %s (%s)",
        result.die_one,
        result.die_two,
        result.total,
        result.outcome.value.replace("_", " "),
    )
    if result.point is not None:
        logger.info("Point is %s", result.point)


def _prompt_text(label: str) -> str:
    while True:
        value = input(f"{label}: ").strip()
        if value:
            return value
        logger.info("Please enter a value.")


def _prompt_float(label: str, minimum: float = 0.0, maximum: Optional[float] = None) -> float:
    while True:
        raw = input(f"{label}: ").strip()
        try:
            value = float(raw)
        except ValueError:
            logger.info("Enter a numeric value.")
            continue

        if value < minimum:
            logger.info("Value must be at least %.2f", minimum)
            continue
        if maximum is not None and value > maximum:
            logger.info("Value must be at most %.2f", maximum)
            continue
        return value


def _prompt_bet_type(label: str, options: list[BetType]) -> BetType:
    option_map = {str(i + 1): option for i, option in enumerate(options)}
    choices = ", ".join([f"{i}. {opt.value}" for i, opt in enumerate(options, start=1)])
    while True:
        logger.info("%s options: %s", label, choices)
        selection = input(f"{label} (1-{len(options)}): ").strip()
        if selection in option_map:
            return option_map[selection]
        logger.info("Select a valid option.")


def _prompt_point(label: str) -> int:
    allowed = {4, 5, 6, 8, 9, 10}
    while True:
        raw = input(f"{label}: ").strip()
        try:
            value = int(raw)
        except ValueError:
            logger.info("Enter a valid point number.")
            continue
        if value not in allowed:
            logger.info("Point must be 4, 5, 6, 8, 9, or 10.")
            continue
        return value
