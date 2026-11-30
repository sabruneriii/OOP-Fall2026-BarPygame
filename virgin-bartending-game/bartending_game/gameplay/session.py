
"""Runtime management of a timed bartending level."""

from enum import Enum, auto

from bartending_game.models.catalog import get_customer, get_drink
from bartending_game.models.customer import Customer
from bartending_game.models.drink import Drink
from bartending_game.models.level import LevelConfig, LevelOrder


class SessionStatus(Enum):
    """Possible states of a gameplay session."""

    ACTIVE = auto()
    COMPLETED = auto()
    TIMED_OUT = auto()


class GameSession:
    """Track time and order progression for one level attempt."""

    def __init__(self, level: LevelConfig) -> None:
        if not isinstance(level, LevelConfig):
            raise TypeError("level must be a LevelConfig.")

        # Validate references before gameplay begins.
        for order in level.orders:
            get_customer(order.customer_id)
            get_drink(order.drink_id)

        self._level = level
        self._order_index = 0
        self._remaining_time = float(level.time_limit_seconds)
        self._status = SessionStatus.ACTIVE

    @property
    def level(self) -> LevelConfig:
        """The immutable level definition."""
        return self._level

    @property
    def status(self) -> SessionStatus:
        """The current session status."""
        return self._status

    @property
    def remaining_time(self) -> float:
        """Seconds remaining in the session."""
        return self._remaining_time

    @property
    def completed_orders(self) -> int:
        """Number of successfully completed orders."""
        return self._order_index

    @property
    def current_order(self) -> LevelOrder | None:
        """Return the active order, if the session is active."""
        if self._status is not SessionStatus.ACTIVE:
            return None

        return self._level.orders[self._order_index]

    @property
    def current_customer(self) -> Customer | None:
        """Resolve the customer for the active order."""
        order = self.current_order
        if order is None:
            return None

        return get_customer(order.customer_id)

    @property
    def current_drink(self) -> Drink | None:
        """Resolve the drink for the active order."""
        order = self.current_order
        if order is None:
            return None

        return get_drink(order.drink_id)

    def update(self, delta_seconds: float) -> None:
        """Advance the session timer by elapsed seconds."""
        if not isinstance(delta_seconds, (int, float)):
            raise TypeError("delta_seconds must be numeric.")

        if isinstance(delta_seconds, bool):
            raise TypeError("delta_seconds must be numeric.")

        if not 0 <= delta_seconds < float("inf"):
            raise ValueError(
                "delta_seconds must be finite and nonnegative."
            )

        if self._status is not SessionStatus.ACTIVE:
            return

        self._remaining_time = max(
            0.0,
            self._remaining_time - delta_seconds,
        )

        if self._remaining_time == 0.0:
            self._status = SessionStatus.TIMED_OUT

    def complete_order(self) -> None:
        """Complete the active order and advance the sequence."""
        if self._status is not SessionStatus.ACTIVE:
            raise RuntimeError(
                "Cannot complete an order in a finished session."
            )

        self._order_index += 1

        if self._order_index == len(self._level.orders):
            self._status = SessionStatus.COMPLETED
