
"""Validated player-adjustable audio settings for the game."""

import math

from bartending_game import config


class GameSettings:
    """Manage music and sound-effects volume settings."""

    def __init__(
        self,
        music_volume: float = config.DEFAULT_MUSIC_VOLUME,
        sfx_volume: float = config.DEFAULT_SFX_VOLUME,
    ) -> None:
        """Initialize the game's adjustable audio settings."""
        self.music_volume = music_volume
        self.sfx_volume = sfx_volume

    @staticmethod
    def _validate_level(value: float) -> float:
        """Require a finite numeric value between zero and one."""
        if isinstance(value, bool) or not isinstance(
            value, (int, float)
        ):
            raise TypeError("Setting must be a numeric value.")

        if not math.isfinite(value):
            raise ValueError("Setting must be finite.")

        if not 0.0 <= value <= 1.0:
            raise ValueError(
                "Setting must be between 0.0 and 1.0."
            )

        return float(value)

    @property
    def music_volume(self) -> float:
        """Return the current music volume."""
        return self._music_volume

    @music_volume.setter
    def music_volume(self, value: float) -> None:
        """Set the validated music volume."""
        self._music_volume = self._validate_level(value)

    @property
    def sfx_volume(self) -> float:
        """Return the current sound-effects volume."""
        return self._sfx_volume

    @sfx_volume.setter
    def sfx_volume(self, value: float) -> None:
        """Set the validated sound-effects volume."""
        self._sfx_volume = self._validate_level(value)

    def reset_defaults(self) -> None:
        """Restore the default audio volume levels."""
        self.music_volume = config.DEFAULT_MUSIC_VOLUME
        self.sfx_volume = config.DEFAULT_SFX_VOLUME
