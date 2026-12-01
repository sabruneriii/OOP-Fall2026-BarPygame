
"""Unit tests for the graphical gameplay state."""

from unittest.mock import Mock, PropertyMock, call, patch

import pygame
import pytest

from bartending_game.scoring.strategy import ScoringStrategy
from bartending_game.gameplay.preparation import PreparationStage

from bartending_game import config
from bartending_game.application.states.base import GameState
from bartending_game.application.states.gameplay import GameplayState
from bartending_game.gameplay.session import (
    GameSession,
    SessionStatus,
)
from bartending_game.models.catalog import get_customer
from bartending_game.persistence.levels import LevelLoader
from bartending_game.presentation.assets import AssetManager


@pytest.fixture
def pygame_ready():
    """Initialize the Pygame services needed by rendering tests."""
    pygame.init()
    pygame.display.set_mode(config.WINDOW_SIZE)

    yield

    pygame.display.quit()
    pygame.font.quit()


@pytest.fixture
def assets(pygame_ready):
    """Provide a mock asset manager returning drawable surfaces."""
    manager = Mock(spec=AssetManager)

    def make_surface(path, size):
        return pygame.Surface(size, pygame.SRCALPHA)

    manager.get_scaled_image.side_effect = make_surface
    return manager


@pytest.fixture
def session():
    """Load Level 1 into a fresh gameplay session."""
    level = LevelLoader().load("level_1")
    return GameSession(level)


@pytest.fixture
def callbacks():
    """Track navigation and user-interface sound requests."""
    return {
        "back": Mock(),
        "click": Mock(),
    }


@pytest.fixture
def state(assets, session, callbacks):
    """Construct the gameplay state with test dependencies."""
    return GameplayState(
        assets=assets,
        session=session,
        on_back=callbacks["back"],
        on_ui_click=callbacks["click"],
    )


@pytest.fixture
def surface(pygame_ready):
    """Create a surface suitable for screen rendering."""
    return pygame.Surface(config.WINDOW_SIZE)


def left_click(position):
    """Create a left-click event at the given position."""
    return pygame.event.Event(
        pygame.MOUSEBUTTONDOWN,
        button=1,
        pos=position,
    )


def test_gameplay_state_inherits_game_state(state):
    """GameplayState participates in the State architecture."""
    assert isinstance(state, GameState)


def test_gameplay_state_exposes_session(state, session):
    """The screen references the supplied gameplay session."""
    assert state.session is session


def test_invalid_session_rejected(assets, callbacks):
    """The gameplay screen requires a valid GameSession."""
    with pytest.raises(TypeError):
        GameplayState(
            assets=assets,
            session=None,
            on_back=callbacks["back"],
        )


def test_background_loaded(assets, state):
    """Initialization requests the correct background asset."""
    assets.get_scaled_image.assert_any_call(
        GameplayState.BACKGROUND_PATH,
        config.WINDOW_SIZE,
    )


def test_first_customer_sprite_loaded(assets, state):
    """The first customer's full-body sprite is loaded."""
    customer = get_customer("customer_1")

    assets.get_scaled_image.assert_any_call(
        customer.full_body_sprite,
        GameplayState.CUSTOMER_SIZE,
    )


def test_customer_sprite_not_reloaded_unnecessarily(assets, state):
    """Repeated refreshes reuse the already-loaded sprite."""
    previous_calls = assets.get_scaled_image.call_count

    state._refresh_customer_sprite()

    assert assets.get_scaled_image.call_count == previous_calls


def test_state_starts_with_first_order(state):
    """The first customer and drink are initially active."""
    assert state.session.current_customer.customer_id == "customer_1"
    assert state.session.current_drink.drink_id == "drink_1"
    assert state.session.completed_orders == 0


def test_update_decreases_timer(state):
    """The graphical state's update advances the session timer."""
    state.update(15.0)

    assert state.session.remaining_time == 165.0


def test_update_supports_fractional_seconds(state):
    """The screen passes fractional frame times to GameSession."""
    state.update(0.25)

    assert state.session.remaining_time == 179.75


def test_zero_delta_preserves_timer(state):
    """An update with zero elapsed time leaves the timer unchanged."""
    state.update(0.0)

    assert state.session.remaining_time == 180.0


def test_first_order_completion(state):
    """The development control advances to the second order."""
    state._complete_order()

    assert state.session.completed_orders == 1
    assert state.session.current_customer.customer_id == "customer_2"
    assert state.session.current_drink.drink_id == "drink_2"


