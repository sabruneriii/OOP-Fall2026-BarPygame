
"""Immutable models for predefined bartending levels."""

from dataclasses import dataclass


@dataclass(frozen=True)
class LevelOrder:
    """Identify a customer's predefined drink order."""

    customer_id: str
    drink_id: str

    def __post_init__(self) -> None:
        """Validate customer and drink identifiers."""
        for name, value in (
            ("customer_id", self.customer_id),
            ("drink_id", self.drink_id),
        ):
            if not isinstance(value, str):
                raise TypeError(f"{name} must be a string.")

            if not value or not value.strip():
                raise ValueError(f"{name} cannot be empty.")


@dataclass(frozen=True)
class LevelConfig:
    """Define a deterministic sequence of customer orders."""

    level_id: str
    name: str
    time_limit_seconds: int
    orders: tuple[LevelOrder, ...]

    def __post_init__(self) -> None:
        """Validate a predefined level configuration."""
        for field_name, value in (
            ("level_id", self.level_id),
            ("name", self.name),
        ):
            if not isinstance(value, str):
                raise TypeError(
                    f"{field_name} must be a string."
                )

            if not value or not value.strip():
                raise ValueError(
                    f"{field_name} cannot be empty."
                )

        if (
            type(self.time_limit_seconds) is not int
        ):
            raise TypeError(
                "time_limit_seconds must be an integer."
            )

        if self.time_limit_seconds <= 0:
            raise ValueError(
                "time_limit_seconds must be positive."
            )

        if not isinstance(self.orders, tuple):
            raise TypeError("orders must be a tuple.")

        if not self.orders:
            raise ValueError(
                "A level must contain at least one order."
            )

        if not all(
            isinstance(order, LevelOrder)
            for order in self.orders
        ):
            raise TypeError(
                "All orders must be LevelOrder instances."
            )
