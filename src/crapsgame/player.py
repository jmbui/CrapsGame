"""Player domain object."""

from __future__ import annotations

import logging

logger = logging.getLogger(__name__)


class Player:
    """Represents a player with a bank account for betting.

    :param name: Player name.
    :type name: str
    :param balance: Starting balance.
    :type balance: int | float
    """

    def __init__(self, name: str, balance: float) -> None:
        if balance < 0:
            raise ValueError("Starting balance cannot be negative.")
        self._name = name
        self._balance = float(balance)

    @property
    def name(self) -> str:
        """Return the player name.

        :return: Player name.
        :rtype: str
        """

        return self._name

    @property
    def balance(self) -> float:
        """Return the current account balance.

        :return: Current balance.
        :rtype: float
        """

        return self._balance

    def can_bet(self, amount: float) -> bool:
        """Return True if the player can cover the bet amount.

        :param amount: Bet amount.
        :type amount: float
        :return: Whether the player can place the bet.
        :rtype: bool
        """

        return 0 < amount <= self._balance

    def place_bet(self, amount: float) -> float:
        """Withdraw funds for a bet and return the wagered amount.

        :param amount: Bet amount.
        :type amount: float
        :return: Wagered amount.
        :rtype: float
        :raises ValueError: If amount is invalid or exceeds balance.
        """

        if amount <= 0:
            raise ValueError("Bet amount must be positive.")
        if amount > self._balance:
            raise ValueError("Insufficient funds to place bet.")
        self._balance -= amount
        logger.info("%s placed bet: %.2f", self._name, amount)
        return amount

    def credit(self, amount: float) -> None:
        """Credit winnings or refunds back to the account.

        :param amount: Amount to credit.
        :type amount: float
        :raises ValueError: If amount is negative.
        """

        if amount < 0:
            raise ValueError("Credit amount cannot be negative.")
        self._balance += amount
        logger.info("%s credited: %.2f", self._name, amount)