def test_customer_sprite_changes_after_completion(assets, state):
    """Advancing orders requests the next customer's sprite."""
    state._complete_order()

    customer = get_customer("customer_2")

    assets.get_scaled_image.assert_any_call(
        customer.full_body_sprite,
        GameplayState.CUSTOMER_SIZE,
    )


def test_all_orders_complete_session(state):
    """Completing all three orders ends the level."""
    for _ in range(3):
        state._complete_order()

    assert state.session.completed_orders == 3
    assert state.session.status is SessionStatus.COMPLETED
    assert state.session.current_customer is None


def test_completion_clears_customer_sprite(state):
    """No customer sprite remains active after completion."""
    for _ in range(3):
        state._complete_order()

    assert state._customer_sprite is None
    assert state._loaded_customer_id is None


def test_cannot_complete_after_completion(state):
    """The development action is ignored after finishing."""
    for _ in range(3):
        state._complete_order()

    state._complete_order()

    assert state.session.completed_orders == 3


def test_timeout_updates_screen_state(state):
    """Time expiration ends the active gameplay session."""
    state.update(180.0)

    assert state.session.status is SessionStatus.TIMED_OUT
    assert state.session.remaining_time == 0.0
    assert state._customer_sprite is None


def test_cannot_complete_after_timeout(state):
    """The temporary completion action is ignored after timeout."""
    state.update(180.0)

    state._complete_order()

    assert state.session.completed_orders == 0


def test_escape_returns_to_previous_screen(state, callbacks):
    """Escape activates the supplied navigation callback."""
    event = pygame.event.Event(
        pygame.KEYDOWN,
        key=pygame.K_ESCAPE,
    )

    state.handle_event(event)

    callbacks["back"].assert_called_once_with()
    callbacks["click"].assert_called_once_with()


def test_unrelated_key_is_ignored(state, callbacks):
    """Unrelated keyboard input does not change screens."""
    event = pygame.event.Event(
        pygame.KEYDOWN,
        key=pygame.K_a,
    )

    state.handle_event(event)

    callbacks["back"].assert_not_called()
    callbacks["click"].assert_not_called()


def test_back_button_click(state, callbacks):
    """Clicking Back requests navigation and a UI sound."""
    state.handle_event(
        left_click(GameplayState.BACK_RECT.center)
    )

    callbacks["back"].assert_called_once_with()
    callbacks["click"].assert_called_once_with()


def test_selection_buttons_complete_order(state, callbacks):
    """Three correct sprite clicks complete the first order."""
    correct_indices = (0, 0, 2)

    for index in correct_indices:
        panel = state._selection_panel
        assert panel is not None

        state.handle_event(
            left_click(panel.buttons[index].rect.center)
        )

    assert state.session.completed_orders == 1
    assert state.preparation.stage is PreparationStage.GLASS
    callbacks["click"].assert_not_called()
    callbacks["back"].assert_not_called()


def test_click_outside_buttons_is_ignored(state, callbacks):
    """Clicking unused screen space changes nothing."""
    state.handle_event(left_click((700, 100)))

    assert state.session.completed_orders == 0
    callbacks["back"].assert_not_called()
    callbacks["click"].assert_not_called()


def test_selection_buttons_disabled_after_timeout(state, callbacks):
    """Sprite clicks cannot advance preparation after timeout."""
    panel = state._selection_panel
    assert panel is not None

    click_position = panel.buttons[0].rect.center

    state.update(180.0)
    state.handle_event(left_click(click_position))

    assert state.session.status is SessionStatus.TIMED_OUT
    assert state.session.completed_orders == 0
    assert state._selection_panel is None
    callbacks["click"].assert_not_called()


def test_render_active_session(state, surface):
    """The active gameplay screen renders without errors."""
    state.render(surface)

    assert state.session.status is SessionStatus.ACTIVE


def test_render_completed_session(state, surface):
    """The level-complete screen renders without errors."""
    for _ in range(3):
        state._complete_order()

    state.render(surface)

    assert state.session.status is SessionStatus.COMPLETED


def test_render_timed_out_session(state, surface):
    """The timeout screen renders without errors."""
    state.update(180.0)

    state.render(surface)

    assert state.session.status is SessionStatus.TIMED_OUT


def test_render_does_not_advance_timer(state, surface):
    """Rendering alone never changes elapsed game time."""
    state.render(surface)
    state.render(surface)

    assert state.session.remaining_time == 180.0


