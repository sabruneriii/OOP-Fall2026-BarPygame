
"""Integration tests for GameApp level selection and gameplay."""

from unittest.mock import Mock, call

import pygame
import pytest

from bartending_game.application.states.score_submission import (
    ScoreSubmissionState,
)
from bartending_game import config
from bartending_game.application.app import GameApp
from bartending_game.application.states.gameplay import GameplayState
from bartending_game.application.states.level_select import (
    LevelSelectState,
)
from bartending_game.application.states.main_menu import MainMenuState
from bartending_game.gameplay.session import SessionStatus


@pytest.fixture
def app():
    """Create an app with shared mocked presentation services."""
    game = GameApp.__new__(GameApp)

    game.assets = Mock()
    game.assets.get_scaled_image.side_effect = (
        lambda path, size: pygame.Surface(size)
    )

    game.audio = Mock()
    game.current_state = game._create_main_menu()

    return game


def make_click(position):
    """Create a left-click event at the given position."""
    return pygame.event.Event(
        pygame.MOUSEBUTTONDOWN,
        {"button": 1, "pos": position},
    )


def click_gameplay_option(app, option_id):
    """Click the sprite representing an available gameplay option."""
    state = app.current_state
    panel = state._selection_panel

    assert panel is not None
    assert state.preparation is not None

    options = state.preparation.current_minigame.available_options()
    index = options.index(option_id)

    app.handle_event(
        make_click(panel.buttons[index].rect.center)
    )


def make_escape():
    """Create an Escape key event."""
    return pygame.event.Event(
        pygame.KEYDOWN,
        {"key": pygame.K_ESCAPE},
    )


def test_play_opens_level_select(app):
    """Play transitions from the menu to level selection."""
    assert isinstance(app.current_state, MainMenuState)

    app.handle_event(make_click(MainMenuState.PLAY_RECT.center))

    assert isinstance(app.current_state, LevelSelectState)


def test_open_level_select_directly(app):
    """GameApp can construct and activate the selector."""
    app.open_level_select()

    assert isinstance(app.current_state, LevelSelectState)
    app.assets.get_scaled_image.assert_any_call(
        LevelSelectState.BACKGROUND_PATH,
        config.WINDOW_SIZE,
    )


def test_back_button_returns_to_main_menu(app):
    """Back returns from level selection to the main menu."""
    app.open_level_select()

    app.handle_event(
        make_click(LevelSelectState.BACK_RECT.center)
    )

    assert isinstance(app.current_state, MainMenuState)


def test_escape_returns_to_main_menu(app):
    """Escape returns from the selector to the main menu."""
    app.open_level_select()

    app.handle_event(make_escape())

    assert isinstance(app.current_state, MainMenuState)


def test_level_one_opens_gameplay(app):
    """Selecting Level 1 activates the gameplay state."""
    app.open_level_select()

    app.handle_event(
        make_click(LevelSelectState.LEVEL_ONE_RECT.center)
    )

    assert isinstance(app.current_state, GameplayState)


def test_open_gameplay_directly(app):
    """GameApp can construct and activate Level 1 gameplay."""
    app.open_gameplay()

    assert isinstance(app.current_state, GameplayState)
    assert app.current_state.session.level.level_id == "level_1"


def test_gameplay_starts_with_first_order(app):
    """Level 1 starts with the configured first customer and drink."""
    app.open_gameplay()

    session = app.current_state.session

    assert session.status is SessionStatus.ACTIVE
    assert session.completed_orders == 0
    assert session.current_customer.customer_id == "customer_1"
    assert session.current_drink.drink_id == "drink_1"


def test_gameplay_timer_starts_at_180_seconds(app):
    """The configured Level 1 time limit initializes correctly."""
    app.open_gameplay()

    assert app.current_state.session.remaining_time == 180.0


def test_gameplay_back_returns_to_level_select(app):
    """Back from gameplay returns to the level selector."""
    app.open_gameplay()

    app.handle_event(
        make_click(GameplayState.BACK_RECT.center)
    )

    assert isinstance(app.current_state, LevelSelectState)


def test_gameplay_escape_returns_to_level_select(app):
    """Escape from gameplay returns to level selection."""
    app.open_gameplay()

    app.handle_event(make_escape())

    assert isinstance(app.current_state, LevelSelectState)


