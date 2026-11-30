
"""Tests for the graphical SettingsState."""

from unittest.mock import Mock

import pygame
import pytest

from bartending_game import config
from bartending_game.application.states.settings import SettingsState
from bartending_game.models.settings import GameSettings
from bartending_game.presentation.assets import AssetManager


@pytest.fixture
def assets() -> Mock:
    """Supply appropriately sized mock image surfaces."""
    manager = Mock(spec=AssetManager)

    def make_image(
        path: str,
        size: tuple[int, int],
    ) -> pygame.Surface:
        image = pygame.Surface(size)
        image.fill((15, 35, 55))
        return image

    manager.get_scaled_image.side_effect = make_image
    return manager


@pytest.fixture
def settings() -> GameSettings:
    """Create a fresh settings model."""
    return GameSettings()


@pytest.fixture
def back_callback() -> Mock:
    """Provide a mocked navigation callback."""
    return Mock()


@pytest.fixture
def state(
    assets: Mock,
    settings: GameSettings,
    back_callback: Mock,
) -> SettingsState:
    """Create a SettingsState with controlled dependencies."""
    return SettingsState(assets, settings, back_callback)


def mouse_event(
    event_type: int,
    pos: tuple[int, int],
    button: int = 1,
) -> pygame.event.Event:
    """Build a Pygame mouse event."""
    return pygame.event.Event(
        event_type,
        {"pos": pos, "button": button},
    )


def test_settings_loads_background(
    assets: Mock,
    state: SettingsState,
) -> None:
    """The selected background_2 image is requested."""
    assets.get_scaled_image.assert_called_once_with(
        "images/backgrounds/background_2.jpg",
        config.WINDOW_SIZE,
    )


@pytest.mark.parametrize(
    ("rect", "setting_name"),
    [
        (SettingsState.MUSIC_RECT, "music_volume"),
        (SettingsState.SFX_RECT, "sfx_volume"),
    ],
)
def test_slider_updates_shared_model(
    state: SettingsState,
    settings: GameSettings,
    rect: pygame.Rect,
    setting_name: str,
) -> None:
    """Each slider modifies the correct settings property."""
    initial = {
        name: getattr(settings, name)
        for name in (
            "music_volume",
            "sfx_volume",
        )
    }

    state.handle_event(
        mouse_event(
            pygame.MOUSEBUTTONDOWN,
            (rect.left, rect.centery),
        )
    )

    assert getattr(settings, setting_name) == 0.0

    for name, previous in initial.items():
        if name != setting_name:
            assert getattr(settings, name) == previous


@pytest.mark.parametrize(
    ("rect", "setting_name"),
    [
        (SettingsState.MUSIC_RECT, "music_volume"),
        (SettingsState.SFX_RECT, "sfx_volume"),
    ],
)
def test_slider_selects_maximum(
    state: SettingsState,
    settings: GameSettings,
    rect: pygame.Rect,
    setting_name: str,
) -> None:
    """Clicking the far end sets the corresponding value to 1."""
    state.handle_event(
        mouse_event(
            pygame.MOUSEBUTTONDOWN,
            (rect.right - 1, rect.centery),
        )
    )

    assert getattr(settings, setting_name) == 1.0


def test_back_button_invokes_callback(
    state: SettingsState,
    back_callback: Mock,
) -> None:
    """The Back button requests navigation."""
    state.handle_event(
        mouse_event(
            pygame.MOUSEBUTTONDOWN,
            SettingsState.BACK_RECT.center,
        )
    )

    back_callback.assert_called_once_with()


def test_escape_invokes_back(
    state: SettingsState,
    back_callback: Mock,
) -> None:
    """Escape requests a return to the main menu."""
    event = pygame.event.Event(
        pygame.KEYDOWN,
        {"key": pygame.K_ESCAPE},
    )

    state.handle_event(event)

    back_callback.assert_called_once_with()


def test_other_key_does_not_navigate(
    state: SettingsState,
    back_callback: Mock,
) -> None:
    """Non-Escape keyboard input does not navigate."""
    event = pygame.event.Event(
        pygame.KEYDOWN,
        {"key": pygame.K_SPACE},
    )

    state.handle_event(event)

    back_callback.assert_not_called()


def test_outside_click_is_ignored(
    state: SettingsState,
    settings: GameSettings,
    back_callback: Mock,
) -> None:
    """Clicking empty space does not change settings or navigate."""
    initial = (
        settings.music_volume,
        settings.sfx_volume,
    )

    state.handle_event(
        mouse_event(pygame.MOUSEBUTTONDOWN, (20, 20))
    )

    assert (
        settings.music_volume,
        settings.sfx_volume,
    ) == initial

    back_callback.assert_not_called()


def test_settings_screen_renders(
    state: SettingsState,
) -> None:
    """The settings screen renders without affecting the model."""
    pygame.font.init()

    try:
        surface = pygame.Surface(config.WINDOW_SIZE)
        state.render(surface)

        assert surface.get_at((0, 0))[:3] == (
            15, 35, 55
        )
    finally:
        pygame.font.quit()


def test_settings_update_is_safe(
    state: SettingsState,
) -> None:
    """The static screen accepts frame updates."""
    state.update(1.0 / config.TARGET_FPS)


@pytest.mark.parametrize(
    "rect",
    [
        SettingsState.MUSIC_RECT,
        SettingsState.SFX_RECT,
    ],
)
def test_volume_change_notifies_audio(
    assets: Mock,
    settings: GameSettings,
    rect: pygame.Rect,
) -> None:
    """Changing an audio slider requests mixer synchronization."""
    audio_callback = Mock()
    state = SettingsState(
        assets,
        settings,
        Mock(),
        on_audio_change=audio_callback,
    )

    state.handle_event(
        mouse_event(
            pygame.MOUSEBUTTONDOWN,
            (rect.left, rect.centery),
        )
    )

    audio_callback.assert_called_once_with()


def test_back_click_plays_ui_sound(
    assets: Mock,
    settings: GameSettings,
) -> None:
    """Clicking Back requests navigation and a UI sound."""
    on_back = Mock()
    on_click = Mock()

    state = SettingsState(
        assets,
        settings,
        on_back,
        on_ui_click=on_click,
    )

    state.handle_event(
        mouse_event(
            pygame.MOUSEBUTTONDOWN,
            SettingsState.BACK_RECT.center,
        )
    )

    on_back.assert_called_once_with()
    on_click.assert_called_once_with()


def test_escape_does_not_play_click_sound(
    assets: Mock,
    settings: GameSettings,
) -> None:
    """Escape navigates without a button-click sound."""
    on_back = Mock()
    on_click = Mock()

    state = SettingsState(
        assets,
        settings,
        on_back,
        on_ui_click=on_click,
    )

    state.handle_event(
        pygame.event.Event(
            pygame.KEYDOWN,
            {"key": pygame.K_ESCAPE},
        )
    )

    on_back.assert_called_once_with()
    on_click.assert_not_called()
