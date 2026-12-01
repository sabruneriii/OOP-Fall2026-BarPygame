
"""Player-name entry for submitting a completed level score."""

from collections.abc import Callable

import pygame

from bartending_game import config
from bartending_game.presentation.assets import AssetManager
from bartending_game.presentation.buttons import Button

from bartending_game.application.states.base import GameState
from bartending_game.models.high_score import ScoreEntry


class ScoreSubmissionState(GameState):
    """Collect a player name for a completed level score."""

    BACKGROUND_PATH = "images/backgrounds/background_2.jpg"

    NAME_RECT = pygame.Rect(390, 330, 500, 70)
    SAVE_RECT = pygame.Rect(390, 490, 220, 65)
    SKIP_RECT = pygame.Rect(670, 490, 220, 65)

    TEXT_COLOR = (255, 255, 255)
    ACCENT_COLOR = (255, 220, 130)
    FIELD_COLOR = (30, 40, 55)

    def __init__(
        self,
        score: int,
        on_submit: Callable[[str, int], None],
        on_skip: Callable[[], None],
        assets: AssetManager | None = None,
    ) -> None:
        """Initialize score entry and graphical controls."""
        if isinstance(score, bool) or not isinstance(score, int):
            raise TypeError("Score must be an integer.")

        if score < 0:
            raise ValueError("Score cannot be negative.")

        self._score = score
        self._name = ""
        self._on_submit = on_submit
        self._on_skip = on_skip
        self._finished = False
        self._error_message: str | None = None

        self._background = (
            assets.get_scaled_image(
                self.BACKGROUND_PATH,
                config.WINDOW_SIZE,
            )
            if assets is not None
            else None
        )

        self._save_button = Button(
            self.SAVE_RECT,
            self.submit,
            label="Save Score",
        )

        self._skip_button = Button(
            self.SKIP_RECT,
            self.skip,
            label="Skip",
        )

    @property
    def score(self) -> int:
        """Return the completed level's score."""
        return self._score

    @property
    def name(self) -> str:
        """Return the currently entered player name."""
        return self._name

    def submit(self) -> None:
        """Submit a valid player name and completed score once."""
        if self._finished:
            return

        normalized_name = self._name.strip()

        if not normalized_name:
            return

        self._finished = True
        self._on_submit(normalized_name, self._score)

    def show_save_error(self, message: str) -> None:
        """Display a save error and allow the player to retry."""
        self._error_message = message
        self._finished = False

    def skip(self) -> None:
        """Skip saving the score at most once."""
        if self._finished:
            return

        self._finished = True
        self._on_skip()

    def handle_event(self, event: pygame.event.Event) -> None:
        """Delegate input to the appropriate event handler."""
        if self._finished:
            return

        if event.type == pygame.MOUSEBUTTONDOWN:
            self._handle_mouse_event(event)
        elif event.type == pygame.KEYDOWN:
            self._handle_keyboard_event(event)

    def _handle_mouse_event(self, event: pygame.event.Event) -> None:
        """Handle Save Score and Skip button clicks."""
        if self._save_button.handle_event(event):
            return

        self._skip_button.handle_event(event)

    def _handle_keyboard_event(self, event: pygame.event.Event) -> None:
        """Handle keyboard commands and name entry."""
        if event.key == pygame.K_ESCAPE:
            self.skip()
            return

        if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            self.submit()
            return

        if event.key == pygame.K_BACKSPACE:
            self._name = self._name[:-1]
            return

        self._append_character(getattr(event, "unicode", ""))

    def _append_character(self, character: object) -> None:
        """Append printable input without exceeding the name limit."""
        if not isinstance(character, str):
            return

        if not character or not character.isprintable():
            return

        remaining = ScoreEntry.MAX_NAME_LENGTH - len(self._name)

        if remaining > 0:
            self._name += character[:remaining]

    def update(self, dt: float) -> None:
        """Name entry requires no continuous updates."""
        pass

    def render(self, surface: pygame.Surface) -> None:
        """Draw the score submission screen."""
        if self._background is not None:
            surface.blit(self._background, (0, 0))
        else:
            surface.fill(self.FIELD_COLOR)

        self._draw_text(
            surface,
            "LEVEL COMPLETE!",
            76,
            (640, 100),
            self.ACCENT_COLOR,
        )

        self._draw_text(
            surface,
            f"Final Score: {self._score:,}",
            54,
            (640, 205),
            self.TEXT_COLOR,
        )

        self._draw_text(
            surface,
            "Enter Your Name",
            38,
            (640, 290),
            self.TEXT_COLOR,
        )

        pygame.draw.rect(
            surface,
            self.FIELD_COLOR,
            self.NAME_RECT,
            border_radius=8,
        )

        pygame.draw.rect(
            surface,
            self.ACCENT_COLOR,
            self.NAME_RECT,
            width=2,
            border_radius=8,
        )

        displayed_name = self._name or "Player Name"

        self._draw_text(
            surface,
            displayed_name,
            38,
            self.NAME_RECT.center,
            self.TEXT_COLOR,
        )

        self._draw_text(
            surface,
            f"{len(self._name)}/{ScoreEntry.MAX_NAME_LENGTH}",
            26,
            (640, 425),
            self.TEXT_COLOR,
        )

        if self._error_message is not None:
            self._draw_text(
                surface,
                self._error_message,
                26,
                (640, 455),
                self.TEXT_COLOR,
            )

        self._save_button.draw(surface)
        self._skip_button.draw(surface)

    @staticmethod
    def _draw_text(
        surface: pygame.Surface,
        message: str,
        size: int,
        center: tuple[int, int],
        color: tuple[int, int, int],
    ) -> None:
        """Render horizontally centered text."""
        font = pygame.font.Font(None, size)
        text_surface = font.render(message, True, color)
        surface.blit(
            text_surface,
            text_surface.get_rect(center=center),
        )
