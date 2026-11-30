
"""Immutable customer definitions for the bartending game."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Customer:
    """Define a customer's identity and presentation assets."""

    customer_id: str
    name: str
    full_body_sprite: str
    neutral_portrait: str
    alternate_portrait: str

    def __post_init__(self) -> None:
        """Validate required customer information."""
        for field_name in (
            "customer_id",
            "name",
            "full_body_sprite",
            "neutral_portrait",
            "alternate_portrait",
        ):
            value = getattr(self, field_name)

            if not isinstance(value, str):
                raise TypeError(
                    f"{field_name} must be a string."
                )

            if not value.strip():
                raise ValueError(
                    f"{field_name} cannot be empty."
                )
