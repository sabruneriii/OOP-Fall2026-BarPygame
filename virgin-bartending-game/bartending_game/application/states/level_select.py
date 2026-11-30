
"""Level selection screen for the bartending game."""

from collections.abc import Callable

import pygame

from bartending_game import config
from bartending_game.application.states.base import GameState
from bartending_game.presentation.assets import AssetManager
from bartending_game.presentation.buttons import Button


class LevelSelectState(GameState):
    """Display available levels and handle level selection."""

    BACKGROUND_PATH = "images/backgrounds/background_2.jpg"

    TITLE_COLOR = (255, 255, 255)

    # Buttons centered within the 1280 x 720 window.
    LEVEL_ONE_RECT = pygame.Rect(480, 280, 320, 80)
    BACK_RECT = pygame.Rect(480, 400, 320, 70)

    def __init__(
        self,
        assets: AssetManager,
        on_level_one: Callable[[], None],
        on_back: Callable[[], None],
        on_ui_click: Callable[[], None] | None = None,
    ) -> None:
        """Prepare the level selector and navigation callbacks."""
        self._on_back = on_back
        self._on_ui_click = on_ui_click

        self._background = assets.get_scaled_image(
            self.BACKGROUND_PATH,
            config.WINDOW_SIZE,
        )

        self._buttons = [
            Button(
                self.LEVEL_ONE_RECT,
                on_level_one,
                label="Level 1",
            ),
            Button(
                self.BACK_RECT,
                on_back,
                label="Back",
            ),
        ]

    def handle_event(self, event: pygame.event.Event) -> None:
        """Handle keyboard and mouse input."""
        if (
            event.type == pygame.KEYDOWN
            and event.key == pygame.K_ESCAPE
        ):
            if self._on_ui_click is not None:
                self._on_ui_click()

            self._on_back()
            return

        for button in self._buttons:
            if button.handle_event(event):
                if self._on_ui_click is not None:
                    self._on_ui_click()
                break

    def update(self, dt: float) -> None:
        """Keep the screen idle until animations are added."""
        pass

    def render(self, surface: pygame.Surface) -> None:
        """Draw the background, title, and level buttons."""
        surface.blit(self._background, (0, 0))

        font = pygame.font.Font(None, 72)
        title = font.render(
            "Select Level",
            True,
            self.TITLE_COLOR,
        )

        title_rect = title.get_rect(
            center=(config.WINDOW_WIDTH // 2, 150),
        )

        surface.blit(title, title_rect)

        for button in self._buttons:
            button.draw(surface)
