
"""Integration tests for Settings navigation in GameApp."""

import pygame
import pytest

from bartending_game.application.app import GameApp
from bartending_game.application.states.main_menu import MainMenuState
from bartending_game.application.states.settings import SettingsState


@pytest.fixture
def app() -> GameApp:
    """Create and clean up an application instance."""
    application = GameApp()

    yield application

    pygame.quit()


def click(rect: pygame.Rect) -> pygame.event.Event:
    """Create a left-click event centered on a rectangle."""
    return pygame.event.Event(
        pygame.MOUSEBUTTONDOWN,
        {"button": 1, "pos": rect.center},
    )


def press_escape() -> pygame.event.Event:
    """Create an Escape key event."""
    return pygame.event.Event(
        pygame.KEYDOWN,
        {"key": pygame.K_ESCAPE},
    )


def test_settings_button_opens_settings(app: GameApp) -> None:
    """The Main Menu Settings button changes the active state."""
    assert isinstance(app.current_state, MainMenuState)

    app.handle_event(click(MainMenuState.SETTINGS_RECT))

    assert isinstance(app.current_state, SettingsState)
    assert app.running is True


def test_settings_back_returns_to_menu(app: GameApp) -> None:
    """The Back button returns the player to the main menu."""
    app.open_settings()

    app.handle_event(click(SettingsState.BACK_RECT))

    assert isinstance(app.current_state, MainMenuState)
    assert app.running is True


def test_settings_escape_returns_to_menu(app: GameApp) -> None:
    """Escape leaves Settings without closing the application."""
    app.open_settings()

    app.handle_event(press_escape())

    assert isinstance(app.current_state, MainMenuState)
    assert app.running is True


def test_settings_persist_after_navigation(app: GameApp) -> None:
    """Settings retain their values after leaving and reopening."""
    original_settings = app.settings

    app.open_settings()

    music_rect = SettingsState.MUSIC_RECT
    app.handle_event(
        pygame.event.Event(
            pygame.MOUSEBUTTONDOWN,
            {
                "button": 1,
                "pos": (
                    music_rect.left,
                    music_rect.centery,
                ),
            },
        )
    )

    assert app.settings.music_volume == 0.0

    app.handle_event(press_escape())

    assert isinstance(app.current_state, MainMenuState)

    app.handle_event(click(MainMenuState.SETTINGS_RECT))

    assert isinstance(app.current_state, SettingsState)
    assert app.settings is original_settings
    assert app.settings.music_volume == 0.0

    assert app.current_state._sliders[0].value == 0.0
