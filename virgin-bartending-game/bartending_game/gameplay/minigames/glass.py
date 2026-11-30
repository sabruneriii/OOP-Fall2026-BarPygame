
"""Glass selection minigame for bartending preparation."""

from bartending_game.gameplay.minigames.base import SelectionMinigame


class GlassSelection(SelectionMinigame):
    """Let the player select the glass required by a drink."""

    GLASS_OPTIONS = (
        "stemmed",
        "martini",
    )

    def available_options(self) -> tuple[str, ...]:
        """Return the available glass choices."""
        return self.GLASS_OPTIONS

    def correct_option(self) -> str:
        """Return the glass required by the current recipe."""
        return self.drink.glass_id
