
"""Garnish selection minigame for bartending preparation."""

from bartending_game.gameplay.minigames.base import SelectionMinigame


class GarnishSelection(SelectionMinigame):
    """Let the player select the garnish required by a drink."""

    GARNISH_OPTIONS = (
        "orange",
        "orange_slice",
        "orange_peel",
        "cherry",
        "cherry_slice",
    )

    def available_options(self) -> tuple[str, ...]:
        """Return the available garnish choices."""
        return self.GARNISH_OPTIONS

    def correct_option(self) -> str:
        """Return the garnish required by the current recipe."""
        return self.drink.garnish_id
