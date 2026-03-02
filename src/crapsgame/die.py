"""Dice primitives for the Craps game."""

from __future__ import annotations

import logging
import random

logger = logging.getLogger(__name__)


class Die:
    """A single die with a configurable number of sides.

    :param sides: Number of sides on the die.
    :type sides: int
    """

    def __init__(self, sides: int = 6) -> None:
        if sides < 2:
            raise ValueError("Die must have at least two sides.")
        self._sides = sides

    @property
    def sides(self) -> int:
        """Return the number of sides on the die.

        :return: Number of sides.
        :rtype: int
        """

        return self._sides

    def roll(self) -> int:
        """Roll the die and return the face value.

        :return: Face value of the roll.
        :rtype: int
        """

        value = random.randint(1, self._sides)
        logger.debug("Rolled die: %s", value)
        return value