def test_navigation_without_audio_callback(assets, session):
    """The gameplay screen supports unavailable audio."""
    on_back = Mock()

    state = GameplayState(
        assets=assets,
        session=session,
        on_back=on_back,
    )

    event = pygame.event.Event(
        pygame.KEYDOWN,
        key=pygame.K_ESCAPE,
    )

    state.handle_event(event)

    on_back.assert_called_once_with()


# Integration tests for gameplay and drink preparation.


@pytest.fixture
def integrated_gameplay():
    """Create gameplay with a real Level 1 session."""
    assets = Mock()
    assets.get_scaled_image.side_effect = (
        lambda path, size: pygame.Surface(size)
    )

    session = GameSession(LevelLoader().load("level_1"))

    return GameplayState(
        assets=assets,
        session=session,
        on_back=Mock(),
        on_ui_click=Mock(),
    )


def test_gameplay_creates_initial_preparation(integrated_gameplay):
    """The first customer starts at glass selection."""
    preparation = integrated_gameplay.preparation

    assert preparation is not None
    assert preparation.drink.drink_id == "drink_1"
    assert preparation.stage is PreparationStage.GLASS
    assert preparation.mistakes == 0


def test_correct_glass_advances_preparation(integrated_gameplay):
    """Selecting the correct glass activates liquid selection."""
    result = integrated_gameplay.select_option("stemmed")

    assert result.correct is True
    assert integrated_gameplay.preparation.stage is (
        PreparationStage.LIQUID
    )
    assert integrated_gameplay.session.completed_orders == 0


def test_correct_liquid_advances_preparation(integrated_gameplay):
    """Correct liquid selection activates garnish selection."""
    integrated_gameplay.select_option("stemmed")
    result = integrated_gameplay.select_option("red")

    assert result.correct is True
    assert integrated_gameplay.preparation.stage is (
        PreparationStage.GARNISH
    )


def test_incorrect_glass_does_not_advance(integrated_gameplay):
    """An incorrect glass choice records a mistake."""
    result = integrated_gameplay.select_option("martini")

    assert result.correct is False
    assert integrated_gameplay.preparation.stage is (
        PreparationStage.GLASS
    )
    assert integrated_gameplay.preparation.mistakes == 1
    assert integrated_gameplay.session.completed_orders == 0


def test_incorrect_liquid_does_not_advance(integrated_gameplay):
    """An incorrect liquid leaves the player in the same stage."""
    integrated_gameplay.select_option("stemmed")
    result = integrated_gameplay.select_option("blue")

    assert result.correct is False
    assert integrated_gameplay.preparation.stage is (
        PreparationStage.LIQUID
    )
    assert integrated_gameplay.preparation.mistakes == 1


def test_incorrect_garnish_does_not_complete_order(
    integrated_gameplay,
):
    """An incorrect garnish cannot complete a customer order."""
    integrated_gameplay.select_option("stemmed")
    integrated_gameplay.select_option("red")
    result = integrated_gameplay.select_option("cherry")

    assert result.correct is False
    assert integrated_gameplay.preparation.stage is (
        PreparationStage.GARNISH
    )
    assert integrated_gameplay.session.completed_orders == 0


def test_complete_first_order_using_selections(integrated_gameplay):
    """Three correct selections complete the first customer."""
    integrated_gameplay.select_option("stemmed")
    integrated_gameplay.select_option("red")
    result = integrated_gameplay.select_option("orange_peel")

    assert result.correct is True
    assert integrated_gameplay.session.completed_orders == 1
    assert integrated_gameplay.session.status is SessionStatus.ACTIVE


def test_next_customer_receives_fresh_preparation(
    integrated_gameplay,
):
    """Completing one drink starts a new glass selection."""
    original = integrated_gameplay.preparation

    integrated_gameplay.select_option("stemmed")
    integrated_gameplay.select_option("red")
    integrated_gameplay.select_option("orange_peel")

    preparation = integrated_gameplay.preparation

    assert preparation is not original
    assert preparation is not None
    assert preparation.drink.drink_id == "drink_2"
    assert preparation.stage is PreparationStage.GLASS
    assert preparation.mistakes == 0


def test_next_customer_uses_own_recipe(integrated_gameplay):
    """The second customer's choices use Drink 2's recipe."""
    integrated_gameplay.select_option("stemmed")
    integrated_gameplay.select_option("red")
    integrated_gameplay.select_option("orange_peel")

    assert integrated_gameplay.select_option("martini").correct
    assert integrated_gameplay.select_option("blue").correct
    assert integrated_gameplay.select_option("orange_peel").correct

    assert integrated_gameplay.session.completed_orders == 2
    assert integrated_gameplay.preparation.drink.drink_id == "drink_3"


