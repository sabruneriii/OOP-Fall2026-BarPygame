
"""Immutable drink definitions for the bartending game."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Drink:
    """Define a drink's recipe and completed sprite."""

    drink_id: str
    name: str
    glass_id: str
    ingredient_id: str
    garnish_id: str
    completed_sprite: str

    def __post_init__(self) -> None:
        """Validate all required drink information."""
        for field_name in (
            "drink_id",
            "name",
            "glass_id",
            "ingredient_id",
            "garnish_id",
            "completed_sprite",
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
