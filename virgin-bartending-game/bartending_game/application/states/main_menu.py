
"""Graphical main menu state for the bartending game."""

from collections.abc import Callable

import pygame

from bartending_game import config
from bartending_game.application.states.base import GameState
from bartending_game.presentation.assets import AssetManager
from bartending_game.presentation.buttons import Button


class MainMenuState(GameState):
    """Render the main menu using shared presentation components."""

    BACKGROUND_PATH = "images/backgrounds/background_1.jpg"
    UI_PATH = "images/sprites/ui"

    # Main menu buttons centered within the 1280 x 720 window.
    PLAY_RECT = pygame.Rect(480, 235, 320, 110)
    SCORES_RECT = pygame.Rect(480, 365, 320, 75)

    SETTINGS_RECT = pygame.Rect(515, 480, 110, 110)
    EXIT_RECT = pygame.Rect(655, 480, 110, 110)

    TITLE_COLOR = (255, 255, 255)

    def __init__(
        self,
        assets: AssetManager,
        on_play: Callable[[], None],
        on_settings: Callable[[], None],
        on_high_scores: Callable[[], None],
        on_exit: Callable[[], None],
        on_ui_click: Callable[[], None] | None = None,
    ) -> None:
        """Prepare the menu artwork and navigation callbacks."""
        self._assets = assets
        self._on_exit = on_exit
        self._on_ui_click = on_ui_click
        self._background = assets.get_scaled_image(
            self.BACKGROUND_PATH,
            config.WINDOW_SIZE,
        )

        self._buttons = [
            self._image_button(
                self.PLAY_RECT,
                "play_button.png",
                on_play,
            ),
            Button(
                self.SCORES_RECT,
                on_high_scores,
                label="High Scores",
            ),
            self._image_button(
                self.SETTINGS_RECT,
                "settings_button.png",
                on_settings,
            ),
            self._image_button(
                self.EXIT_RECT,
                "exit_button.png",
                on_exit,
            ),
        ]

    def _image_button(
        self,
        rect: pygame.Rect,
        filename: str,
        callback: Callable[[], None],
    ) -> Button:
        """Create an image button with a correctly scaled sprite."""
        image = self._assets.get_scaled_image(
            f"{self.UI_PATH}/{filename}",
            rect.size,
        )

        return Button(rect, callback, image=image)

    def handle_event(self, event: pygame.event.Event) -> None:
        """Handle menu keyboard and mouse input."""
        if (
            event.type == pygame.KEYDOWN
            and event.key == pygame.K_ESCAPE
        ):
            self._on_exit()
            return

        for button in self._buttons:
            if button.handle_event(event):
                if self._on_ui_click is not None:
                    self._on_ui_click()
                break

    def update(self, dt: float) -> None:
        """Keep the menu idle until animations are introduced."""
        pass

    def render(self, surface: pygame.Surface) -> None:
        """Draw the menu background, title, and buttons."""
        surface.blit(self._background, (0, 0))

        self._draw_title(surface)

        for button in self._buttons:
            button.draw(surface)

    def _draw_title(self, surface: pygame.Surface) -> None:
        """Draw the game title centered near the top of the menu."""
        font = pygame.font.Font(None, 72)

        title = font.render(
            config.GAME_TITLE,
            True,
            self.TITLE_COLOR,
        )

        title_rect = title.get_rect(
            center=(config.WINDOW_WIDTH // 2, 110)
        )

        surface.blit(title, title_rect)
