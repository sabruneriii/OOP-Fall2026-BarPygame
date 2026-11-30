
"""Clickable image options for bartending selection minigames."""

from collections.abc import Callable
from functools import partial

import pygame

from bartending_game.gameplay.minigames.base import SelectionMinigame
from bartending_game.gameplay.preparation import PreparationStage
from bartending_game.presentation.assets import AssetManager
from bartending_game.presentation.buttons import Button
from bartending_game.presentation.selection_assets import (
    get_option_sprite,
)


class SelectionPanel:
    """Display and handle the options of one selection minigame."""

    OPTION_SIZE = (110, 140)
    OPTION_GAP = 20
    CENTER_X = 850
    TOP_Y = 495

    def __init__(
        self,
        assets: AssetManager,
        stage: PreparationStage,
        minigame: SelectionMinigame,
        on_select: Callable[[str], None],
    ) -> None:
        """Build the image buttons for the supplied minigame."""
        if not isinstance(stage, PreparationStage):
            raise TypeError("stage must be a PreparationStage.")

        if not isinstance(minigame, SelectionMinigame):
            raise TypeError(
                "minigame must be a SelectionMinigame."
            )

        self._stage = stage
        self._buttons: list[Button] = []

        options = minigame.available_options()

        total_width = (
            len(options) * self.OPTION_SIZE[0]
            + (len(options) - 1) * self.OPTION_GAP
        )

        start_x = self.CENTER_X - total_width // 2

        for index, option_id in enumerate(options):
            x = start_x + index * (
                self.OPTION_SIZE[0] + self.OPTION_GAP
            )

            rect = pygame.Rect(
                x,
                self.TOP_Y,
                *self.OPTION_SIZE,
            )

            sprite_path = get_option_sprite(
                stage,
                option_id,
            )

            image = assets.get_scaled_image(
                sprite_path,
                self.OPTION_SIZE,
            )

            button = Button(
                rect,
                partial(on_select, option_id),
                image=image,
                )

            self._buttons.append(button)

    @property
    def stage(self) -> PreparationStage:
        """Return the stage represented by this panel."""
        return self._stage

    @property
    def buttons(self) -> tuple[Button, ...]:
        """Expose the buttons without allowing list mutation."""
        return tuple(self._buttons)

    def handle_event(self, event: pygame.event.Event) -> bool:
        """Pass input to the first activated option button."""
        for button in self._buttons:
            if button.handle_event(event):
                return True

        return False

    def draw(self, surface: pygame.Surface) -> None:
        """Render every selection button."""
        for button in self._buttons:
            button.draw(surface)
