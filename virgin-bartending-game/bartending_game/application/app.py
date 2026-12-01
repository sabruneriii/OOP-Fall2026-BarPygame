
"""Main Pygame application and state management."""

import pygame

from bartending_game.models.high_score import ScoreEntry
from bartending_game.application.states.score_submission import (
    ScoreSubmissionState,
)
from bartending_game.application.states.gameplay import GameplayState
from bartending_game.gameplay.session import GameSession
from bartending_game.persistence.levels import LevelLoader
from bartending_game.application.states.level_select import LevelSelectState
from bartending_game.application.states.high_scores import HighScoresState
from bartending_game.persistence.high_scores import HighScoreStore
from bartending_game.presentation.audio import AudioManager
from bartending_game.application.states.settings import SettingsState
from bartending_game.models.settings import GameSettings
from bartending_game.presentation.assets import AssetManager
from bartending_game import config
from bartending_game.application.states.base import GameState
from bartending_game.application.states.main_menu import MainMenuState


class GameApp:
    """Manage the Pygame lifecycle and active application state."""

    def __init__(self) -> None:
        """Initialize Pygame and activate the initial state."""
        pygame.init()

        self.screen = pygame.display.set_mode(config.WINDOW_SIZE)
        pygame.display.set_caption(config.GAME_TITLE)

        self.clock = pygame.time.Clock()
        self.running = True

        self.assets = AssetManager()
        self.settings = GameSettings()
        self.high_scores = HighScoreStore()

        self.audio: AudioManager | None = self._initialize_audio()

        self.current_state: GameState = self._create_main_menu()

    def change_state(self, next_state: GameState) -> None:
        """Replace the currently active application state."""
        self.current_state = next_state

    def quit(self) -> None:
        """Request that the application stop running."""
        self.running = False

    def handle_event(self, event: pygame.event.Event) -> None:
        """Handle window-close events and delegate other input."""
        if event.type == pygame.QUIT:
            self.quit()
            return

        self.current_state.handle_event(event)

    def update(self, dt: float) -> None:
        """Update the currently active state."""
        self.current_state.update(dt)

    def render(self) -> None:
        """Render the active state and update the display."""
        self.current_state.render(self.screen)
        pygame.display.flip()

    def run(self) -> None:
        """Execute the main application loop."""
        try:
            while self.running:
                dt = self.clock.tick(config.TARGET_FPS) / 1000.0

                for event in pygame.event.get():
                    self.handle_event(event)

                    if not self.running:
                        break

                if not self.running:
                    break

                self.update(dt)
                self.render()
        finally:
            try:
                if self.audio is not None:
                    self.audio.stop_music()
            finally:
                pygame.quit()

    def _create_main_menu(self) -> MainMenuState:
        """Construct the menu using shared application services."""
        return MainMenuState(
            assets=self.assets,
            on_play=self.open_level_select,
            on_settings=self.open_settings,
            on_high_scores=self.open_high_scores,
            on_exit=self.quit,
            on_ui_click=self._play_ui_click,
        )

    def open_settings(self) -> None:
        """Transition from the current screen to Settings."""
        self.change_state(
            SettingsState(
                assets=self.assets,
                settings=self.settings,
                on_back=self.open_main_menu,
                on_audio_change=self._apply_audio_settings,
                on_ui_click=self._play_ui_click,
            )
        )

    def open_level_select(self) -> None:
        """Transition to the level selection screen."""
        self.change_state(
            LevelSelectState(
                assets=self.assets,
                on_level_one=self.open_gameplay,
                on_back=self.open_main_menu,
                on_ui_click=self._play_ui_click,
            )
        )

    def open_gameplay(self) -> None:
        """Create a fresh Level 1 gameplay session."""
        level = LevelLoader().load("level_1")
        session = GameSession(level)

        self.change_state(
            GameplayState(
                assets=self.assets,
                session=session,
                on_back=self.open_level_select,
                on_ui_click=self._play_ui_click,
                on_game_sound=self._play_game_sound,
                on_level_complete=self.open_score_submission,
            )
        )

    def open_score_submission(self, score: int) -> None:
        """Open player-name entry after completing a level."""
        self.change_state(
            ScoreSubmissionState(
                score=score,
                on_submit=self._submit_score,
                on_skip=self.open_high_scores,
                assets=self.assets,
            )
        )

    def open_main_menu(self) -> None:
        """Return to the main menu without losing settings."""
        self.change_state(self._create_main_menu())

    def open_high_scores(self) -> None:
        """Open the leaderboard using the shared score store."""
        self.change_state(
            HighScoresState(
                assets=self.assets,
                store=self.high_scores,
                on_back=self.open_main_menu,
                on_ui_click=self._play_ui_click,
            )
        )

    def _initialize_audio(self) -> AudioManager | None:
        """Start audio when the Pygame mixer is available."""
        if pygame.mixer.get_init() is None:
            print(
                "WARNING: Pygame audio mixer is unavailable. "
                "The game will run without sound."
            )
            return None

        audio = AudioManager(self.settings)
        audio.start_music()
        return audio

    def _apply_audio_settings(self) -> None:
        """Synchronize current settings with the audio mixer."""
        if self.audio is not None:
            self.audio.apply_settings()

    def _play_ui_click(self) -> None:
        """Play the menu selection sound when audio is available."""
        if self.audio is not None:
            self.audio.play_sound("ui_click")

    def _play_game_sound(self, sound_name: str) -> None:
        """Play a gameplay effect when audio is available."""
        if self.audio is not None:
            self.audio.play_sound(sound_name)

    def _submit_score(self, name: str, score: int) -> None:
        """Save a completed score or report a recoverable failure."""
        entry = ScoreEntry(name=name, score=score)

        try:
            self.high_scores.record(entry)
        except (OSError, ValueError):
            if isinstance(self.current_state, ScoreSubmissionState):
                self.current_state.show_save_error(
                    "Unable to save score. Retry or skip."
                )
            return

        self.open_high_scores()
