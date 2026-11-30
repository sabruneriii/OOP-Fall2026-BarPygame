
"""Graphical leaderboard screen for saved high scores."""

from collections.abc import Callable

import pygame

from bartending_game import config
from bartending_game.application.states.base import GameState
from bartending_game.models.high_score import ScoreEntry
from bartending_game.persistence.high_scores import HighScoreStore
from bartending_game.presentation.assets import AssetManager
from bartending_game.presentation.buttons import Button


class HighScoresState(GameState):
    """Display the ten highest locally recorded game scores."""

    BACKGROUND_PATH = "images/backgrounds/background_2.jpg"
    BACK_RECT = pygame.Rect(540, 620, 200, 60)

    TITLE_COLOR = (255, 255, 255)
    TEXT_COLOR = (245, 245, 245)
    ACCENT_COLOR = (255, 220, 130)

    def __init__(
        self,
        assets: AssetManager,
        store: HighScoreStore,
        on_back: Callable[[], None],
        on_ui_click: Callable[[], None] | None = None,
    ) -> None:
        """Load the leaderboard and prepare its navigation button."""
        self._on_back = on_back
        self._on_ui_click = on_ui_click

        self._background = assets.get_scaled_image(
            self.BACKGROUND_PATH,
            config.WINDOW_SIZE,
        )

        self._back_button = Button(
            self.BACK_RECT,
            on_back,
            label="Back",
        )

        self._entries: list[ScoreEntry] = []
        self._load_error = False

        try:
            self._entries = store.load()
        except ValueError:
            self._load_error = True

    def handle_event(self, event: pygame.event.Event) -> None:
        """Handle Back button clicks and Escape navigation."""
        if (
            event.type == pygame.KEYDOWN
            and event.key == pygame.K_ESCAPE
        ):
            self._on_back()
            return

        if self._back_button.handle_event(event):
            if self._on_ui_click is not None:
                self._on_ui_click()

    def update(self, dt: float) -> None:
        """No frame-based leaderboard updates are required."""
        pass

    def render(self, surface: pygame.Surface) -> None:
        """Render the leaderboard and its navigation controls."""
        surface.blit(self._background, (0, 0))

        self._draw_text(
            surface,
            "HIGH SCORES",
            76,
            (config.WINDOW_WIDTH // 2, 75),
            self.ACCENT_COLOR,
        )

        if self._load_error:
            self._render_error(surface)
        elif not self._entries:
            self._render_empty(surface)
        else:
            self._render_scores(surface)

        self._back_button.draw(surface)

    @staticmethod
    def _draw_text(
        surface: pygame.Surface,
        text: str,
        size: int,
        center: tuple[int, int],
        color: tuple[int, int, int],
    ) -> None:
        """Draw horizontally centered text at the given position."""
        font = pygame.font.Font(None, size)
        rendered = font.render(text, True, color)
        surface.blit(rendered, rendered.get_rect(center=center))

    def _render_empty(self, surface: pygame.Surface) -> None:
        """Explain that no completed game scores exist yet."""
        self._draw_text(
            surface,
            "No high scores yet!",
            48,
            (640, 310),
            self.TEXT_COLOR,
        )
        self._draw_text(
            surface,
            "Finish a game to earn your place.",
            32,
            (640, 365),
            self.TEXT_COLOR,
        )

    def _render_error(self, surface: pygame.Surface) -> None:
        """Show an error without altering an invalid save file."""
        self._draw_text(
            surface,
            "Unable to load high scores.",
            44,
            (640, 310),
            self.TEXT_COLOR,
        )
        self._draw_text(
            surface,
            "Please check the saved leaderboard file.",
            30,
            (640, 365),
            self.TEXT_COLOR,
        )

    def _render_scores(self, surface: pygame.Surface) -> None:
        """Draw leaderboard headers and each saved score."""
        headers = (
            ("RANK", 285),
            ("PLAYER", 600),
            ("SCORE", 1000),
        )

        for label, x_position in headers:
            self._draw_text(
                surface,
                label,
                34,
                (x_position, 150),
                self.ACCENT_COLOR,
            )

        for rank, entry in enumerate(self._entries, start=1):
            y_position = 195 + (rank - 1) * 39

            values = (
                (str(rank), 285),
                (entry.name, 600),
                (f"{entry.score:,}", 1000),
            )

            for value, x_position in values:
                self._draw_text(
                    surface,
                    value,
                    30,
                    (x_position, y_position),
                    self.TEXT_COLOR,
                )
