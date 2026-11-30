
"""Tests for graphical main menu rendering."""

from unittest.mock import Mock, call, patch

from hypothesis import given, strategies as st

import pygame
import pytest

from bartending_game import config
from bartending_game.application.states.main_menu import (
    MainMenuState,
)
from bartending_game.presentation.assets import AssetManager


@pytest.fixture
def menu_assets() -> Mock:
    """Provide a mocked AssetManager with distinct image colors."""
    assets = Mock(spec=AssetManager)

    def create_image(
        path: str,
        size: tuple[int, int],
    ) -> pygame.Surface:
        image = pygame.Surface(size)

        if path.endswith(".jpg"):
            image.fill((12, 34, 56))
        else:
            image.fill((200, 60, 20))

        return image

    assets.get_scaled_image.side_effect = create_image
    return assets


@pytest.fixture
def menu(menu_assets: Mock) -> MainMenuState:
    """Construct a menu with mocked navigation actions."""
    return MainMenuState(
        assets=menu_assets,
        on_play=Mock(),
        on_settings=Mock(),
        on_high_scores=Mock(),
        on_exit=Mock(),
    )


def test_menu_requests_expected_assets(
    menu: MainMenuState,
    menu_assets: Mock,
) -> None:
    """Verify that the correct artwork and sizes are requested."""
    menu_assets.get_scaled_image.assert_has_calls(
        [
            call(
                MainMenuState.BACKGROUND_PATH,
                config.WINDOW_SIZE,
            ),
            call(
                f"{MainMenuState.UI_PATH}/play_button.png",
                MainMenuState.PLAY_RECT.size,
            ),
            call(
                f"{MainMenuState.UI_PATH}/settings_button.png",
                MainMenuState.SETTINGS_RECT.size,
            ),
            call(
                f"{MainMenuState.UI_PATH}/exit_button.png",
                MainMenuState.EXIT_RECT.size,
            ),
        ]
    )

    assert menu_assets.get_scaled_image.call_count == 4


def test_menu_renders_background(menu: MainMenuState) -> None:
    """The menu background covers the destination surface."""
    pygame.font.init()

    try:
        surface = pygame.Surface(config.WINDOW_SIZE)
        menu.render(surface)

        assert surface.get_at((10, 10))[:3] == (
            12, 34, 56
        )
    finally:
        pygame.font.quit()


def test_menu_renders_image_buttons(menu: MainMenuState) -> None:
    """Image buttons appear at their configured positions."""
    pygame.font.init()

    try:
        surface = pygame.Surface(config.WINDOW_SIZE)
        menu.render(surface)

        for rect in (
            MainMenuState.PLAY_RECT,
            MainMenuState.SETTINGS_RECT,
            MainMenuState.EXIT_RECT,
        ):
            assert surface.get_at(rect.center)[:3] == (
                200, 60, 20
            )
    finally:
        pygame.font.quit()


def test_menu_renders_high_scores_button(
    menu: MainMenuState,
) -> None:
    """The text-based High Scores button is visible."""
    pygame.font.init()

    try:
        surface = pygame.Surface(config.WINDOW_SIZE)
        menu.render(surface)

        rect = MainMenuState.SCORES_RECT
        assert surface.get_at(
            (rect.left + 20, rect.top + 10)
        )[:3] != (12, 34, 56)
    finally:
        pygame.font.quit()


def test_primary_buttons_are_centered() -> None:
    """Verify the main buttons align with the window center."""
    center_x = config.WINDOW_WIDTH // 2

    assert MainMenuState.PLAY_RECT.centerx == center_x
    assert MainMenuState.SCORES_RECT.centerx == center_x


def test_secondary_buttons_are_balanced() -> None:
    """Verify Settings and Exit are symmetrically positioned."""
    settings = MainMenuState.SETTINGS_RECT
    exit_button = MainMenuState.EXIT_RECT

    assert settings.centery == exit_button.centery

    midpoint = (settings.centerx + exit_button.centerx) / 2

    assert midpoint == config.WINDOW_WIDTH // 2


def test_buttons_fit_within_window() -> None:
    """Verify every button remains inside the game window."""
    window = pygame.Rect(
        (0, 0),
        config.WINDOW_SIZE,
    )

    for rect in (
        MainMenuState.PLAY_RECT,
        MainMenuState.SCORES_RECT,
        MainMenuState.SETTINGS_RECT,
        MainMenuState.EXIT_RECT,
    ):
        assert window.contains(rect)


@pytest.mark.parametrize(
    ("button_rect", "expected_callback"),
    [
        (MainMenuState.PLAY_RECT, "play"),
        (MainMenuState.SETTINGS_RECT, "settings"),
        (MainMenuState.SCORES_RECT, "scores"),
        (MainMenuState.EXIT_RECT, "exit"),
    ],
)
def test_menu_button_activation(
    menu_assets: Mock,
    button_rect: pygame.Rect,
    expected_callback: str,
) -> None:
    """Each menu button activates only its own callback."""
    callbacks = {
        "play": Mock(),
        "settings": Mock(),
        "scores": Mock(),
        "exit": Mock(),
    }

    menu = MainMenuState(
        assets=menu_assets,
        on_play=callbacks["play"],
        on_settings=callbacks["settings"],
        on_high_scores=callbacks["scores"],
        on_exit=callbacks["exit"],
    )

    event = pygame.event.Event(
        pygame.MOUSEBUTTONDOWN,
        {"button": 1, "pos": button_rect.center},
    )

    menu.handle_event(event)

    for name, callback in callbacks.items():
        if name == expected_callback:
            callback.assert_called_once_with()
        else:
            callback.assert_not_called()


