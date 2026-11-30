
"""Unit tests for GameApp state management."""

from bartending_game import config

from typing import Iterator
from unittest.mock import Mock, patch

import pygame
import pytest

from bartending_game.application.app import GameApp
from bartending_game.application.states.base import GameState
from bartending_game.application.states.main_menu import MainMenuState


@pytest.fixture
def app() -> Iterator[GameApp]:
    """Create a game application and clean up Pygame afterward."""
    application = GameApp()

    try:
        yield application
    finally:
        pygame.quit()


def test_game_state_is_abstract() -> None:
    """The abstract state interface cannot be instantiated."""
    with pytest.raises(TypeError):
        GameState()


def test_initial_state(app: GameApp) -> None:
    """The application starts in the main menu state."""
    assert isinstance(app.current_state, MainMenuState)


def test_change_state(app: GameApp) -> None:
    """Changing state replaces the active state."""
    new_state = Mock(spec=GameState)

    app.change_state(new_state)

    assert app.current_state is new_state


def test_handle_event_delegation(app: GameApp) -> None:
    """Ordinary input events reach the current state."""
    state = Mock(spec=GameState)
    app.change_state(state)

    event = pygame.event.Event(
        pygame.MOUSEBUTTONDOWN,
        {"button": 1, "pos": (100, 100)},
    )

    app.handle_event(event)

    state.handle_event.assert_called_once_with(event)


def test_update_delegation(app: GameApp) -> None:
    """Frame updates reach the currently active state."""
    state = Mock(spec=GameState)
    app.change_state(state)

    app.update(0.016)

    state.update.assert_called_once_with(0.016)


def test_render_delegation(app: GameApp) -> None:
    """Rendering calls the active state and flips the display."""
    state = Mock(spec=GameState)
    app.change_state(state)

    with patch("pygame.display.flip") as flip:
        app.render()

    state.render.assert_called_once_with(app.screen)
    flip.assert_called_once()


def test_quit(app: GameApp) -> None:
    """The quit method stops the main loop."""
    app.quit()

    assert app.running is False


def test_main_menu_render() -> None:
    """Verify that the main menu renders its configured background."""
    app = GameApp()

    try:
        surface = pygame.Surface(config.WINDOW_SIZE)
        app.current_state.render(surface)

        expected = app.assets.get_scaled_image(
            "images/backgrounds/background_1.jpg",
            config.WINDOW_SIZE,
        )

        assert surface.get_at((0, 0)) == expected.get_at((0, 0))
    finally:
        pygame.quit()


def test_run_delegates_frame(app: GameApp) -> None:
    """The main loop delegates one frame before quitting."""
    state = Mock(spec=GameState)
    app.change_state(state)

    quit_event = pygame.event.Event(pygame.QUIT)
    app.clock = Mock()
    app.clock.tick.return_value = 16

    with patch(
        "pygame.event.get",
        side_effect=[[], [quit_event]],
    ):
        app.run()

    state.update.assert_called_once_with(0.016)
    state.render.assert_called_once_with(app.screen)
    assert app.running is False


def test_run_uses_configured_framerate(app: GameApp) -> None:
    """Verify that the game loop uses the configured FPS."""
    quit_event = pygame.event.Event(pygame.QUIT)

    app.clock = Mock()
    app.clock.tick.return_value = 16

    with patch(
        "pygame.event.get",
        side_effect=[[], [quit_event]],
    ):
        app.run()

    app.clock.tick.assert_called_with(config.TARGET_FPS)


def test_escape_is_delegated_to_active_state(
    app: GameApp,
) -> None:
    """Escape is sent to the current state, not handled globally."""
    state = Mock(spec=GameState)
    app.change_state(state)

    escape_event = pygame.event.Event(
        pygame.KEYDOWN,
        {"key": pygame.K_ESCAPE},
    )

    app.handle_event(escape_event)

    state.handle_event.assert_called_once_with(escape_event)
    assert app.running is True


def test_window_close_is_global(
    app: GameApp,
) -> None:
    """Window-close events quit without delegating to the state."""
    state = Mock(spec=GameState)
    app.change_state(state)

    quit_event = pygame.event.Event(pygame.QUIT)
    app.handle_event(quit_event)

    assert app.running is False
    state.handle_event.assert_not_called()


def test_main_menu_escape_quits_app(
    app: GameApp,
) -> None:
    """Escape on the real main menu stops the application."""
    escape_event = pygame.event.Event(
        pygame.KEYDOWN,
        {"key": pygame.K_ESCAPE},
    )

    app.handle_event(escape_event)

    assert app.running is False


def test_main_menu_exit_button_quits_app(
    app: GameApp,
) -> None:
    """Clicking Exit stops the application."""
    event = pygame.event.Event(
        pygame.MOUSEBUTTONDOWN,
        {
            "button": 1,
            "pos": MainMenuState.EXIT_RECT.center,
        },
    )

    app.handle_event(event)

    assert app.running is False
