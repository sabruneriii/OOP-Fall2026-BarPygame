
"""Graphical audio settings screen for the bartending game."""

from collections.abc import Callable

import pygame

from bartending_game import config
from bartending_game.application.states.base import GameState
from bartending_game.models.settings import GameSettings
from bartending_game.presentation.assets import AssetManager
from bartending_game.presentation.buttons import Button
from bartending_game.presentation.sliders import Slider


class SettingsState(GameState):
    """Allow the player to adjust the game's audio settings."""

    BACKGROUND_PATH = "images/backgrounds/background_2.jpg"

    MUSIC_RECT = pygame.Rect(390, 300, 500, 40)
    SFX_RECT = pygame.Rect(390, 430, 500, 40)
    BACK_RECT = pygame.Rect(540, 585, 200, 65)

    TITLE_COLOR = (255, 255, 255)

    def __init__(
        self,
        assets: AssetManager,
        settings: GameSettings,
        on_back: Callable[[], None],
        on_audio_change: Callable[[], None] | None = None,
        on_ui_click: Callable[[], None] | None = None,
    ) -> None:
        """Initialize the screen with shared audio settings."""
        self._settings = settings
        self._on_back = on_back
        self._on_audio_change = on_audio_change
        self._on_ui_click = on_ui_click

        self._background = assets.get_scaled_image(
            self.BACKGROUND_PATH,
            config.WINDOW_SIZE,
        )

        self._sliders = [
            Slider(
                self.MUSIC_RECT,
                "Music Volume",
                settings.music_volume,
                self._set_music_volume,
            ),
            Slider(
                self.SFX_RECT,
                "Sound Effects",
                settings.sfx_volume,
                self._set_sfx_volume,
            ),
        ]

        self._back_button = Button(
            self.BACK_RECT,
            on_back,
            label="Back",
        )

    def _set_music_volume(self, value: float) -> None:
        """Update music volume and synchronize the mixer."""
        self._settings.music_volume = value

        if self._on_audio_change is not None:
            self._on_audio_change()

    def _set_sfx_volume(self, value: float) -> None:
        """Update effects volume and synchronize the mixer."""
        self._settings.sfx_volume = value

        if self._on_audio_change is not None:
            self._on_audio_change()

    def handle_event(self, event: pygame.event.Event) -> None:
        """Handle Escape, the Back button, and slider input."""
        if (
            event.type == pygame.KEYDOWN
            and event.key == pygame.K_ESCAPE
        ):
            self._on_back()
            return

        if self._back_button.handle_event(event):
            if self._on_ui_click is not None:
                self._on_ui_click()
            return

        for slider in self._sliders:
            if slider.handle_event(event):
                break

    def update(self, dt: float) -> None:
        """Keep the settings screen static between input events."""
        pass

    def render(self, surface: pygame.Surface) -> None:
        """Draw the background, heading, sliders, and Back button."""
        surface.blit(self._background, (0, 0))

        self._draw_title(surface)

        for slider in self._sliders:
            slider.draw(surface)

        self._back_button.draw(surface)

    def _draw_title(self, surface: pygame.Surface) -> None:
        """Render the Settings title near the top of the screen."""
        font = pygame.font.Font(None, 80)
        title = font.render(
            "Settings",
            True,
            self.TITLE_COLOR,
        )

        title_rect = title.get_rect(
            center=(config.WINDOW_WIDTH // 2, 110)
        )

        surface.blit(title, title_rect)
