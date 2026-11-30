
"""Integration tests for GameApp high-score navigation."""

from pathlib import Path
from unittest.mock import Mock, patch

import pygame
import pytest

from bartending_game import config
from bartending_game.application.app import GameApp
from bartending_game.application.states.high_scores import HighScoresState
from bartending_game.models.high_score import ScoreEntry
from bartending_game.persistence.high_scores import HighScoreStore
from bartending_game.presentation.assets import AssetManager
from bartending_game.presentation.audio import AudioManager


@pytest.fixture
def app(tmp_path: Path) -> GameApp:
    """Build an isolated app with temporary high-score storage."""
    instance = GameApp.__new__(GameApp)

    instance.assets = Mock(spec=AssetManager)
    instance.assets.get_scaled_image.return_value = (
        pygame.Surface(config.WINDOW_SIZE)
    )

    instance.high_scores = HighScoreStore(
        tmp_path / "high_scores.json"
    )
    instance.audio = Mock(spec=AudioManager)
    instance.current_state = Mock()

    return instance


def test_open_high_scores_changes_state(
    app: GameApp,
) -> None:
    """Opening High Scores activates the leaderboard state."""
    app.open_high_scores()

    assert isinstance(app.current_state, HighScoresState)


def test_open_high_scores_uses_shared_store(
    app: GameApp,
) -> None:
    """The leaderboard displays entries from the app's store."""
    app.high_scores.record(ScoreEntry("Player", 1500))

    app.open_high_scores()

    assert isinstance(app.current_state, HighScoresState)
    assert app.current_state._entries == [
        ScoreEntry("Player", 1500),
    ]


def test_back_returns_to_main_menu(
    app: GameApp,
) -> None:
    """The leaderboard's Back callback returns to the menu."""
    main_menu = Mock()

    with patch.object(
        app,
        "_create_main_menu",
        return_value=main_menu,
    ):
        app.open_high_scores()

        app.handle_event(
            pygame.event.Event(
                pygame.KEYDOWN,
                {"key": pygame.K_ESCAPE},
            )
        )

    assert app.current_state is main_menu


def test_back_button_plays_ui_sound(
    app: GameApp,
) -> None:
    """Clicking the leaderboard's Back button plays UI audio."""
    main_menu = Mock()

    with patch.object(
        app,
        "_create_main_menu",
        return_value=main_menu,
    ):
        app.open_high_scores()

        app.handle_event(
            pygame.event.Event(
                pygame.MOUSEBUTTONDOWN,
                {
                    "button": 1,
                    "pos": HighScoresState.BACK_RECT.center,
                },
            )
        )

    assert app.current_state is main_menu
    assert app.audio is not None
    app.audio.play_sound.assert_called_once_with("ui_click")


def test_scores_reload_when_screen_reopens(
    app: GameApp,
) -> None:
    """Reopening the screen reloads newly saved scores."""
    app.open_high_scores()

    first_state = app.current_state
    assert isinstance(first_state, HighScoresState)
    assert first_state._entries == []

    app.high_scores.record(ScoreEntry("Player", 900))
    app.open_high_scores()

    assert isinstance(app.current_state, HighScoresState)
    assert app.current_state is not first_state
    assert app.current_state._entries == [
        ScoreEntry("Player", 900),
    ]
