
"""Tests for the score submission screen."""

import pygame
import pytest

from unittest.mock import patch

from bartending_game.presentation.assets import AssetManager
from bartending_game.application.states.base import GameState
from bartending_game.application.states.score_submission import (
    ScoreSubmissionState,
)


@pytest.fixture
def pygame_ready():
    """Initialize the Pygame font module for graphical tests."""
    pygame.font.init()

    yield

    pygame.font.quit()


@pytest.fixture
def assets(pygame_ready) -> AssetManager:
    """Create an asset manager for graphical submission tests."""
    return AssetManager()


@pytest.fixture
def submission_callbacks() -> tuple[
    list[tuple[str, int]],
    list[str],
]:
    """Collect submitted scores and skip notifications."""
    return [], []


@pytest.fixture
def submission_state(
    submission_callbacks: tuple[list[tuple[str, int]], list[str]],
) -> ScoreSubmissionState:
    """Create a score submission state with tracked callbacks."""
    submissions, skips = submission_callbacks

    return ScoreSubmissionState(
        score=3650,
        on_submit=lambda name, score: submissions.append(
            (name, score)
        ),
        on_skip=lambda: skips.append("skipped"),
    )


def send_key(
    state: ScoreSubmissionState,
    key: int,
    unicode: str = "",
) -> None:
    """Simulate a keyboard input event."""
    event = pygame.event.Event(
        pygame.KEYDOWN,
        key=key,
        unicode=unicode,
    )
    state.handle_event(event)


def test_submission_state_implements_game_state(
    submission_state: ScoreSubmissionState,
) -> None:
    """The submission screen follows the application state interface."""
    assert isinstance(submission_state, GameState)


def test_initial_score_and_name(
    submission_state: ScoreSubmissionState,
) -> None:
    """The screen begins with the completed score and an empty name."""
    assert submission_state.score == 3650
    assert submission_state.name == ""


@pytest.mark.parametrize(
    "invalid_score",
    [None, True, False, -1, 1.5, "100"],
)
def test_invalid_scores_rejected(
    invalid_score: object,
) -> None:
    """Invalid scores cannot initialize the submission screen."""
    with pytest.raises((TypeError, ValueError)):
        ScoreSubmissionState(
            score=invalid_score,  # type: ignore[arg-type]
            on_submit=lambda name, score: None,
            on_skip=lambda: None,
        )


def test_character_input(
    submission_state: ScoreSubmissionState,
) -> None:
    """Printable characters are added to the player's name."""
    send_key(submission_state, pygame.K_a, "A")
    send_key(submission_state, pygame.K_b, "b")
    send_key(submission_state, pygame.K_c, "c")

    assert submission_state.name == "Abc"


def test_backspace_removes_character(
    submission_state: ScoreSubmissionState,
) -> None:
    """Backspace removes the most recently entered character."""
    send_key(submission_state, pygame.K_a, "A")
    send_key(submission_state, pygame.K_b, "b")
    send_key(submission_state, pygame.K_BACKSPACE)

    assert submission_state.name == "A"


def test_name_length_limit(
    submission_state: ScoreSubmissionState,
) -> None:
    """Names cannot exceed the maximum allowed length."""
    for _ in range(30):
        send_key(submission_state, pygame.K_a, "A")

    assert len(submission_state.name) == 24


def test_enter_submits_valid_name(
    submission_state: ScoreSubmissionState,
    submission_callbacks: tuple[list[tuple[str, int]], list[str]],
) -> None:
    """Enter submits the entered name and final score."""
    submissions, _ = submission_callbacks

    for character in "Alex":
        send_key(submission_state, ord(character.lower()), character)

    send_key(submission_state, pygame.K_RETURN)

    assert submissions == [("Alex", 3650)]


def test_whitespace_name_is_not_submitted(
    submission_state: ScoreSubmissionState,
    submission_callbacks: tuple[list[tuple[str, int]], list[str]],
) -> None:
    """Names containing only whitespace cannot be submitted."""
    submissions, _ = submission_callbacks

    send_key(submission_state, pygame.K_SPACE, " ")
    send_key(submission_state, pygame.K_SPACE, " ")
    send_key(submission_state, pygame.K_RETURN)

    assert submissions == []


def test_name_is_trimmed_before_submission(
    submission_state: ScoreSubmissionState,
    submission_callbacks: tuple[list[tuple[str, int]], list[str]],
) -> None:
    """Leading and trailing whitespace are removed."""
    submissions, _ = submission_callbacks

    for character in " Alex ":
        send_key(submission_state, ord(character.lower()), character)

    send_key(submission_state, pygame.K_RETURN)

    assert submissions == [("Alex", 3650)]


def test_escape_skips_submission(
    submission_state: ScoreSubmissionState,
    submission_callbacks: tuple[list[tuple[str, int]], list[str]],
) -> None:
    """Escape invokes the skip callback."""
    _, skips = submission_callbacks

    send_key(submission_state, pygame.K_ESCAPE)

    assert skips == ["skipped"]


def test_non_keyboard_events_are_ignored(
    submission_state: ScoreSubmissionState,
) -> None:
    """Unrelated events do not modify the name."""
    event = pygame.event.Event(pygame.MOUSEMOTION, pos=(10, 10))

    submission_state.handle_event(event)

    assert submission_state.name == ""


