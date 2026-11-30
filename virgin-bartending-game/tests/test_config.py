
"""Tests for shared application configuration."""

from bartending_game import config


def test_window_dimensions() -> None:
    """Verify the configured game resolution."""
    assert config.WINDOW_SIZE == (1280, 720)
    assert config.WINDOW_WIDTH == 1280
    assert config.WINDOW_HEIGHT == 720


def test_window_aspect_ratio() -> None:
    """Verify that the application uses a 16:9 aspect ratio."""
    width, height = config.WINDOW_SIZE

    assert width * 9 == height * 16


def test_target_framerate() -> None:
    """Verify that the configured target is 60 FPS."""
    assert config.TARGET_FPS == 60


def test_game_title() -> None:
    """Verify that the application title is configured."""
    assert config.GAME_TITLE == "Virgin Bartending Game"


def test_default_audio_volumes() -> None:
    """Both audio settings have valid defaults."""
    assert config.DEFAULT_MUSIC_VOLUME == 0.5
    assert config.DEFAULT_SFX_VOLUME == 0.7
