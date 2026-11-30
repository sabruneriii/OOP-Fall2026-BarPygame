
"""Reusable horizontal slider for normalized game settings."""

import math
from collections.abc import Callable

import pygame


class Slider:
    """Display and edit a normalized value using mouse input."""

    TRACK_COLOR = (85, 95, 105)
    FILL_COLOR = (75, 180, 220)
    KNOB_COLOR = (245, 245, 245)
    TEXT_COLOR = (255, 255, 255)

    TRACK_HEIGHT = 8
    KNOB_RADIUS = 12

    def __init__(
        self,
        rect: pygame.Rect,
        label: str,
        value: float,
        on_change: Callable[[float], None],
    ) -> None:
        """Initialize the slider and its change callback."""
        if rect.width < 2 or rect.height <= 0:
            raise ValueError("Slider dimensions are invalid.")

        if not label:
            raise ValueError("Slider label cannot be empty.")

        self._rect = rect.copy()
        self._label = label
        self._on_change = on_change
        self._dragging = False
        self._value = self._validate_value(value)

    @staticmethod
    def _validate_value(value: float) -> float:
        """Validate a finite normalized value."""
        if isinstance(value, bool) or not isinstance(
            value, (int, float)
        ):
            raise TypeError("Slider value must be numeric.")

        if not math.isfinite(value):
            raise ValueError("Slider value must be finite.")

        if not 0.0 <= value <= 1.0:
            raise ValueError(
                "Slider value must be between 0.0 and 1.0."
            )

        return float(value)

    @property
    def rect(self) -> pygame.Rect:
        """Return a copy of the interactive rectangle."""
        return self._rect.copy()

    @property
    def value(self) -> float:
        """Return the current normalized value."""
        return self._value

    def set_value(self, value: float) -> None:
        """Synchronize the slider without notifying its owner."""
        self._value = self._validate_value(value)

    def _update_from_x(self, x: int) -> None:
        """Convert a mouse X coordinate into a normalized value."""
        start = self._rect.left
        end = self._rect.right - 1

        clamped_x = max(start, min(x, end))
        new_value = (clamped_x - start) / (end - start)

        if new_value != self._value:
            self._value = new_value
            self._on_change(new_value)

    def handle_event(self, event: pygame.event.Event) -> bool:
        """Process mouse input and report whether it was handled."""
        if (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and self._rect.collidepoint(event.pos)
        ):
            self._dragging = True
            self._update_from_x(event.pos[0])
            return True

        if (
            event.type == pygame.MOUSEMOTION
            and self._dragging
        ):
            self._update_from_x(event.pos[0])
            return True

        if (
            event.type == pygame.MOUSEBUTTONUP
            and event.button == 1
            and self._dragging
        ):
            self._update_from_x(event.pos[0])
            self._dragging = False
            return True

        return False

    def draw(self, surface: pygame.Surface) -> None:
        """Render the label, percentage, track, and handle."""
        font = pygame.font.Font(None, 32)

        label_image = font.render(
            self._label,
            True,
            self.TEXT_COLOR,
        )

        percent_image = font.render(
            f"{round(self._value * 100)}%",
            True,
            self.TEXT_COLOR,
        )

        surface.blit(
            label_image,
            (self._rect.left, self._rect.top - 36),
        )

        percent_rect = percent_image.get_rect(
            topright=(self._rect.right, self._rect.top - 36)
        )
        surface.blit(percent_image, percent_rect)

        track = pygame.Rect(
            self._rect.left,
            self._rect.centery - self.TRACK_HEIGHT // 2,
            self._rect.width,
            self.TRACK_HEIGHT,
        )

        pygame.draw.rect(
            surface,
            self.TRACK_COLOR,
            track,
            border_radius=4,
        )

        knob_x = self._rect.left + round(
            self._value * (self._rect.width - 1)
        )

        fill = pygame.Rect(
            track.left,
            track.top,
            knob_x - track.left + 1,
            track.height,
        )

        pygame.draw.rect(
            surface,
            self.FILL_COLOR,
            fill,
            border_radius=4,
        )

        pygame.draw.circle(
            surface,
            self.KNOB_COLOR,
            (knob_x, self._rect.centery),
            self.KNOB_RADIUS,
        )