def test_escape_activates_exit(
    menu_assets: Mock,
) -> None:
    """Escape requests application exit from the main menu."""
    exit_callback = Mock()

    menu = MainMenuState(
        assets=menu_assets,
        on_play=Mock(),
        on_settings=Mock(),
        on_high_scores=Mock(),
        on_exit=exit_callback,
    )

    escape_event = pygame.event.Event(
        pygame.KEYDOWN,
        {"key": pygame.K_ESCAPE},
    )

    menu.handle_event(escape_event)

    exit_callback.assert_called_once_with()


def test_other_key_does_not_exit(
    menu_assets: Mock,
) -> None:
    """Other keyboard input does not request exit."""
    exit_callback = Mock()

    menu = MainMenuState(
        assets=menu_assets,
        on_play=Mock(),
        on_settings=Mock(),
        on_high_scores=Mock(),
        on_exit=exit_callback,
    )

    event = pygame.event.Event(
        pygame.KEYDOWN,
        {"key": pygame.K_SPACE},
    )

    menu.handle_event(event)

    exit_callback.assert_not_called()


@pytest.mark.parametrize(
    "mouse_button",
    [2, 3],
)
def test_non_left_click_does_not_activate(
    menu_assets: Mock,
    mouse_button: int,
) -> None:
    """Middle and right clicks do not activate menu buttons."""
    play_callback = Mock()

    menu = MainMenuState(
        assets=menu_assets,
        on_play=play_callback,
        on_settings=Mock(),
        on_high_scores=Mock(),
        on_exit=Mock(),
    )

    event = pygame.event.Event(
        pygame.MOUSEBUTTONDOWN,
        {
            "button": mouse_button,
            "pos": MainMenuState.PLAY_RECT.center,
        },
    )

    menu.handle_event(event)

    play_callback.assert_not_called()


def test_click_outside_buttons(
    menu_assets: Mock,
) -> None:
    """Clicking outside the menu controls does nothing."""
    callbacks = [Mock() for _ in range(4)]

    menu = MainMenuState(
        assets=menu_assets,
        on_play=callbacks[0],
        on_settings=callbacks[1],
        on_high_scores=callbacks[2],
        on_exit=callbacks[3],
    )

    event = pygame.event.Event(
        pygame.MOUSEBUTTONDOWN,
        {"button": 1, "pos": (20, 20)},
    )

    menu.handle_event(event)

    for callback in callbacks:
        callback.assert_not_called()


def test_click_stops_after_first_handled_button(
    menu: MainMenuState,
) -> None:
    """A handled click does not reach subsequent buttons."""
    first = Mock()
    first.handle_event.return_value = True

    second = Mock()

    with patch.object(
        menu, "_buttons", [first, second]
    ):
        event = pygame.event.Event(
            pygame.MOUSEBUTTONDOWN,
            {"button": 1, "pos": (100, 100)},
        )

        menu.handle_event(event)

    first.handle_event.assert_called_once_with(event)
    second.handle_event.assert_not_called()


@given(
    x=st.integers(min_value=0, max_value=1279),
    y=st.integers(min_value=0, max_value=719),
)
def test_menu_click_dispatch_property(
    x: int,
    y: int,
) -> None:
    """At most one callback activates for any mouse position."""
    assets = Mock(spec=AssetManager)
    assets.get_scaled_image.side_effect = (
        lambda path, size: pygame.Surface(size)
    )

    callbacks = [Mock() for _ in range(4)]

    menu = MainMenuState(
        assets=assets,
        on_play=callbacks[0],
        on_settings=callbacks[1],
        on_high_scores=callbacks[2],
        on_exit=callbacks[3],
    )

    event = pygame.event.Event(
        pygame.MOUSEBUTTONDOWN,
        {"button": 1, "pos": (x, y)},
    )

    menu.handle_event(event)

    calls = sum(callback.call_count for callback in callbacks)

    assert calls <= 1


def test_menu_click_plays_ui_sound(menu_assets: Mock) -> None:
    """An activated menu button requests the UI click sound."""
    on_click = Mock()

    menu = MainMenuState(
        assets=menu_assets,
        on_play=Mock(),
        on_settings=Mock(),
        on_high_scores=Mock(),
        on_exit=Mock(),
        on_ui_click=on_click,
    )

    menu.handle_event(
        pygame.event.Event(
            pygame.MOUSEBUTTONDOWN,
            {
                "button": 1,
                "pos": MainMenuState.PLAY_RECT.center,
            },
        )
    )

    on_click.assert_called_once_with()
