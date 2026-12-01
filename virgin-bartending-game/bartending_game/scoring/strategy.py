
"""Abstract interface for drink scoring strategies."""

from abc import ABC, abstractmethod


class ScoringStrategy(ABC):
    """Define how a completed drink receives a score."""

    @abstractmethod
    def calculate_score(
        self,
        mistakes: int,
        elapsed_seconds: float,
    ) -> int:
        """Calculate points earned for one completed drink."""
