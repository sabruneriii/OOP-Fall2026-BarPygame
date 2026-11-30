
"""Reusable graphical buttons for the game interface."""

from collections.abc import Callable

import pygame


class Button:
    """Display a button and notify its owner when clicked."""

    BACKGROUND_COLOR = (55, 70, 85)
    TEXT_COLOR = (255, 255, 255)

    def __init__(
        self,
        rect: pygame.Rect,
        on_click: Callable[[], None],
        *,
        image: pygame.Surface | None = None,
        label: str | None = None,
    ) -> None:
        """Configure an image-based or text-based button."""
        if rect.width <= 0 or rect.height <= 0:
            raise ValueError("Button dimensions must be positive.")

        if (image is None) == (label is None):
            raise ValueError(
                "Provide exactly one of image or label."
            )

        if image is not None and image.get_size() != rect.size:
            raise ValueError(
                "Button image must match the button dimensions."
            )

        self._rect = rect.copy()
        self._on_click = on_click
        self._image = image
        self._label = label

    @property
    def rect(self) -> pygame.Rect:
        """Return a copy of the button's rectangular hitbox."""
        return self._rect.copy()

    def contains(self, position: tuple[int, int]) -> bool:
        """Determine whether a point is inside the button."""
        return self._rect.collidepoint(position)

    def handle_event(self, event: pygame.event.Event) -> bool:
        """Handle a left mouse click inside the button.

        Return True if this button activated its callback.
        """
        if event.type != pygame.MOUSEBUTTONDOWN:
            return False

        if event.button != 1:
            return False

        if not self.contains(event.pos):
            return False

        self._on_click()
        return True

    def draw(self, surface: pygame.Surface) -> None:
        """Render the image or text button onto the destination."""
        if self._image is not None:
            surface.blit(self._image, self._rect.topleft)
            return

        pygame.draw.rect(
            surface,
            self.BACKGROUND_COLOR,
            self._rect,
            border_radius=8,
        )

        font = pygame.font.Font(None, 36)
        text_surface = font.render(
            self._label or "",
            True,
            self.TEXT_COLOR,
        )
        text_rect = text_surface.get_rect(
            center=self._rect.center
        )
        surface.blit(text_surface, text_rect)
