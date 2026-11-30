
"""Unit tests for the LevelSelectState class."""

from unittest.mock import Mock

import pygame
import pytest

from bartending_game import config
from bartending_game.application.states.base import GameState
from bartending_game.application.states.level_select import (
    LevelSelectState,
)


@pytest.fixture
def level_select():
    """Create a level selector with mocked dependencies."""
    pygame.font.init()

    assets = Mock()
    assets.get_scaled_image.return_value = pygame.Surface(
        config.WINDOW_SIZE
    )

    on_level_one = Mock()
    on_back = Mock()
    on_ui_click = Mock()

    state = LevelSelectState(
        assets=assets,
        on_level_one=on_level_one,
        on_back=on_back,
        on_ui_click=on_ui_click,
    )

    return state, assets, on_level_one, on_back, on_ui_click


def make_click(position, button=1):
    """Create a mouse button event at the given position."""
    return pygame.event.Event(
        pygame.MOUSEBUTTONDOWN,
        {"pos": position, "button": button},
    )


def test_level_select_inherits_game_state(level_select):
    """The level selector implements the State interface."""
    state, _, _, _, _ = level_select

    assert isinstance(state, GameState)


def test_background_is_loaded(level_select):
    """The selector loads its background through AssetManager."""
    _, assets, _, _, _ = level_select

    assets.get_scaled_image.assert_called_once_with(
        LevelSelectState.BACKGROUND_PATH,
        config.WINDOW_SIZE,
    )


def test_level_one_button(level_select):
    """Clicking Level 1 activates the level callback."""
    state, _, on_level_one, on_back, on_ui_click = level_select

    event = make_click(LevelSelectState.LEVEL_ONE_RECT.center)
    state.handle_event(event)

    on_level_one.assert_called_once_with()
    on_back.assert_not_called()
    on_ui_click.assert_called_once_with()


def test_back_button(level_select):
    """Clicking Back returns to the previous menu."""
    state, _, on_level_one, on_back, on_ui_click = level_select

    event = make_click(LevelSelectState.BACK_RECT.center)
    state.handle_event(event)

    on_back.assert_called_once_with()
    on_level_one.assert_not_called()
    on_ui_click.assert_called_once_with()


def test_escape_key(level_select):
    """Pressing Escape invokes the Back callback."""
    state, _, on_level_one, on_back, on_ui_click = level_select

    event = pygame.event.Event(
        pygame.KEYDOWN,
        {"key": pygame.K_ESCAPE},
    )

    state.handle_event(event)

    on_back.assert_called_once_with()
    on_level_one.assert_not_called()
    on_ui_click.assert_called_once_with()


def test_unrelated_key_is_ignored(level_select):
    """Other keyboard input does not trigger navigation."""
    state, _, on_level_one, on_back, on_ui_click = level_select

    event = pygame.event.Event(
        pygame.KEYDOWN,
        {"key": pygame.K_SPACE},
    )

    state.handle_event(event)

    on_level_one.assert_not_called()
    on_back.assert_not_called()
    on_ui_click.assert_not_called()


def test_click_outside_buttons(level_select):
    """Clicking outside buttons does nothing."""
    state, _, on_level_one, on_back, on_ui_click = level_select

    state.handle_event(make_click((10, 10)))

    on_level_one.assert_not_called()
    on_back.assert_not_called()
    on_ui_click.assert_not_called()


def test_right_click_is_ignored(level_select):
    """Only left-clicks may activate the buttons."""
    state, _, on_level_one, on_back, on_ui_click = level_select

    event = make_click(
        LevelSelectState.LEVEL_ONE_RECT.center,
        button=3,
    )

    state.handle_event(event)

    on_level_one.assert_not_called()
    on_back.assert_not_called()
    on_ui_click.assert_not_called()


def test_render(level_select):
    """Rendering completes without errors."""
    state, _, _, _, _ = level_select

    surface = pygame.Surface(config.WINDOW_SIZE)
    state.render(surface)


def test_update_does_not_trigger_navigation(level_select):
    """Updating the idle selector does not change screens."""
    state, _, on_level_one, on_back, on_ui_click = level_select

    state.update(0.016)

    on_level_one.assert_not_called()
    on_back.assert_not_called()
    on_ui_click.assert_not_called()


def test_optional_ui_click_callback():
    """The selector works without an audio callback."""
    assets = Mock()
    assets.get_scaled_image.return_value = pygame.Surface(
        config.WINDOW_SIZE
    )

    on_back = Mock()

    state = LevelSelectState(
        assets=assets,
        on_level_one=Mock(),
        on_back=on_back,
    )

    state.handle_event(
        make_click(LevelSelectState.BACK_RECT.center)
    )

    on_back.assert_called_once_with()
