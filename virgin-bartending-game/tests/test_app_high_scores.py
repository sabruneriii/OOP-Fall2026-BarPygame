
"""Integration tests for GameApp high-score navigation."""

from pathlib import Path
from unittest.mock import Mock, patch

import pygame
import pytest

from bartending_game.application.states.gameplay import GameplayState
from bartending_game.application.states.score_submission import (
    ScoreSubmissionState,
)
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
    instance.assets.get_scaled_image.side_effect = (
        lambda path, size: pygame.Surface(size)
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


def test_submitted_score_is_saved_locally(
    app,
    tmp_path: Path,
) -> None:
    """Submitting a score persists it in the local leaderboard."""
    score_path = tmp_path / "high_scores.json"
    app.high_scores = HighScoreStore(score_path)

    app.open_score_submission(3650)

    assert isinstance(app.current_state, ScoreSubmissionState)

    submission = app.current_state

    submission._name = "Alex"
    submission.submit()

    entries = HighScoreStore(score_path).load()

    assert len(entries) == 1
    assert entries[0].name == "Alex"
    assert entries[0].score == 3650

    assert score_path.exists()
    assert isinstance(app.current_state, HighScoresState)


def test_skipping_score_submission_does_not_save(
    app,
    tmp_path: Path,
) -> None:
    """Skipping submission leaves the local leaderboard unchanged."""
    score_path = tmp_path / "high_scores.json"
    app.high_scores = HighScoreStore(score_path)

    app.open_score_submission(3650)

    assert isinstance(app.current_state, ScoreSubmissionState)

    app.current_state.skip()

    assert not score_path.exists()
    assert HighScoreStore(score_path).load() == []
    assert isinstance(app.current_state, HighScoresState)


def test_score_submission_cannot_be_saved_twice(
    app,
    tmp_path: Path,
) -> None:
    """Repeated submission attempts cannot create duplicate scores."""
    score_path = tmp_path / "high_scores.json"
    app.high_scores = HighScoreStore(score_path)

    app.open_score_submission(3650)

    assert isinstance(app.current_state, ScoreSubmissionState)

    submission = app.current_state
    submission._name = "Alex"

    submission.submit()
    submission.submit()

    entries = HighScoreStore(score_path).load()

    assert len(entries) == 1
    assert entries[0].name == "Alex"
    assert entries[0].score == 3650
    assert isinstance(app.current_state, HighScoresState)


def test_complete_game_and_save_high_score(
    app,
    tmp_path: Path,
) -> None:
    """Completing gameplay saves a named score to the leaderboard."""
    score_path = tmp_path / "high_scores.json"
    app.high_scores = HighScoreStore(score_path)

    # Start Level 1.
    app.open_gameplay()

    assert isinstance(app.current_state, GameplayState)

    gameplay = app.current_state

    recipes = (
        ("stemmed", "red", "orange_peel"),
        ("martini", "blue", "orange_peel"),
        ("martini", "yellow", "cherry_slice"),
    )

    # Complete every customer order without mistakes.
    for recipe in recipes:
        for option in recipe:
            gameplay.select_option(option)

    # Completing the level opens name entry.
    assert gameplay.total_score == 3900
    assert isinstance(app.current_state, ScoreSubmissionState)

    submission = app.current_state
    assert submission.score == 3900

    # Simulate typing the player's name.
    for character in "Alex":
        event = pygame.event.Event(
            pygame.KEYDOWN,
            key=ord(character.lower()),
            unicode=character,
        )
        submission.handle_event(event)

    # Submit using Enter.
    submission.handle_event(
        pygame.event.Event(
            pygame.KEYDOWN,
            key=pygame.K_RETURN,
            unicode="\r",
        )
    )

    # Verify that the application opens the leaderboard.
    assert isinstance(app.current_state, HighScoresState)

    # Load the JSON file using a separate store instance.
    entries = HighScoreStore(score_path).load()

    assert len(entries) == 1
    assert entries[0].name == "Alex"
    assert entries[0].score == 3900
    assert score_path.exists()


def test_corrupted_leaderboard_allows_retry(
    app: GameApp,
    tmp_path: Path,
) -> None:
    """A failed save preserves the player's name and allows retry."""
    score_path = tmp_path / "high_scores.json"
    score_path.write_text("{invalid json", encoding="utf-8")

    app.high_scores = HighScoreStore(score_path)
    app.open_score_submission(3650)

    assert isinstance(app.current_state, ScoreSubmissionState)

    submission = app.current_state
    submission._name = "Alex"

    # Saving should fail without leaving the submission screen.
    submission.submit()

    assert app.current_state is submission
    assert submission.name == "Alex"
    assert submission.score == 3650
    assert submission._error_message == (
        "Unable to save score. Retry or skip."
    )

    # A failed save must not overwrite the corrupted file.
    assert score_path.read_text(encoding="utf-8") == "{invalid json"

    # Simulate repairing the local leaderboard file.
    score_path.write_text(
        '{"version": 1, "scores": []}',
        encoding="utf-8",
    )

    # Retry the same submission.
    submission.submit()

    assert isinstance(app.current_state, HighScoresState)

    entries = HighScoreStore(score_path).load()

    assert entries == [ScoreEntry("Alex", 3650)]


def test_filesystem_error_allows_retry(
    app: GameApp,
    tmp_path: Path,
) -> None:
    """A filesystem save failure preserves score entry for retry."""
    score_path = tmp_path / "high_scores.json"
    app.high_scores = HighScoreStore(score_path)

    app.open_score_submission(3650)

    assert isinstance(app.current_state, ScoreSubmissionState)

    submission = app.current_state
    submission._name = "Alex"

    # Simulate a filesystem error when saving.
    with patch.object(
        app.high_scores,
        "record",
        side_effect=OSError("Permission denied"),
    ) as record:
        submission.submit()
        record.assert_called_once_with(ScoreEntry("Alex", 3650))

    # The player should remain on the submission screen.
    assert app.current_state is submission
    assert submission.name == "Alex"
    assert submission.score == 3650
    assert submission._error_message == (
        "Unable to save score. Retry or skip."
    )

    # The failed operation must not create a leaderboard file.
    assert not score_path.exists()

    # Once the simulated error is removed, retry normally.
    submission.submit()

    assert isinstance(app.current_state, HighScoresState)

    entries = HighScoreStore(score_path).load()

    assert entries == [ScoreEntry("Alex", 3650)]