def test_all_orders_complete_using_selections(integrated_gameplay):
    """The player can finish all three orders through minigames."""
    recipes = (
        ("stemmed", "red", "orange_peel"),
        ("martini", "blue", "orange_peel"),
        ("martini", "yellow", "cherry_slice"),
    )

    for recipe in recipes:
        for option in recipe:
            assert integrated_gameplay.select_option(option).correct

    assert integrated_gameplay.session.completed_orders == 3
    assert integrated_gameplay.session.status is (
        SessionStatus.COMPLETED
    )
    assert integrated_gameplay.preparation is None


def test_mistakes_reset_between_customers(integrated_gameplay):
    """A new customer begins with zero preparation mistakes."""
    integrated_gameplay.select_option("martini")
    integrated_gameplay.select_option("stemmed")
    integrated_gameplay.select_option("red")
    integrated_gameplay.select_option("orange_peel")

    assert integrated_gameplay.session.completed_orders == 1
    assert integrated_gameplay.preparation.mistakes == 0


def test_invalid_option_preserves_progress(integrated_gameplay):
    """Unknown options do not advance or penalize the player."""
    with pytest.raises(ValueError, match="Unknown selection option"):
        integrated_gameplay.select_option("wine_glass")

    assert integrated_gameplay.preparation.stage is (
        PreparationStage.GLASS
    )
    assert integrated_gameplay.preparation.mistakes == 0
    assert integrated_gameplay.session.completed_orders == 0


def test_invalid_option_type_preserves_progress(
    integrated_gameplay,
):
    """Non-string input cannot change preparation progress."""
    with pytest.raises(TypeError):
        integrated_gameplay.select_option(None)

    assert integrated_gameplay.preparation.stage is (
        PreparationStage.GLASS
    )
    assert integrated_gameplay.preparation.mistakes == 0


def test_timer_continues_during_preparation(integrated_gameplay):
    """Preparing a drink does not pause the level timer."""
    initial_time = integrated_gameplay.session.remaining_time

    integrated_gameplay.select_option("stemmed")
    integrated_gameplay.update(5.0)

    assert integrated_gameplay.session.remaining_time == (
        initial_time - 5.0
    )
    assert integrated_gameplay.preparation.stage is (
        PreparationStage.LIQUID
    )


def test_cannot_select_after_timeout(integrated_gameplay):
    """Selections are rejected when time expires."""
    integrated_gameplay.update(180.0)

    assert integrated_gameplay.session.status is (
        SessionStatus.TIMED_OUT
    )

    with pytest.raises(
        RuntimeError,
        match="Cannot select options when the session is inactive",
    ):
        integrated_gameplay.select_option("stemmed")

    assert integrated_gameplay.session.completed_orders == 0


def test_cannot_select_after_session_completion(
    integrated_gameplay,
):
    """No further selections are accepted after finishing Level 1."""
    recipes = (
        ("stemmed", "red", "orange_peel"),
        ("martini", "blue", "orange_peel"),
        ("martini", "yellow", "cherry_slice"),
    )

    for recipe in recipes:
        for option in recipe:
            integrated_gameplay.select_option(option)

    with pytest.raises(
        RuntimeError,
        match="Cannot select options when the session is inactive",
    ):
        integrated_gameplay.select_option("stemmed")


def test_selection_completion_resets_next_preparation(
    integrated_gameplay,
):
    """Finishing a drink creates fresh preparation for the next customer."""
    integrated_gameplay.select_option("stemmed")
    integrated_gameplay.select_option("red")
    integrated_gameplay.select_option("orange_peel")

    preparation = integrated_gameplay.preparation

    assert integrated_gameplay.session.completed_orders == 1
    assert preparation is not None
    assert preparation.drink.drink_id == "drink_2"
    assert preparation.stage is PreparationStage.GLASS
    assert preparation.mistakes == 0

    panel = integrated_gameplay._selection_panel
    assert panel is not None
    assert panel.stage is PreparationStage.GLASS


# Gameplay selection audio tests.


@pytest.fixture
def gameplay_with_sound():
    """Create gameplay with a mock gameplay sound callback."""
    assets = Mock()
    assets.get_scaled_image.side_effect = (
        lambda path, size: pygame.Surface(size)
    )

    session = GameSession(LevelLoader().load("level_1"))
    sound_callback = Mock()

    state = GameplayState(
        assets=assets,
        session=session,
        on_back=Mock(),
        on_ui_click=Mock(),
        on_game_sound=sound_callback,
    )

    return state, sound_callback


