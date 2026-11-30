
"""Liquid selection minigame for bartending preparation."""

from bartending_game.gameplay.minigames.base import SelectionMinigame


class LiquidSelection(SelectionMinigame):
    """Let the player select the liquid required by a drink."""

    LIQUID_OPTIONS = (
        "red",
        "blue",
        "yellow",
    )

    def available_options(self) -> tuple[str, ...]:
        """Return the available liquid choices."""
        return self.LIQUID_OPTIONS

    def correct_option(self) -> str:
        """Return the liquid required by the current recipe."""
        return self.drink.ingredient_id
