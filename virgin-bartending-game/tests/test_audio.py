
"""Tests for the game's runtime audio assets."""

from pathlib import Path
from typing import Iterator

import pygame
import pytest


AUDIO_DIR = Path(__file__).resolve().parents[1] / "assets" / "audio"

SOUND_EFFECTS = [
    "ui_click.wav",
    "pouring.wav",
    "mixing.wav",
    "fruit_peeling.wav",
    "glass_bottle.wav",
    "drink_correct.wav",
    "drink_incorrect.wav",
]


@pytest.fixture
def audio_mixer(
    monkeypatch: pytest.MonkeyPatch,
) -> Iterator[None]:
    """Initialize Pygame's mixer with a dummy audio driver."""
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")

    pygame.mixer.init()

    try:
        yield
    finally:
        pygame.mixer.quit()


@pytest.mark.parametrize("filename", SOUND_EFFECTS)
def test_sound_effect_loads(
    filename: str,
    audio_mixer: None,
) -> None:
    """Verify that each sound effect exists and loads."""
    path = AUDIO_DIR / "sfx" / filename

    assert path.is_file(), f"Missing audio file: {path}"

    sound = pygame.mixer.Sound(str(path))

    assert sound.get_length() > 0


def test_background_music_loads(audio_mixer: None) -> None:
    """Verify that the background music exists and loads."""
    path = AUDIO_DIR / "music" / "bartending_theme.ogg"

    assert path.is_file(), f"Missing music file: {path}"

    pygame.mixer.music.load(str(path))
    assert pygame.mixer.music.get_busy() is False