def test_correct_selection_plays_correct_sound(gameplay_with_sound):
    """A correct selection requests the success and next-stage sounds."""
    state, sound_callback = gameplay_with_sound
    sound_callback.reset_mock()

    result = state.select_option("stemmed")

    assert result.correct is True
    assert sound_callback.call_args_list == [
        call("drink_correct"),
        call("pouring"),
    ]


def test_incorrect_selection_plays_incorrect_sound(
    gameplay_with_sound,
):
    """An incorrect choice plays only the failure sound."""
    state, sound_callback = gameplay_with_sound
    sound_callback.reset_mock()

    result = state.select_option("martini")

    assert result.correct is False
    sound_callback.assert_called_once_with("drink_incorrect")


def test_correct_sound_plays_across_all_stages(
    gameplay_with_sound,
):
    """Every successful stage requests the success sound."""
    state, sound_callback = gameplay_with_sound
    sound_callback.reset_mock()

    state.select_option("stemmed")
    state.select_option("red")
    state.select_option("orange_peel")

    assert sound_callback.call_args_list == [
        call("drink_correct"),
        call("pouring"),
        call("drink_correct"),
        call("fruit_peeling"),
        call("drink_correct"),
        call("glass_bottle"),
    ]


def test_incorrect_sound_plays_across_all_stages(
    gameplay_with_sound,
):
    """Every incorrect stage choice requests the failure sound."""
    state, sound_callback = gameplay_with_sound
    sound_callback.reset_mock()

    state.select_option("martini")
    state.select_option("stemmed")
    state.select_option("blue")
    state.select_option("red")
    state.select_option("cherry")

    assert sound_callback.call_args_list == [
        call("drink_incorrect"),
        call("drink_correct"),
        call("pouring"),
        call("drink_incorrect"),
        call("drink_correct"),
        call("fruit_peeling"),
        call("drink_incorrect"),
    ]


def test_invalid_selection_does_not_play_sound(
    gameplay_with_sound,
):
    """Invalid identifiers must not trigger audio feedback."""
    state, sound_callback = gameplay_with_sound
    sound_callback.reset_mock()

    with pytest.raises(ValueError):
        state.select_option("wine_glass")

    sound_callback.assert_not_called()


def test_invalid_selection_type_does_not_play_sound(
    gameplay_with_sound,
):
    """Invalid input types must not trigger audio feedback."""
    state, sound_callback = gameplay_with_sound
    sound_callback.reset_mock()

    with pytest.raises(TypeError):
        state.select_option(None)

    sound_callback.assert_not_called()


def test_gameplay_without_sound_callback(integrated_gameplay):
    """Gameplay remains functional without gameplay audio."""
    assert integrated_gameplay.select_option("stemmed").correct
    assert integrated_gameplay.preparation.stage is (
        PreparationStage.LIQUID
    )


def test_selection_after_timeout_does_not_play_sound(
    gameplay_with_sound,
):
    """Timed-out sessions do not produce selection sounds."""
    state, sound_callback = gameplay_with_sound
    sound_callback.reset_mock()

    state.update(180.0)

    with pytest.raises(RuntimeError):
        state.select_option("stemmed")

    sound_callback.assert_not_called()


# Graphical selection panel integration tests.


def test_initial_selection_panel_uses_glass_options(
    integrated_gameplay,
):
    """The first panel presents the two glass options."""
    panel = integrated_gameplay._selection_panel

    assert panel is not None
    assert panel.stage is PreparationStage.GLASS
    assert len(panel.buttons) == 2


def test_correct_glass_rebuilds_liquid_panel(
    integrated_gameplay,
):
    """Correct glass selection activates three liquid buttons."""
    old_panel = integrated_gameplay._selection_panel

    integrated_gameplay.select_option("stemmed")

    panel = integrated_gameplay._selection_panel
    assert panel is not old_panel
    assert panel.stage is PreparationStage.LIQUID
    assert len(panel.buttons) == 3


def test_correct_liquid_rebuilds_garnish_panel(
    integrated_gameplay,
):
    """Correct liquid selection activates five garnish buttons."""
    integrated_gameplay.select_option("stemmed")
    old_panel = integrated_gameplay._selection_panel

    integrated_gameplay.select_option("red")

    panel = integrated_gameplay._selection_panel
    assert panel is not old_panel
    assert panel.stage is PreparationStage.GARNISH
    assert len(panel.buttons) == 5


