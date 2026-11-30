
"""Integration tests for audio ownership and callbacks in GameApp."""

from unittest.mock import Mock, patch

import pygame
import pytest

from bartending_game.application.app import GameApp
from bartending_game.application.states.main_menu import MainMenuState
from bartending_game.application.states.settings import SettingsState


@pytest.fixture
def audio_app() -> tuple[GameApp, Mock]:
    """Create an application with a mocked, available audio system."""
    with (
        patch(
            "bartending_game.application.app."
            "pygame.mixer.get_init",
            return_value=(44100, -16, 2),
        ),
        patch(
            "bartending_game.application.app.AudioManager",
        ) as audio_class,
    ):
        app = GameApp()

        yield app, audio_class.return_value

        pygame.quit()


def click_at(pos: tuple[int, int]) -> pygame.event.Event:
    """Build a left-click mouse event."""
    return pygame.event.Event(
        pygame.MOUSEBUTTONDOWN,
        {"button": 1, "pos": pos},
    )


def test_audio_starts_on_initialization(
    audio_app: tuple[GameApp, Mock],
) -> None:
    """An available audio manager starts music at application launch."""
    app, audio = audio_app

    assert app.audio is audio
    audio.start_music.assert_called_once_with()


def test_settings_music_slider_updates_audio(
    audio_app: tuple[GameApp, Mock],
) -> None:
    """Moving the music slider applies the new mixer settings."""
    app, audio = audio_app
    app.open_settings()

    rect = SettingsState.MUSIC_RECT
    app.handle_event(click_at((rect.left, rect.centery)))

    assert app.settings.music_volume == 0.0
    audio.apply_settings.assert_called_once_with()


def test_settings_sfx_slider_updates_audio(
    audio_app: tuple[GameApp, Mock],
) -> None:
    """Moving the SFX slider applies the new mixer settings."""
    app, audio = audio_app
    app.open_settings()

    rect = SettingsState.SFX_RECT
    app.handle_event(click_at((rect.left, rect.centery)))

    assert app.settings.sfx_volume == 0.0
    audio.apply_settings.assert_called_once_with()


def test_main_menu_click_plays_sound(
    audio_app: tuple[GameApp, Mock],
) -> None:
    """Main menu buttons request the registered click sound."""
    app, audio = audio_app

    app.handle_event(click_at(MainMenuState.SETTINGS_RECT.center))

    assert isinstance(app.current_state, SettingsState)
    audio.play_sound.assert_called_once_with("ui_click")


def test_settings_back_plays_sound(
    audio_app: tuple[GameApp, Mock],
) -> None:
    """The Settings Back button plays one click sound."""
    app, audio = audio_app
    app.open_settings()

    app.handle_event(click_at(SettingsState.BACK_RECT.center))

    assert isinstance(app.current_state, MainMenuState)
    audio.play_sound.assert_called_once_with("ui_click")


def test_escape_does_not_play_click_sound(
    audio_app: tuple[GameApp, Mock],
) -> None:
    """Keyboard navigation does not play mouse-click audio."""
    app, audio = audio_app
    app.open_settings()

    app.handle_event(
        pygame.event.Event(
            pygame.KEYDOWN,
            {"key": pygame.K_ESCAPE},
        )
    )

    assert isinstance(app.current_state, MainMenuState)
    audio.play_sound.assert_not_called()


def test_audio_stops_during_shutdown(
    audio_app: tuple[GameApp, Mock],
) -> None:
    """Application shutdown stops music before quitting Pygame."""
    app, audio = audio_app

    with patch(
        "bartending_game.application.app.pygame.event.get",
        return_value=[pygame.event.Event(pygame.QUIT)],
    ):
        app.run()

    audio.stop_music.assert_called_once_with()
    assert app.running is False


def test_app_works_without_audio() -> None:
    """The application remains usable without a sound device."""
    with (
        patch(
            "bartending_game.application.app."
            "pygame.mixer.get_init",
            return_value=None,
        ),
        patch(
            "bartending_game.application.app.AudioManager",
        ) as audio_class,
    ):
        app = GameApp()

        try:
            assert app.audio is None
            audio_class.assert_not_called()

            app.handle_event(
                click_at(MainMenuState.SETTINGS_RECT.center)
            )

            assert isinstance(app.current_state, SettingsState)

            rect = SettingsState.MUSIC_RECT
            app.handle_event(
                click_at((rect.left, rect.centery))
            )

            assert app.settings.music_volume == 0.0

            app.handle_event(
                click_at(SettingsState.BACK_RECT.center)
            )

            assert isinstance(app.current_state, MainMenuState)
        finally:
            pygame.quit()


def test_unavailable_audio_reports_warning(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """An unavailable mixer produces a useful diagnostic."""
    with (
        patch(
            "bartending_game.application.app."
            "pygame.mixer.get_init",
            return_value=None,
        ),
        patch(
            "bartending_game.application.app.AudioManager",
        ) as audio_class,
    ):
        app = GameApp()

        try:
            assert app.audio is None
            audio_class.assert_not_called()

            output = capsys.readouterr().out

            assert "audio mixer is unavailable" in output.lower()
        finally:
            pygame.quit()


# Gameplay audio delegation tests.


def test_game_sound_delegates_to_audio_manager():
    """GameApp forwards gameplay sounds to AudioManager."""
    app = GameApp.__new__(GameApp)
    app.audio = Mock()

    app._play_game_sound("drink_correct")

    app.audio.play_sound.assert_called_once_with(
        "drink_correct"
    )


def test_incorrect_game_sound_delegates_to_audio_manager():
    """Incorrect selection sounds use the same audio system."""
    app = GameApp.__new__(GameApp)
    app.audio = Mock()

    app._play_game_sound("drink_incorrect")

    app.audio.play_sound.assert_called_once_with(
        "drink_incorrect"
    )


def test_game_sound_without_audio_manager():
    """Gameplay audio safely handles an unavailable mixer."""
    app = GameApp.__new__(GameApp)
    app.audio = None

    app._play_game_sound("drink_correct")
    app._play_game_sound("drink_incorrect")

    assert app.audio is None
