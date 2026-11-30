
"""Tests for the validated high-score entry model."""

import pytest
from hypothesis import given, strategies as st

from bartending_game.models.high_score import ScoreEntry


def test_valid_entry() -> None:
    """A valid player name and score are preserved."""
    entry = ScoreEntry("Player", 1500)

    assert entry.name == "Player"
    assert entry.score == 1500


def test_name_whitespace_is_trimmed() -> None:
    """Leading and trailing spaces are removed."""
    entry = ScoreEntry("  Player One  ", 500)

    assert entry.name == "Player One"


@pytest.mark.parametrize("name", ["", " ", "\t\n"])
def test_blank_name_rejected(name: str) -> None:
    """Empty or whitespace-only names are invalid."""
    with pytest.raises(ValueError):
        ScoreEntry(name, 100)


def test_name_length_limit() -> None:
    """Player names have a defined maximum length."""
    valid_name = "A" * ScoreEntry.MAX_NAME_LENGTH
    invalid_name = valid_name + "B"

    assert ScoreEntry(valid_name, 100).name == valid_name

    with pytest.raises(ValueError):
        ScoreEntry(invalid_name, 100)


@pytest.mark.parametrize("name", [None, 123, True])
def test_invalid_name_type(name: object) -> None:
    """Non-string names are rejected."""
    with pytest.raises(TypeError):
        ScoreEntry(name, 100)  # type: ignore[arg-type]


@pytest.mark.parametrize("score", [-1, -100])
def test_negative_score_rejected(score: int) -> None:
    """Scores cannot be negative."""
    with pytest.raises(ValueError):
        ScoreEntry("Player", score)


@pytest.mark.parametrize("score", [1.5, "100", None, True])
def test_noninteger_score_rejected(score: object) -> None:
    """Scores must be integers, excluding booleans."""
    with pytest.raises(TypeError):
        ScoreEntry("Player", score)  # type: ignore[arg-type]


def test_zero_score_is_valid() -> None:
    """Completing a session with zero points is valid."""
    assert ScoreEntry("Player", 0).score == 0


def test_entries_are_immutable() -> None:
    """Completed scores cannot be changed in place."""
    from dataclasses import FrozenInstanceError

    entry = ScoreEntry("Player", 100)

    with pytest.raises(FrozenInstanceError):
        entry.score = 200  # type: ignore[misc]


@given(
    score=st.integers(min_value=0, max_value=1_000_000),
)
def test_valid_score_property(score: int) -> None:
    """Generated nonnegative integer scores remain valid."""
    entry = ScoreEntry("Player", score)

    assert entry.score == score