def test_restarting_level_creates_fresh_session(app):
    """Reopening Level 1 resets timer and preparation progress."""
    app.open_gameplay()

    first_session = app.current_state.session

    # Simulate time passing during the first attempt.
    app.update(45.0)

    # Complete the first customer's drink using actual sprite clicks.
    click_gameplay_option(app, "stemmed")
    click_gameplay_option(app, "red")
    click_gameplay_option(app, "orange_peel")

    assert first_session.completed_orders == 1
    assert first_session.remaining_time == 135.0

    # Return to level selection and start a fresh session.
    app.open_level_select()
    app.open_gameplay()

    new_session = app.current_state.session

    assert new_session is not first_session
    assert new_session.completed_orders == 0
    assert new_session.remaining_time == 180.0
    assert new_session.status is SessionStatus.ACTIVE

    # The new session must also start at glass selection.
    preparation = app.current_state.preparation

    assert preparation is not None
    assert preparation.drink.drink_id == "drink_1"
    assert preparation.mistakes == 0
    assert preparation.current_minigame is not None

    panel = app.current_state._selection_panel

    assert panel is not None
    assert len(panel.buttons) == 2


def test_app_update_advances_gameplay_timer(app):
    """Application updates reach the active gameplay session."""
    app.open_gameplay()

    app.update(12.5)

    assert app.current_state.session.remaining_time == 167.5


def test_gameplay_selections_advance_order(app):
    """Completing three selection stages advances the customer."""
    app.open_gameplay()

    click_gameplay_option(app, "stemmed")
    click_gameplay_option(app, "red")
    click_gameplay_option(app, "orange_peel")

    session = app.current_state.session

    assert session.completed_orders == 1
    assert session.current_customer.customer_id == "customer_2"
    assert session.current_drink.drink_id == "drink_2"


def test_gameplay_can_complete_all_orders(app):
    """Completing all orders opens score submission."""
    app.open_gameplay()

    recipes = (
        ("stemmed", "red", "orange_peel"),
        ("martini", "blue", "orange_peel"),
        ("martini", "yellow", "cherry_slice"),
    )

    for recipe in recipes:
        for option_id in recipe:
            click_gameplay_option(app, option_id)

    assert isinstance(app.current_state, ScoreSubmissionState)
    assert app.current_state.score == 3900


def test_gameplay_can_time_out(app):
    """The session expires when its configured time elapses."""
    app.open_gameplay()

    app.update(180.0)

    session = app.current_state.session

    assert session.status is SessionStatus.TIMED_OUT
    assert session.remaining_time == 0.0


def test_play_button_plays_ui_sound(app):
    """Opening the selector from Play triggers the UI click."""
    app.handle_event(
        make_click(MainMenuState.PLAY_RECT.center)
    )

    app.audio.play_sound.assert_called_once_with("ui_click")


def test_back_button_plays_ui_sound(app):
    """Clicking Back in the selector triggers the UI sound."""
    app.open_level_select()

    app.handle_event(
        make_click(LevelSelectState.BACK_RECT.center)
    )

    app.audio.play_sound.assert_called_once_with("ui_click")


def test_level_one_button_plays_ui_sound(app):
    """Opening Level 1 triggers one UI click sound."""
    app.open_level_select()

    app.handle_event(
        make_click(LevelSelectState.LEVEL_ONE_RECT.center)
    )

    assert app.audio.play_sound.call_args_list == [
        call("glass_bottle"),
        call("ui_click"),
    ]


def test_gameplay_back_button_plays_ui_sound(app):
    """Leaving gameplay through Back plays one UI sound."""
    app.open_gameplay()

    app.audio.play_sound.reset_mock()

    app.handle_event(
        make_click(GameplayState.BACK_RECT.center)
    )

    app.audio.play_sound.assert_called_once_with("ui_click")


def test_gameplay_escape_plays_ui_sound(app):
    """Gameplay Escape follows its current sound callback policy."""
    app.open_gameplay()

    app.audio.play_sound.reset_mock()

    app.handle_event(make_escape())

    app.audio.play_sound.assert_called_once_with("ui_click")


def test_gameplay_order_completion_plays_correct_sound(app):
    """Successful sprite selections use gameplay audio, not menu audio."""
    app.open_gameplay()

    app.audio.play_sound.reset_mock()

    click_gameplay_option(app, "stemmed")
    click_gameplay_option(app, "red")
    click_gameplay_option(app, "orange_peel")

    assert app.audio.play_sound.call_args_list == [
        call("drink_correct"),
        call("pouring"),
        call("drink_correct"),
        call("fruit_peeling"),
        call("drink_correct"),
        call("glass_bottle"),
    ]
