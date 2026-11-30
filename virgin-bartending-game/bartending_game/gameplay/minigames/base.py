
"""Shared Template Method implementation for selection minigames."""

from abc import ABC, abstractmethod
from dataclasses import dataclass

from bartending_game.models.drink import Drink


@dataclass(frozen=True)
class SelectionResult:
    """Describe the outcome of one valid player selection."""

    selected_id: str
    correct: bool


class SelectionMinigame(ABC):
    """Define the shared algorithm for selecting drink components."""

    def __init__(self, drink: Drink) -> None:
        """Associate this minigame with its requested drink."""
        if not isinstance(drink, Drink):
            raise TypeError("drink must be a Drink.")

        self._drink = drink

    @property
    def drink(self) -> Drink:
        """Return the recipe used by this minigame."""
        return self._drink

    def make_selection(self, selected_id: str) -> SelectionResult:
        """Execute the common selection algorithm."""
        if not isinstance(selected_id, str):
            raise TypeError("selected_id must be a string.")

        options = self.available_options()

        if selected_id not in options:
            raise ValueError("Unknown selection option.")

        correct_answer = self.correct_option()

        return SelectionResult(
            selected_id=selected_id,
            correct=selected_id == correct_answer,
        )

    @abstractmethod
    def available_options(self) -> tuple[str, ...]:
        """Return the options available in this minigame."""

    @abstractmethod
    def correct_option(self) -> str:
        """Return the correct option for the requested drink."""