def test_incorrect_choice_preserves_panel(integrated_gameplay):
    """Wrong selections must not recreate the current panel."""
    original_panel = integrated_gameplay._selection_panel

    integrated_gameplay.select_option("martini")

    assert integrated_gameplay._selection_panel is original_panel
    assert integrated_gameplay.preparation.mistakes == 1


def test_invalid_choice_preserves_panel(integrated_gameplay):
    """Invalid input does not change the selection interface."""
    original_panel = integrated_gameplay._selection_panel

    with pytest.raises(ValueError):
        integrated_gameplay.select_option("unknown_glass")

    assert integrated_gameplay._selection_panel is original_panel


def test_clicking_glass_sprite_advances_stage(
    integrated_gameplay,
):
    """A left click on the correct glass advances preparation."""
    panel = integrated_gameplay._selection_panel
    assert panel is not None

    event = pygame.event.Event(
        pygame.MOUSEBUTTONDOWN,
        {
            "button": 1,
            "pos": panel.buttons[0].rect.center,
        },
    )

    integrated_gameplay.handle_event(event)

    assert integrated_gameplay.preparation.stage is (
        PreparationStage.LIQUID
    )


def test_clicking_incorrect_glass_records_mistake(
    integrated_gameplay,
):
    """Clicking the wrong glass records a mistake."""
    panel = integrated_gameplay._selection_panel
    assert panel is not None

    event = pygame.event.Event(
        pygame.MOUSEBUTTONDOWN,
        {
            "button": 1,
            "pos": panel.buttons[1].rect.center,
        },
    )

    integrated_gameplay.handle_event(event)

    assert integrated_gameplay.preparation.stage is (
        PreparationStage.GLASS
    )
    assert integrated_gameplay.preparation.mistakes == 1


def test_clicking_all_three_stages_completes_order(
    integrated_gameplay,
):
    """Mouse clicks can complete an entire customer order."""
    correct_indices = (0, 0, 2)

    for index in correct_indices:
        panel = integrated_gameplay._selection_panel
        assert panel is not None

        event = pygame.event.Event(
            pygame.MOUSEBUTTONDOWN,
            {
                "button": 1,
                "pos": panel.buttons[index].rect.center,
            },
        )
        integrated_gameplay.handle_event(event)

    assert integrated_gameplay.session.completed_orders == 1
    assert integrated_gameplay.preparation.stage is (
        PreparationStage.GLASS
    )


def test_next_customer_gets_new_glass_panel(
    integrated_gameplay,
):
    """Every new customer starts with glass selection."""
    integrated_gameplay.select_option("stemmed")
    integrated_gameplay.select_option("red")
    integrated_gameplay.select_option("orange_peel")

    panel = integrated_gameplay._selection_panel

    assert panel is not None
    assert panel.stage is PreparationStage.GLASS
    assert len(panel.buttons) == 2


def test_completion_removes_selection_panel(
    integrated_gameplay,
):
    """No selection buttons remain after all orders finish."""
    recipes = (
        ("stemmed", "red", "orange_peel"),
        ("martini", "blue", "orange_peel"),
        ("martini", "yellow", "cherry_slice"),
    )

    for recipe in recipes:
        for option in recipe:
            integrated_gameplay.select_option(option)

    assert integrated_gameplay._selection_panel is None


def test_timeout_removes_selection_panel(
    integrated_gameplay,
):
    """A timed-out session clears the selection buttons."""
    assert integrated_gameplay._selection_panel is not None

    integrated_gameplay.update(180.0)

    assert integrated_gameplay._selection_panel is None


def test_gameplay_uses_bar_background(integrated_gameplay):
    """The gameplay screen uses the designated bar background."""
    assert integrated_gameplay.BACKGROUND_PATH == (
        "images/backgrounds/bar_background.jpg"
    )


# Preparation stage-entry audio tests.


def test_initial_glass_stage_plays_sound(gameplay_with_sound):
    """Starting gameplay plays the initial glass stage sound."""
    _, sound_callback = gameplay_with_sound

    sound_callback.assert_called_once_with("glass_bottle")


def test_stage_sound_does_not_repeat_on_incorrect_selection(
    gameplay_with_sound,
):
    """An incorrect choice does not replay the active stage sound."""
    state, sound_callback = gameplay_with_sound
    sound_callback.reset_mock()

    state.select_option("martini")
    state.select_option("martini")

    assert sound_callback.call_args_list == [
        call("drink_incorrect"),
        call("drink_incorrect"),
    ]


