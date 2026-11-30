
"""Abstract interface for application states."""

from abc import ABC, abstractmethod

import pygame


class GameState(ABC):
    """Define the shared interface for all game screens."""

    @abstractmethod
    def handle_event(self, event: pygame.event.Event) -> None:
        """Process an input event."""

    @abstractmethod
    def update(self, dt: float) -> None:
        """Update state behavior using elapsed seconds."""

    @abstractmethod
    def render(self, surface: pygame.Surface) -> None:
        """Draw the state onto the provided surface."""
