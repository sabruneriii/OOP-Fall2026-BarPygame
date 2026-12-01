
"""Tests for the standard drink scoring strategy."""

import math

import pytest

from bartending_game.scoring.standard import StandardScoringStrategy
from bartending_game.scoring.strategy import ScoringStrategy


@pytest.fixture
def strategy() -> StandardScoringStrategy:
    """Create a standard scoring strategy."""
    return StandardScoringStrategy()


def test_standard_strategy_implements_interface(
    strategy: StandardScoringStrategy,
) -> None:
    """The standard strategy follows the scoring contract."""
    assert isinstance(strategy, ScoringStrategy)


@pytest.mark.parametrize(
    "mistakes, elapsed_seconds, expected_score",
    [
        (0, 0.0, 1300),
        (0, 10.0, 1250),
        (1, 10.0, 1150),
        (2, 20.0, 1000),
        (5, 30.0, 650),
        (10, 60.0, 0),
        (0, 90.0, 1000),
        (0, 10.1, 1245),
        (0, 10.9, 1245),
        (0, 11.0, 1245),
        (0, 60.0, 1000),
        (0, 61.0, 1000),
        (11, 90.0, 0),
    ],
)
def test_score_calculation(
    strategy: StandardScoringStrategy,
    mistakes: int,
    elapsed_seconds: float,
    expected_score: int,
) -> None:
    """Scores follow the standard accuracy and speed formula."""
    assert strategy.calculate_score(
        mistakes=mistakes,
        elapsed_seconds=elapsed_seconds,
    ) == expected_score


@pytest.mark.parametrize(
    "mistakes",
    [-1, -5, -100],
)
def test_negative_mistakes_rejected(
    strategy: StandardScoringStrategy,
    mistakes: int,
) -> None:
    """Negative mistake counts are invalid."""
    with pytest.raises(ValueError):
        strategy.calculate_score(mistakes, 10.0)


@pytest.mark.parametrize(
    "mistakes",
    [None, True, False, 1.5, "2", [], {}],
)
def test_invalid_mistake_types_rejected(
    strategy: StandardScoringStrategy,
    mistakes: object,
) -> None:
    """Mistake counts must be actual integers."""
    with pytest.raises(TypeError):
        strategy.calculate_score(mistakes, 10.0)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    "elapsed_seconds",
    [-0.1, -10.0, -100.0],
)
def test_negative_elapsed_time_rejected(
    strategy: StandardScoringStrategy,
    elapsed_seconds: float,
) -> None:
    """Preparation time cannot be negative."""
    with pytest.raises(ValueError):
        strategy.calculate_score(0, elapsed_seconds)


@pytest.mark.parametrize(
    "elapsed_seconds",
    [math.nan, math.inf, -math.inf],
)
def test_nonfinite_elapsed_time_rejected(
    strategy: StandardScoringStrategy,
    elapsed_seconds: float,
) -> None:
    """NaN and infinite preparation times are invalid."""
    with pytest.raises(ValueError):
        strategy.calculate_score(0, elapsed_seconds)


@pytest.mark.parametrize(
    "elapsed_seconds",
    [None, True, False, "10", [], {}],
)
def test_invalid_elapsed_time_types_rejected(
    strategy: StandardScoringStrategy,
    elapsed_seconds: object,
) -> None:
    """Preparation time must be numeric and not boolean."""
    with pytest.raises(TypeError):
        strategy.calculate_score(
            0,
            elapsed_seconds,  # type: ignore[arg-type]
        )


def test_mistake_penalty_is_consistent(
    strategy: StandardScoringStrategy,
) -> None:
    """Each mistake subtracts the same amount of accuracy points."""
    scores = [
        strategy.calculate_score(mistakes, 20.0)
        for mistakes in range(5)
    ]

    for previous, current in zip(scores, scores[1:]):
        assert previous - current == 100


def test_score_never_negative(
    strategy: StandardScoringStrategy,
) -> None:
    """Large mistake counts and long times cannot produce negative scores."""
    assert strategy.calculate_score(100, 180.0) == 0


def test_calculation_does_not_retain_state(
    strategy: StandardScoringStrategy,
) -> None:
    """Scoring one drink does not change later calculations."""
    first = strategy.calculate_score(0, 10.0)

    strategy.calculate_score(5, 50.0)

    third = strategy.calculate_score(0, 10.0)

    assert first == third == 1250