def test_stage_sound_does_not_repeat_during_update(
    gameplay_with_sound,
):
    """Updating the timer does not trigger stage-entry audio."""
    state, sound_callback = gameplay_with_sound
    sound_callback.reset_mock()

    state.update(1.0)
    state.update(2.0)
    state.update(0.5)

    sound_callback.assert_not_called()


def test_stage_sound_does_not_repeat_during_render(
    gameplay_with_sound,
):
    """Redrawing the gameplay screen does not replay stage audio."""
    state, sound_callback = gameplay_with_sound
    sound_callback.reset_mock()

    pygame.font.init()

    try:
        surface = pygame.Surface((1280, 720))

        state.render(surface)
        state.render(surface)

        sound_callback.assert_not_called()
    finally:
        pygame.font.quit()


def test_final_order_does_not_play_new_glass_sound(
    gameplay_with_sound,
):
    """Completing the final order does not start another stage."""
    state, sound_callback = gameplay_with_sound

    recipes = (
        ("stemmed", "red", "orange_peel"),
        ("martini", "blue", "orange_peel"),
        ("martini", "yellow", "cherry_slice"),
    )

    for recipe in recipes[:2]:
        for option_id in recipe:
            state.select_option(option_id)

    sound_callback.reset_mock()

    for option_id in recipes[2]:
        state.select_option(option_id)

    assert sound_callback.call_args_list == [
        call("drink_correct"),
        call("pouring"),
        call("drink_correct"),
        call("fruit_peeling"),
        call("drink_correct"),
    ]
    assert state._selection_panel is None


def test_gameplay_starts_with_zero_score(state):
    """A new gameplay session begins with no earned points."""
    assert state.order_scores == ()
    assert state.total_score == 0


def test_perfect_first_order_earns_maximum_score(state):
    """Completing a drink immediately earns maximum points."""
    state.select_option("stemmed")
    state.select_option("red")
    state.select_option("orange_peel")

    assert state.order_scores == (1300,)
    assert state.total_score == 1300


def test_mistakes_reduce_order_score(state):
    """Each incorrect selection reduces the completed order's score."""
    state.select_option("martini")
    state.select_option("stemmed")

    state.select_option("blue")
    state.select_option("red")

    state.select_option("cherry")
    state.select_option("orange_peel")

    assert state.order_scores == (1000,)
    assert state.total_score == 1000


def test_elapsed_time_reduces_order_score(state):
    """Preparation time reduces the speed bonus."""
    state.update(10.5)

    state.select_option("stemmed")
    state.select_option("red")
    state.select_option("orange_peel")

    assert state.order_scores == (1245,)
    assert state.total_score == 1245


def test_scores_accumulate_across_all_customers(state):
    """Completed orders contribute to the final session score."""
    first_recipe = ("stemmed", "red", "orange_peel")
    second_recipe = ("martini", "blue", "orange_peel")
    third_recipe = ("martini", "yellow", "cherry_slice")

    for option in first_recipe:
        state.select_option(option)

    assert state.order_scores == (1300,)

    state.update(10.0)
    state.select_option("stemmed")

    for option in second_recipe:
        state.select_option(option)

    assert state.order_scores == (1300, 1150)

    state.update(20.0)

    for option in third_recipe:
        state.select_option(option)

    assert state.order_scores == (1300, 1150, 1200)
    assert state.total_score == 3650
    assert state.session.completed_orders == 3


def test_incomplete_order_does_not_earn_points(state):
    """Partial drink preparation never awards points."""
    state.select_option("stemmed")
    state.select_option("red")

    assert state.order_scores == ()
    assert state.total_score == 0


def test_timeout_preserves_completed_order_scores(state):
    """Timeout preserves earned points without scoring unfinished drinks."""
    state.select_option("stemmed")
    state.select_option("red")
    state.select_option("orange_peel")

    state.select_option("martini")
    state.update(180.0)

    assert state.order_scores == (1300,)
    assert state.total_score == 1300
    assert state.session.completed_orders == 1


def test_custom_scoring_strategy_is_used(
    assets,
    session,
):
    """Gameplay delegates scoring to the injected strategy."""

    class FixedScoringStrategy(ScoringStrategy):
        """Award a fixed number of points for any completed drink."""

        def calculate_score(
            self,
            mistakes: int,
            elapsed_seconds: float,
        ) -> int:
            """Return a fixed score regardless of preparation details."""
            return 777

    gameplay = GameplayState(
        assets=assets,
        session=session,
        on_back=lambda: None,
        scoring_strategy=FixedScoringStrategy(),
    )

    gameplay.update(20.0)

    gameplay.select_option("stemmed")
    gameplay.select_option("red")
    gameplay.select_option("orange_peel")

    assert gameplay.order_scores == (777,)
    assert gameplay.total_score == 777
    assert gameplay.session.completed_orders == 1


