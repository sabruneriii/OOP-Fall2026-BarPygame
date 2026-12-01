
"""Tests for the abstract scoring strategy interface."""

import pytest

from bartending_game.scoring.strategy import ScoringStrategy


def test_scoring_strategy_is_abstract() -> None:
    """The abstract scoring strategy cannot be instantiated."""
    with pytest.raises(TypeError):
        ScoringStrategy()


def test_incomplete_scoring_strategy_is_abstract() -> None:
    """Subclasses must implement calculate_score."""

    class IncompleteScoringStrategy(ScoringStrategy):
        """A subclass without a scoring implementation."""

    with pytest.raises(TypeError):
        IncompleteScoringStrategy()


def test_concrete_scoring_strategy_can_calculate() -> None:
    """A concrete strategy can implement the scoring contract."""

    class TestScoringStrategy(ScoringStrategy):
        """Simple concrete implementation for testing."""

        def calculate_score(
            self,
            mistakes: int,
            elapsed_seconds: float,
        ) -> int:
            """Return a predictable score for testing."""
            return 1000 - mistakes * 100

    strategy = TestScoringStrategy()

    assert strategy.calculate_score(
        mistakes=2,
        elapsed_seconds=10.0,
    ) == 800
