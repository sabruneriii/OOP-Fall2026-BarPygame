
"""Manage background music and sound effects."""

from pathlib import Path

import pygame

from bartending_game.models.settings import GameSettings


class AudioManager:
    """Load and play game audio using shared volume settings."""

    MUSIC_FILE = "bartending_theme.ogg"

    SOUND_FILES = {
        "ui_click": "ui_click.wav",
        "pouring": "pouring.wav",
        "mixing": "mixing.wav",
        "fruit_peeling": "fruit_peeling.wav",
        "glass_bottle": "glass_bottle.wav",
        "drink_correct": "drink_correct.wav",
        "drink_incorrect": "drink_incorrect.wav",
    }

    def __init__(
        self,
        settings: GameSettings,
        asset_root: Path | None = None,
    ) -> None:
        """Initialize audio resources and apply current settings."""
        if pygame.mixer.get_init() is None:
            raise RuntimeError(
                "Pygame mixer must be initialized before AudioManager."
            )

        if asset_root is None:
            asset_root = (
                Path(__file__).resolve().parents[2] / "assets"
            )

        self._asset_root = asset_root.resolve()
        self._settings = settings
        self._sounds: dict[str, pygame.mixer.Sound] = {}

        self._load_audio()
        self.apply_settings()

    def _load_audio(self) -> None:
        """Load the music track and registered sound effects."""
        music_path = (
            self._asset_root
            / "audio"
            / "music"
            / self.MUSIC_FILE
        )

        if not music_path.is_file():
            raise FileNotFoundError(music_path)

        pygame.mixer.music.load(str(music_path))

        for name, filename in self.SOUND_FILES.items():
            sound_path = (
                self._asset_root
                / "audio"
                / "sfx"
                / filename
            )

            if not sound_path.is_file():
                raise FileNotFoundError(sound_path)

            self._sounds[name] = pygame.mixer.Sound(
                str(sound_path)
            )

    def apply_settings(self) -> None:
        """Apply the current music and sound-effects volumes."""
        pygame.mixer.music.set_volume(
            self._settings.music_volume
        )

        for sound in self._sounds.values():
            sound.set_volume(self._settings.sfx_volume)

    def start_music(self) -> None:
        """Play the background music continuously."""
        pygame.mixer.music.play(loops=-1)

    def stop_music(self) -> None:
        """Stop background music playback."""
        pygame.mixer.music.stop()

    def play_sound(self, name: str) -> None:
        """Play a registered sound effect by its name."""
        if name not in self._sounds:
            raise ValueError(
                f"Unknown sound effect: {name}"
            )

        self._sounds[name].play()