def test_render_displays_initial_score(state, surface):
    """The score counter displays zero at the start of gameplay."""
    with patch.object(state, "_draw_text") as draw_text:
        state.render(surface)

    displayed_messages = [
        call.args[1]
        for call in draw_text.call_args_list
    ]

    assert "Score: 0" in displayed_messages
    assert state.total_score == 0


def test_render_displays_updated_score(state, surface):
    """The score counter reflects points earned from completed orders."""
    state.update(10.0)

    state.select_option("stemmed")
    state.select_option("red")
    state.select_option("orange_peel")

    assert state.total_score == 1250

    with patch.object(state, "_draw_text") as draw_text:
        state.render(surface)

    displayed_messages = [
        call.args[1]
        for call in draw_text.call_args_list
    ]

    assert "Score: 1250" in displayed_messages
    assert state.total_score == 1250


def test_level_completion_callback_receives_final_score(
    assets,
    session,
):
    """A completed level reports its final accumulated score."""
    received_scores: list[int] = []

    gameplay = GameplayState(
        assets=assets,
        session=session,
        on_back=lambda: None,
        on_level_complete=received_scores.append,
    )

    recipes = (
        ("stemmed", "red", "orange_peel"),
        ("martini", "blue", "orange_peel"),
        ("martini", "yellow", "cherry_slice"),
    )

    for recipe in recipes:
        for option in recipe:
            gameplay.select_option(option)

    assert gameplay.total_score == 3900
    assert received_scores == [3900]


def test_level_completion_callback_not_called_on_timeout(
    assets,
    session,
):
    """Timing out does not submit a completed-level score."""
    received_scores: list[int] = []

    gameplay = GameplayState(
        assets=assets,
        session=session,
        on_back=lambda: None,
        on_level_complete=received_scores.append,
    )

    gameplay.select_option("stemmed")
    gameplay.select_option("red")
    gameplay.select_option("orange_peel")

    gameplay.update(180.0)

    assert gameplay.total_score == 1300
    assert received_scores == []


def test_level_completion_callback_is_not_repeated(
    assets,
    session,
):
    """Further updates cannot report the completed level twice."""
    received_scores: list[int] = []

    gameplay = GameplayState(
        assets=assets,
        session=session,
        on_back=lambda: None,
        on_level_complete=received_scores.append,
    )

    recipes = (
        ("stemmed", "red", "orange_peel"),
        ("martini", "blue", "orange_peel"),
        ("martini", "yellow", "cherry_slice"),
    )

    for recipe in recipes:
        for option in recipe:
            gameplay.select_option(option)

    gameplay.update(10.0)
    gameplay.update(10.0)

    assert received_scores == [3900]


def test_missing_preparation_is_handled_safely(
    state,
) -> None:
    """Gameplay handles an unexpectedly missing drink preparation."""
    state._preparation = None

    # A missing preparation should not trigger a stage sound.
    state._play_stage_sound()

    # Rebuilding the panel should leave it absent.
    state._refresh_selection_panel()

    assert state._selection_panel is None

    # Player selections must be rejected without a preparation.
    with pytest.raises(
        RuntimeError,
        match="No active drink preparation",
    ):
        state.select_option("stemmed")


def test_missing_minigame_does_not_create_selection_panel(
    state,
) -> None:
    """An unavailable minigame cannot produce a selection panel."""
    assert state._preparation is not None

    with patch.object(
        type(state._preparation),
        "current_minigame",
        new_callable=PropertyMock,
    ) as current_minigame:
        current_minigame.return_value = None

        state._refresh_selection_panel()

    assert state._selection_panel is None


def test_missing_preparation_does_not_complete_order(
    state,
) -> None:
    """Order completion is ignored without a preparation."""
    state._preparation = None

    state._complete_order()

    assert state.session.completed_orders == 0
    assert state.total_score == 0


def test_missing_customer_does_not_render_order(
    state,
    surface,
) -> None:
    """An unavailable customer prevents order rendering."""
    with patch.object(
        type(state.session),
        "current_customer",
        new_callable=PropertyMock,
    ) as current_customer:
        current_customer.return_value = None

        state._draw_active_session(surface)
