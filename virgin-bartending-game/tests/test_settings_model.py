
"""Unit and property-based tests for GameSettings."""

import math

import pytest
from hypothesis import given, strategies as st

from bartending_game import config
from bartending_game.models.settings import GameSettings


SETTING_NAMES = (
    "music_volume",
    "sfx_volume",
)

VALID_LEVELS = st.floats(
    min_value=0.0,
    max_value=1.0,
    allow_nan=False,
    allow_infinity=False,
)


def test_default_settings() -> None:
    """New settings use the configured default values."""
    settings = GameSettings()

    assert settings.music_volume == config.DEFAULT_MUSIC_VOLUME
    assert settings.sfx_volume == config.DEFAULT_SFX_VOLUME


def test_custom_initialization() -> None:
    """The constructor accepts independent custom values."""
    settings = GameSettings(0.2, 0.4)

    assert settings.music_volume == 0.2
    assert settings.sfx_volume == 0.4


@pytest.mark.parametrize("name", SETTING_NAMES)
@pytest.mark.parametrize("value", [0.0, 0.5, 1.0])
def test_valid_setting_assignment(
    name: str,
    value: float,
) -> None:
    """Each setting accepts boundary and midpoint values."""
    settings = GameSettings()

    setattr(settings, name, value)

    assert getattr(settings, name) == value


@pytest.mark.parametrize("name", SETTING_NAMES)
@pytest.mark.parametrize(
    "invalid",
    [-0.01, 1.01, -100.0, 100.0],
)
def test_out_of_range_values(
    name: str,
    invalid: float,
) -> None:
    """Values outside the normalized range are rejected."""
    settings = GameSettings()
    previous = getattr(settings, name)

    with pytest.raises(ValueError):
        setattr(settings, name, invalid)

    assert getattr(settings, name) == previous


@pytest.mark.parametrize("name", SETTING_NAMES)
@pytest.mark.parametrize(
    "invalid",
    [float("nan"), float("inf"), float("-inf")],
)
def test_nonfinite_values(
    name: str,
    invalid: float,
) -> None:
    """Nonfinite numbers are rejected."""
    settings = GameSettings()

    with pytest.raises(ValueError):
        setattr(settings, name, invalid)


@pytest.mark.parametrize("name", SETTING_NAMES)
@pytest.mark.parametrize(
    "invalid",
    ["0.5", None, True, False],
)
def test_invalid_types(
    name: str,
    invalid: object,
) -> None:
    """Strings, None, and booleans are rejected."""
    settings = GameSettings()

    with pytest.raises(TypeError):
        setattr(settings, name, invalid)


@pytest.mark.parametrize("name", SETTING_NAMES)
def test_invalid_constructor_value(name: str) -> None:
    """Construction rejects invalid initial audio settings."""
    with pytest.raises(ValueError):
        GameSettings(**{name: 1.5})


def test_reset_defaults() -> None:
    """Resetting settings restores their configured defaults."""
    settings = GameSettings(0.1, 0.2)

    settings.reset_defaults()

    assert settings.music_volume == config.DEFAULT_MUSIC_VOLUME
    assert settings.sfx_volume == config.DEFAULT_SFX_VOLUME


@given(
    music=VALID_LEVELS,
    sfx=VALID_LEVELS,
)
def test_valid_settings_property(
    music: float,
    sfx: float,
) -> None:
    """Valid generated settings retain their assigned values."""
    settings = GameSettings(music, sfx)

    assert settings.music_volume == music
    assert settings.sfx_volume == sfx


@given(
    music=VALID_LEVELS,
    sfx=VALID_LEVELS,
)
def test_settings_independence_property(
    music: float,
    sfx: float,
) -> None:
    """Changing music volume leaves sound-effects volume unchanged."""
    settings = GameSettings(music, sfx)

    settings.music_volume = 0.75

    assert settings.music_volume == 0.75
    assert settings.sfx_volume == sfx


@given(
    invalid=st.one_of(
        st.floats(
            max_value=-0.000001,
            allow_nan=False,
            allow_infinity=False,
        ),
        st.floats(
            min_value=1.000001,
            allow_nan=False,
            allow_infinity=False,
        ),
    ),
)
def test_invalid_values_preserve_state(
    invalid: float,
) -> None:
    """Invalid updates never modify an existing setting."""
    settings = GameSettings(music_volume=0.5)

    assert math.isfinite(invalid)

    with pytest.raises(ValueError):
        settings.music_volume = invalid

    assert settings.music_volume == 0.5