def test_update_preserves_name(
    submission_state: ScoreSubmissionState,
) -> None:
    """Frame updates do not modify player input."""
    send_key(submission_state, pygame.K_a, "A")

    submission_state.update(1.0)

    assert submission_state.name == "A"


def test_submission_only_occurs_once(
    submission_state,
    submission_callbacks,
):
    """Repeated Enter presses cannot submit duplicate scores."""
    submissions, skips = submission_callbacks

    send_key(submission_state, pygame.K_a, "A")
    send_key(submission_state, pygame.K_RETURN)
    send_key(submission_state, pygame.K_RETURN)
    send_key(submission_state, pygame.K_ESCAPE)

    assert submissions == [("A", 3650)]
    assert skips == []


def test_skip_only_occurs_once(
    submission_state,
    submission_callbacks,
):
    """Repeated Escape presses cannot trigger multiple skips."""
    submissions, skips = submission_callbacks

    send_key(submission_state, pygame.K_ESCAPE)
    send_key(submission_state, pygame.K_ESCAPE)
    send_key(submission_state, pygame.K_a, "A")
    send_key(submission_state, pygame.K_RETURN)

    assert skips == ["skipped"]
    assert submissions == []
    assert submission_state.name == ""


def test_multicharacter_input_respects_name_limit(
    submission_state,
):
    """A single input event cannot exceed the name limit."""
    send_key(
        submission_state,
        pygame.K_a,
        "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
    )

    assert submission_state.name == "ABCDEFGHIJKLMNOPQRSTUVWX"
    assert len(submission_state.name) == 24


def test_numpad_enter_submits_name(
    submission_state,
    submission_callbacks,
):
    """Numeric keypad Enter also submits a valid name."""
    submissions, _ = submission_callbacks

    send_key(submission_state, pygame.K_a, "A")
    send_key(submission_state, pygame.K_KP_ENTER)

    assert submissions == [("A", 3650)]


def test_render_displays_score_and_name(
    submission_state: ScoreSubmissionState,
    pygame_ready,
) -> None:
    """Rendering displays the final score and current player name."""
    surface = pygame.Surface((1280, 720))

    send_key(submission_state, pygame.K_a, "A")

    with patch.object(
        submission_state,
        "_draw_text",
    ) as draw_text:
        submission_state.render(surface)

    messages = [
        call.args[1]
        for call in draw_text.call_args_list
    ]

    assert "LEVEL COMPLETE!" in messages
    assert "Final Score: 3,650" in messages
    assert "A" in messages
    assert "1/24" in messages


def test_render_uses_background_asset(
    assets: AssetManager,
) -> None:
    """The graphical screen loads the shared background image."""
    state = ScoreSubmissionState(
        score=3650,
        on_submit=lambda name, score: None,
        on_skip=lambda: None,
        assets=assets,
    )

    surface = pygame.Surface((1280, 720))

    state.render(surface)

    assert state._background is not None


def test_save_button_submits_score(
    submission_state: ScoreSubmissionState,
    submission_callbacks: tuple[list[tuple[str, int]], list[str]],
) -> None:
    """Clicking Save Score submits the completed score."""
    submissions, skips = submission_callbacks

    send_key(submission_state, pygame.K_a, "A")

    event = pygame.event.Event(
        pygame.MOUSEBUTTONDOWN,
        button=1,
        pos=submission_state.SAVE_RECT.center,
    )

    submission_state.handle_event(event)

    assert submissions == [("A", 3650)]
    assert skips == []


def test_skip_button_discards_submission(
    submission_state: ScoreSubmissionState,
    submission_callbacks: tuple[list[tuple[str, int]], list[str]],
) -> None:
    """Clicking Skip invokes the skip callback without saving."""
    submissions, skips = submission_callbacks

    event = pygame.event.Event(
        pygame.MOUSEBUTTONDOWN,
        button=1,
        pos=submission_state.SKIP_RECT.center,
    )

    submission_state.handle_event(event)

    assert submissions == []
    assert skips == ["skipped"]


def test_skip_after_completed_submission_is_ignored(
    submission_state: ScoreSubmissionState,
    submission_callbacks: tuple[list[tuple[str, int]], list[str]],
) -> None:
    """Skipping directly after submission cannot trigger a callback."""
    submissions, skips = submission_callbacks

    send_key(submission_state, pygame.K_a, "A")
    submission_state.submit()
    submission_state.skip()

    assert submissions == [("A", 3650)]
    assert skips == []


def test_non_string_character_is_ignored(
    submission_state: ScoreSubmissionState,
) -> None:
    """Invalid character types cannot modify the player name."""
    submission_state._append_character(123)

    assert submission_state.name == ""


def test_empty_and_nonprintable_characters_are_ignored(
    submission_state: ScoreSubmissionState,
) -> None:
    """Empty and nonprintable input cannot modify the player name."""
    send_key(submission_state, pygame.K_a, "")
    send_key(submission_state, pygame.K_RETURN, "\n")

    assert submission_state.name == ""


def test_render_displays_save_error(
    submission_state: ScoreSubmissionState,
    pygame_ready,
) -> None:
    """Rendering includes the error message after a failed save."""
    surface = pygame.Surface((1280, 720))

    submission_state.show_save_error(
        "Unable to save score. Retry or skip."
    )

    with patch.object(
        submission_state,
        "_draw_text",
    ) as draw_text:
        submission_state.render(surface)

    messages = [
        call.args[1]
        for call in draw_text.call_args_list
    ]

    assert "Unable to save score. Retry or skip." in messages
