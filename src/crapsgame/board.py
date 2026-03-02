"""Craps board rules engine."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import logging
from typing import Dict, List, Optional, Tuple

from .die import Die
from .player import Player

logger = logging.getLogger(__name__)


class BetType(str, Enum):
    """Supported bet types."""

    PASS_LINE = "pass_line"
    DONT_PASS = "dont_pass"
    PASS_ODDS = "pass_odds"
    DONT_PASS_ODDS = "dont_pass_odds"
    COME = "come"
    DONT_COME = "dont_come"
    COME_ODDS = "come_odds"
    DONT_COME_ODDS = "dont_come_odds"
    PLACE = "place"
    FIELD = "field"


class RoundPhase(str, Enum):
    """Phases of a craps round."""

    COME_OUT = "come_out"
    POINT = "point"


class RollOutcome(str, Enum):
    """Outcome categories for a line bet roll."""

    WIN = "win"
    LOSE = "lose"
    PUSH = "push"
    POINT_ESTABLISHED = "point_established"
    ROLL_AGAIN = "roll_again"


@dataclass(frozen=True)
class Bet:
    """Represents a bet placed on the board.

    :param player: Player who placed the bet.
    :type player: Player
    :param amount: Bet amount.
    :type amount: float
    :param bet_type: Type of bet.
    :type bet_type: BetType
    :param point: Optional point associated with the bet.
    :type point: int | None
    """

    player: Player
    amount: float
    bet_type: BetType
    point: Optional[int] = None


@dataclass(frozen=True)
class RollResult:
    """Result of a dice roll.

    :param die_one: First die value.
    :type die_one: int
    :param die_two: Second die value.
    :type die_two: int
    :param total: Total of both dice.
    :type total: int
    :param outcome: Outcome classification for the line bet.
    :type outcome: RollOutcome
    :param phase: Current round phase.
    :type phase: RoundPhase
    :param point: Current point value, if any.
    :type point: int | None
    """

    die_one: int
    die_two: int
    total: int
    outcome: RollOutcome
    phase: RoundPhase
    point: Optional[int]


class Board:
    """Craps board that manages dice, bets, and the round state."""

    _POINTS = {4, 5, 6, 8, 9, 10}

    def __init__(self, die_one: Optional[Die] = None, die_two: Optional[Die] = None) -> None:
        self._die_one = die_one or Die()
        self._die_two = die_two or Die()
        self._line_bet: Optional[Bet] = None
        self._line_odds: Optional[Bet] = None
        self._phase = RoundPhase.COME_OUT
        self._point: Optional[int] = None
        self._come_pending: List[Bet] = []
        self._come_points: Dict[int, List[Bet]] = {point: [] for point in self._POINTS}
        self._dont_come_points: Dict[int, List[Bet]] = {point: [] for point in self._POINTS}
        self._come_odds: Dict[int, List[Bet]] = {point: [] for point in self._POINTS}
        self._dont_come_odds: Dict[int, List[Bet]] = {point: [] for point in self._POINTS}
        self._place_bets: Dict[int, Bet] = {}
        self._field_bets: List[Bet] = []

    @property
    def phase(self) -> RoundPhase:
        """Return the current round phase.

        :return: Round phase.
        :rtype: RoundPhase
        """

        return self._phase

    @property
    def point(self) -> Optional[int]:
        """Return the current point, if established.

        :return: Point value or None.
        :rtype: int | None
        """

        return self._point

    @property
    def line_bet(self) -> Optional[Bet]:
        """Return the current line bet, if any.

        :return: Line bet or None.
        :rtype: Bet | None
        """

        return self._line_bet

    def place_bet(
        self,
        player: Player,
        amount: float,
        bet_type: BetType = BetType.PASS_LINE,
        point: Optional[int] = None,
    ) -> Bet:
        """Place a bet on the board.

        :param player: Player placing the bet.
        :type player: Player
        :param amount: Bet amount.
        :type amount: float
        :param bet_type: Bet type.
        :type bet_type: BetType
        :param point: Optional point for point-based bets.
        :type point: int | None
        :return: The bet.
        :rtype: Bet
        :raises ValueError: If the bet configuration is invalid.
        :raises RuntimeError: If the bet cannot be placed in the current state.
        """

        if amount <= 0:
            raise ValueError("Bet amount must be positive.")

        if bet_type in {BetType.PASS_LINE, BetType.DONT_PASS}:
            return self._place_line_bet(player, amount, bet_type)

        if bet_type in {BetType.PASS_ODDS, BetType.DONT_PASS_ODDS}:
            return self._place_line_odds(player, amount, bet_type)

        if bet_type in {BetType.COME, BetType.DONT_COME}:
            return self._place_come_bet(player, amount, bet_type)

        if bet_type in {BetType.COME_ODDS, BetType.DONT_COME_ODDS}:
            return self._place_come_odds(player, amount, bet_type, point)

        if bet_type == BetType.PLACE:
            return self._place_place_bet(player, amount, point)

        if bet_type == BetType.FIELD:
            return self._place_field_bet(player, amount)

        raise ValueError(f"Unsupported bet type: {bet_type}")

    def roll_dice(self) -> RollResult:
        """Roll both dice and resolve bets.

        :return: RollResult describing the roll.
        :rtype: RollResult
        :raises RuntimeError: If no line bet is active.
        """

        if self._line_bet is None:
            raise RuntimeError("Place a line bet before rolling the dice.")

        die_one = self._die_one.roll()
        die_two = self._die_two.roll()
        total = die_one + die_two

        self._resolve_field(total)

        if self._phase == RoundPhase.COME_OUT:
            outcome = self._resolve_come_out(total)
        else:
            outcome = self._resolve_point(total)

        logger.info("Rolled dice: %s + %s = %s (%s)", die_one, die_two, total, outcome.value)
        return RollResult(
            die_one=die_one,
            die_two=die_two,
            total=total,
            outcome=outcome,
            phase=self._phase,
            point=self._point,
        )

    def _place_line_bet(self, player: Player, amount: float, bet_type: BetType) -> Bet:
        if self._line_bet is not None:
            raise RuntimeError("A line bet is already active.")
        wagered = player.place_bet(amount)
        self._line_bet = Bet(player=player, amount=wagered, bet_type=bet_type)
        self._line_odds = None
        self._phase = RoundPhase.COME_OUT
        self._point = None
        logger.info("Line bet placed: %s %.2f (%s)", player.name, wagered, bet_type.value)
        return self._line_bet

    def _place_line_odds(self, player: Player, amount: float, bet_type: BetType) -> Bet:
        if self._line_bet is None or self._point is None:
            raise RuntimeError("Line odds require an established point.")
        if bet_type == BetType.PASS_ODDS and self._line_bet.bet_type != BetType.PASS_LINE:
            raise RuntimeError("Pass odds require a pass line bet.")
        if bet_type == BetType.DONT_PASS_ODDS and self._line_bet.bet_type != BetType.DONT_PASS:
            raise RuntimeError("Don't pass odds require a don't pass bet.")
        if self._line_odds is not None:
            raise RuntimeError("Line odds already placed.")
        wagered = player.place_bet(amount)
        self._line_odds = Bet(player=player, amount=wagered, bet_type=bet_type, point=self._point)
        logger.info("Line odds placed: %s %.2f (%s)", player.name, wagered, bet_type.value)
        return self._line_odds

    def _place_come_bet(self, player: Player, amount: float, bet_type: BetType) -> Bet:
        if self._phase != RoundPhase.POINT:
            raise RuntimeError("Come bets are only allowed after the point is established.")
        wagered = player.place_bet(amount)
        bet = Bet(player=player, amount=wagered, bet_type=bet_type)
        self._come_pending.append(bet)
        logger.info("Come bet placed: %s %.2f (%s)", player.name, wagered, bet_type.value)
        return bet

    def _place_come_odds(
        self, player: Player, amount: float, bet_type: BetType, point: Optional[int]
    ) -> Bet:
        if point is None or point not in self._POINTS:
            raise ValueError("Come odds require a valid point (4,5,6,8,9,10).")
        if bet_type == BetType.COME_ODDS and not self._come_points[point]:
            raise RuntimeError("Come odds require an existing come point bet.")
        if bet_type == BetType.DONT_COME_ODDS and not self._dont_come_points[point]:
            raise RuntimeError("Don't come odds require an existing don't come point bet.")
        wagered = player.place_bet(amount)
        bet = Bet(player=player, amount=wagered, bet_type=bet_type, point=point)
        if bet_type == BetType.COME_ODDS:
            self._come_odds[point].append(bet)
        else:
            self._dont_come_odds[point].append(bet)
        logger.info("Come odds placed: %s %.2f (%s on %s)", player.name, wagered, bet_type.value, point)
        return bet

    def _place_place_bet(self, player: Player, amount: float, point: Optional[int]) -> Bet:
        if point is None or point not in self._POINTS:
            raise ValueError("Place bets require a valid point (4,5,6,8,9,10).")
        if point in self._place_bets:
            raise RuntimeError("Place bet already exists on this point.")
        wagered = player.place_bet(amount)
        bet = Bet(player=player, amount=wagered, bet_type=BetType.PLACE, point=point)
        self._place_bets[point] = bet
        logger.info("Place bet placed: %s %.2f (point %s)", player.name, wagered, point)
        return bet

    def _place_field_bet(self, player: Player, amount: float) -> Bet:
        wagered = player.place_bet(amount)
        bet = Bet(player=player, amount=wagered, bet_type=BetType.FIELD)
        self._field_bets.append(bet)
        logger.info("Field bet placed: %s %.2f", player.name, wagered)
        return bet

    def _resolve_come_out(self, total: int) -> RollOutcome:
        if self._line_bet is None:
            raise RuntimeError("No line bet to resolve.")

        bet = self._line_bet
        if bet.bet_type == BetType.PASS_LINE:
            if total in {7, 11}:
                self._pay_even(bet)
                self._clear_line_bets()
                return RollOutcome.WIN
            if total in {2, 3, 12}:
                self._clear_line_bets()
                return RollOutcome.LOSE
        else:
            if total in {2, 3}:
                self._pay_even(bet)
                self._clear_line_bets()
                return RollOutcome.WIN
            if total in {7, 11}:
                self._clear_line_bets()
                return RollOutcome.LOSE
            if total == 12:
                self._push(bet)
                self._clear_line_bets()
                return RollOutcome.PUSH

        self._phase = RoundPhase.POINT
        self._point = total
        return RollOutcome.POINT_ESTABLISHED

    def _resolve_point(self, total: int) -> RollOutcome:
        if self._line_bet is None or self._point is None:
            raise RuntimeError("Point phase requires an active line bet and point.")

        newly_moved = self._resolve_pending_come(total)
        self._resolve_place_bets(total)
        self._resolve_come_points(total, newly_moved)

        if total == self._point:
            self._resolve_line_win()
            return RollOutcome.WIN

        if total == 7:
            self._resolve_seven_out()
            return RollOutcome.LOSE

        return RollOutcome.ROLL_AGAIN

    def _resolve_pending_come(self, total: int) -> set[int]:
        if not self._come_pending:
            return set()

        moved_points: set[int] = set()
        for bet in self._come_pending:
            if bet.bet_type == BetType.COME:
                if total in {7, 11}:
                    self._pay_even(bet)
                    continue
                if total in {2, 3, 12}:
                    continue
                self._come_points[total].append(bet)
                moved_points.add(total)
                continue
            else:
                if total in {2, 3}:
                    self._pay_even(bet)
                    continue
                if total in {7, 11}:
                    continue
                if total == 12:
                    self._push(bet)
                    continue
                self._dont_come_points[total].append(bet)
                moved_points.add(total)
                continue
        self._come_pending = []
        return moved_points

    def _resolve_place_bets(self, total: int) -> None:
        if total == 7:
            if self._place_bets:
                logger.info("Seven-out clears place bets.")
            self._place_bets.clear()
            return

        if total in self._place_bets:
            bet = self._place_bets[total]
            multiplier = self._place_multiplier(total)
            self._pay(bet, multiplier)
            logger.info("Place bet won on %s", total)

    def _resolve_come_points(self, total: int, newly_moved: set[int]) -> None:
        if total in newly_moved:
            return

        if total == 7:
            for point, bets in self._come_points.items():
                for bet in bets:
                    logger.info("Come bet lost on seven-out.")
                self._come_points[point] = []
            for point, bets in self._dont_come_points.items():
                for bet in bets:
                    self._pay_even(bet)
                self._dont_come_points[point] = []
            for point in self._POINTS:
                self._resolve_odds(point, BetType.DONT_COME_ODDS, won=True)
                self._resolve_odds(point, BetType.COME_ODDS, won=False)
            return

        if total in self._come_points:
            winning_bets = self._come_points[total]
            for bet in winning_bets:
                self._pay_even(bet)
            self._come_points[total] = []
            self._resolve_odds(total, BetType.COME_ODDS, won=True)

        if total in self._dont_come_points:
            losing_bets = self._dont_come_points[total]
            for _ in losing_bets:
                logger.info("Don't come bet lost on point hit.")
            self._dont_come_points[total] = []
            self._resolve_odds(total, BetType.DONT_COME_ODDS, won=False)

    def _resolve_line_win(self) -> None:
        if self._line_bet is None or self._point is None:
            return

        bet = self._line_bet
        if bet.bet_type == BetType.PASS_LINE:
            self._pay_even(bet)
            self._resolve_line_odds(won=True)
        else:
            self._resolve_line_odds(won=False)
        self._clear_line_bets()

    def _resolve_seven_out(self) -> None:
        if self._line_bet is None or self._point is None:
            return

        bet = self._line_bet
        if bet.bet_type == BetType.DONT_PASS:
            self._pay_even(bet)
            self._resolve_line_odds(won=True)
        else:
            self._resolve_line_odds(won=False)
        self._clear_line_bets()

        if self._place_bets:
            logger.info("Seven-out clears place bets.")
        self._place_bets.clear()

        for point, bets in self._come_points.items():
            for _ in bets:
                logger.info("Come bet lost on seven-out.")
            self._come_points[point] = []

        for point, bets in self._dont_come_points.items():
            for bet in bets:
                self._pay_even(bet)
            self._dont_come_points[point] = []

        self._clear_come_odds()

    def _resolve_field(self, total: int) -> None:
        if not self._field_bets:
            return

        payouts = {2: 2.0, 12: 3.0, 3: 1.0, 4: 1.0, 9: 1.0, 10: 1.0, 11: 1.0}
        multiplier = payouts.get(total)
        for bet in self._field_bets:
            if multiplier is None:
                logger.info("Field bet lost on %s", total)
                continue
            self._pay(bet, multiplier)
        self._field_bets = []

    def _resolve_line_odds(self, won: bool) -> None:
        if self._line_odds is None or self._point is None:
            return

        bet = self._line_odds
        if won:
            multiplier = self._odds_multiplier(self._point, bet.bet_type)
            self._pay(bet, multiplier)
        else:
            logger.info("Line odds lost.")
        self._line_odds = None

    def _resolve_odds(self, point: int, bet_type: BetType, won: bool) -> None:
        if bet_type == BetType.COME_ODDS:
            bets = self._come_odds[point]
            self._come_odds[point] = []
        else:
            bets = self._dont_come_odds[point]
            self._dont_come_odds[point] = []

        for bet in bets:
            if won:
                multiplier = self._odds_multiplier(point, bet.bet_type)
                self._pay(bet, multiplier)
            else:
                logger.info("Odds bet lost on %s", point)

    def _clear_line_bets(self) -> None:
        self._line_bet = None
        self._line_odds = None
        self._phase = RoundPhase.COME_OUT
        self._point = None

    def _clear_come_odds(self) -> None:
        for point in self._POINTS:
            self._come_odds[point] = []
            self._dont_come_odds[point] = []

    def _pay_even(self, bet: Bet) -> None:
        self._pay(bet, 1.0)

    def _pay(self, bet: Bet, multiplier: float) -> None:
        payout = bet.amount * (1 + multiplier)
        bet.player.credit(payout)
        logger.info("Paid %s %.2f (multiplier %.2f)", bet.bet_type.value, payout, multiplier)

    def _push(self, bet: Bet) -> None:
        bet.player.credit(bet.amount)
        logger.info("Push on %s %.2f", bet.bet_type.value, bet.amount)

    def _place_multiplier(self, point: int) -> float:
        if point in {4, 10}:
            return 9 / 5
        if point in {5, 9}:
            return 7 / 5
        return 7 / 6

    def _odds_multiplier(self, point: int, bet_type: BetType) -> float:
        if bet_type in {BetType.PASS_ODDS, BetType.COME_ODDS}:
            if point in {4, 10}:
                return 2.0
            if point in {5, 9}:
                return 3 / 2
            return 6 / 5

        if point in {4, 10}:
            return 1 / 2
        if point in {5, 9}:
            return 2 / 3
        return 5 / 6
