
"""Tests for AudioManager using a mocked Pygame mixer."""

from pathlib import Path
from unittest.mock import Mock, patch

import pytest
from hypothesis import given, strategies as st

from bartending_game.models.settings import GameSettings
from bartending_game.presentation.audio import AudioManager


@pytest.fixture
def audio_root(tmp_path: Path) -> Path:
    """Create placeholder files for every registered audio asset."""
    music_dir = tmp_path / "audio" / "music"
    sfx_dir = tmp_path / "audio" / "sfx"

    music_dir.mkdir(parents=True)
    sfx_dir.mkdir(parents=True)

    (music_dir / AudioManager.MUSIC_FILE).touch()

    for filename in AudioManager.SOUND_FILES.values():
        (sfx_dir / filename).touch()

    return tmp_path


@pytest.fixture
def mixer_mocks() -> tuple[Mock, Mock]:
    """Replace mixer operations with controllable mocks."""
    with (
        patch(
            "bartending_game.presentation.audio."
            "pygame.mixer.get_init",
            return_value=(44100, -16, 2),
        ),
        patch(
            "bartending_game.presentation.audio."
            "pygame.mixer.Sound",
        ) as sound_class,
        patch(
            "bartending_game.presentation.audio."
            "pygame.mixer.music",
        ) as music,
    ):
        yield sound_class, music


def test_audio_files_are_loaded(
    audio_root: Path,
    mixer_mocks: tuple[Mock, Mock],
) -> None:
    """The manager loads one music track and seven effects."""
    sound_class, music = mixer_mocks

    AudioManager(GameSettings(), audio_root)

    music.load.assert_called_once_with(
        str(audio_root / "audio" / "music" / "bartending_theme.ogg")
    )

    assert sound_class.call_count == 7

    for filename in AudioManager.SOUND_FILES.values():
        sound_class.assert_any_call(
            str(audio_root / "audio" / "sfx" / filename)
        )


def test_initial_volumes_are_applied(
    audio_root: Path,
    mixer_mocks: tuple[Mock, Mock],
) -> None:
    """New managers apply the shared settings immediately."""
    sound_class, music = mixer_mocks
    settings = GameSettings(
        music_volume=0.3,
        sfx_volume=0.6,
    )

    AudioManager(settings, audio_root)

    music.set_volume.assert_called_once_with(0.3)

    assert sound_class.return_value.set_volume.call_count == 7

    for args in sound_class.return_value.set_volume.call_args_list:
        assert args.args == (0.6,)


def test_apply_settings_updates_music_and_effects(
    audio_root: Path,
    mixer_mocks: tuple[Mock, Mock],
) -> None:
    """Changes to shared settings affect subsequent volume updates."""
    sound_class, music = mixer_mocks
    settings = GameSettings()

    manager = AudioManager(settings, audio_root)

    music.set_volume.reset_mock()
    sound_class.return_value.set_volume.reset_mock()

    settings.music_volume = 0.8
    settings.sfx_volume = 0.2

    manager.apply_settings()

    music.set_volume.assert_called_once_with(0.8)

    assert sound_class.return_value.set_volume.call_count == 7
    sound_class.return_value.set_volume.assert_any_call(0.2)


def test_start_music_loops(
    audio_root: Path,
    mixer_mocks: tuple[Mock, Mock],
) -> None:
    """Background music starts in infinite-loop mode."""
    _, music = mixer_mocks
    manager = AudioManager(GameSettings(), audio_root)

    manager.start_music()

    music.play.assert_called_once_with(loops=-1)


def test_stop_music(
    audio_root: Path,
    mixer_mocks: tuple[Mock, Mock],
) -> None:
    """Stopping music calls the Pygame music API."""
    _, music = mixer_mocks
    manager = AudioManager(GameSettings(), audio_root)

    manager.stop_music()

    music.stop.assert_called_once_with()


@pytest.mark.parametrize(
    "name",
    list(AudioManager.SOUND_FILES),
)
def test_play_registered_sound(
    name: str,
    audio_root: Path,
    mixer_mocks: tuple[Mock, Mock],
) -> None:
    """Every registered sound can be played by name."""
    sound_class, _ = mixer_mocks
    manager = AudioManager(GameSettings(), audio_root)

    sound_class.return_value.play.reset_mock()

    manager.play_sound(name)

    sound_class.return_value.play.assert_called_once_with()


def test_unknown_sound_rejected(
    audio_root: Path,
    mixer_mocks: tuple[Mock, Mock],
) -> None:
    """Unknown sound names cannot trigger playback."""
    sound_class, _ = mixer_mocks
    manager = AudioManager(GameSettings(), audio_root)

    with pytest.raises(ValueError, match="Unknown sound effect"):
        manager.play_sound("nonexistent_sound")

    sound_class.return_value.play.assert_not_called()


def test_missing_music_file(
    audio_root: Path,
    mixer_mocks: tuple[Mock, Mock],
) -> None:
    """Missing background music produces a clear error."""
    music_path = (
        audio_root / "audio" / "music" / AudioManager.MUSIC_FILE
    )
    music_path.unlink()

    with pytest.raises(FileNotFoundError):
        AudioManager(GameSettings(), audio_root)


def test_missing_sound_effect(
    audio_root: Path,
    mixer_mocks: tuple[Mock, Mock],
) -> None:
    """Missing sound effects are detected during loading."""
    sound_path = audio_root / "audio" / "sfx" / "pouring.wav"
    sound_path.unlink()

    with pytest.raises(FileNotFoundError):
        AudioManager(GameSettings(), audio_root)


def test_uninitialized_mixer(
    audio_root: Path,
) -> None:
    """AudioManager refuses to use an uninitialized mixer."""
    with patch(
        "bartending_game.presentation.audio."
        "pygame.mixer.get_init",
        return_value=None,
    ):
        with pytest.raises(RuntimeError, match="mixer"):
            AudioManager(GameSettings(), audio_root)


@given(
    music_volume=st.floats(
        min_value=0.0,
        max_value=1.0,
        allow_nan=False,
        allow_infinity=False,
    ),
    sfx_volume=st.floats(
        min_value=0.0,
        max_value=1.0,
        allow_nan=False,
        allow_infinity=False,
    ),
)
def test_audio_volume_property(
    music_volume: float,
    sfx_volume: float,
) -> None:
    """Valid generated settings are forwarded to the mixer."""
    settings = GameSettings(music_volume, sfx_volume)

    with (
        patch(
            "bartending_game.presentation.audio."
            "pygame.mixer.music",
        ) as music,
        patch(
            "bartending_game.presentation.audio."
            "pygame.mixer.get_init",
            return_value=(44100, -16, 2),
        ),
    ):
        manager = AudioManager.__new__(AudioManager)
        manager._settings = settings
        sound = Mock()
        manager._sounds = {"test": sound}

        manager.apply_settings()

        music.set_volume.assert_called_once_with(music_volume)
        sound.set_volume.assert_called_once_with(sfx_volume)


def test_default_asset_directory(
    mixer_mocks: tuple[Mock, Mock],
) -> None:
    """The default path locates the real packaged game assets."""
    sound_class, music = mixer_mocks

    manager = AudioManager(GameSettings())

    expected_root = (
        Path(__file__).resolve().parents[1] / "assets"
    )

    music.load.assert_called_once_with(
        str(
            expected_root
            / "audio"
            / "music"
            / AudioManager.MUSIC_FILE
        )
    )

    assert sound_class.call_count == len(
        AudioManager.SOUND_FILES
    )
    assert manager._asset_root == expected_root.resolve()
