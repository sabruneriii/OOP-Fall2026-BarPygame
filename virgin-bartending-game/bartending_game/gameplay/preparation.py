
"""Manage the preparation stages for one requested drink."""

from enum import Enum, auto

from bartending_game.gameplay.minigames.base import (
    SelectionMinigame,
    SelectionResult,
)
from bartending_game.gameplay.minigames.garnish import GarnishSelection
from bartending_game.gameplay.minigames.glass import GlassSelection
from bartending_game.gameplay.minigames.liquid import LiquidSelection
from bartending_game.models.drink import Drink


class PreparationStage(Enum):
    """The sequential stages of preparing a drink."""

    GLASS = auto()
    LIQUID = auto()
    GARNISH = auto()
    COMPLETE = auto()


class DrinkPreparation:
    """Track stage progression and mistakes for one drink."""

    _STAGE_ORDER = (
        PreparationStage.GLASS,
        PreparationStage.LIQUID,
        PreparationStage.GARNISH,
        PreparationStage.COMPLETE,
    )

    def __init__(self, drink: Drink) -> None:
        """Begin preparation at the glass selection stage."""
        if not isinstance(drink, Drink):
            raise TypeError("drink must be a Drink.")

        self._drink = drink
        self._stage_index = 0
        self._mistakes = 0

        self._minigames: dict[
            PreparationStage, SelectionMinigame
        ] = {
            PreparationStage.GLASS: GlassSelection(drink),
            PreparationStage.LIQUID: LiquidSelection(drink),
            PreparationStage.GARNISH: GarnishSelection(drink),
        }

    @property
    def drink(self) -> Drink:
        """Return the requested drink."""
        return self._drink

    @property
    def stage(self) -> PreparationStage:
        """Return the current preparation stage."""
        return self._STAGE_ORDER[self._stage_index]

    @property
    def mistakes(self) -> int:
        """Return the number of incorrect selections."""
        return self._mistakes

    @property
    def is_complete(self) -> bool:
        """Report whether all preparation stages are finished."""
        return self.stage is PreparationStage.COMPLETE

    @property
    def current_minigame(self) -> SelectionMinigame | None:
        """Return the active minigame, or None when complete."""
        return self._minigames.get(self.stage)

    def make_selection(self, selected_id: str) -> SelectionResult:
        """Validate a selection and update preparation progress."""
        minigame = self.current_minigame

        if minigame is None:
            raise RuntimeError(
                "Cannot select options after completion."
            )

        result = minigame.make_selection(selected_id)

        if result.correct:
            self.advance()
        else:
            self.record_mistake()

        return result

    def advance(self) -> None:
        """Advance after a minigame confirms a correct choice."""
        if self.is_complete:
            raise RuntimeError(
                "Cannot advance a completed preparation."
            )

        self._stage_index += 1

    def record_mistake(self) -> None:
        """Record an incorrect choice without changing stages."""
        if self.is_complete:
            raise RuntimeError(
                "Cannot record mistakes after completion."
            )

        self._mistakes += 1
