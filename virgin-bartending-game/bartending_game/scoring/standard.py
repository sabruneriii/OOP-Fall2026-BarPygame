
"""Standard scoring strategy for completed drink orders."""

import math

from bartending_game.scoring.strategy import ScoringStrategy


class StandardScoringStrategy(ScoringStrategy):
    """Calculate scores using accuracy and preparation speed."""

    BASE_POINTS = 1000
    MISTAKE_PENALTY = 100
    MAX_SPEED_BONUS = 300
    SPEED_PENALTY_PER_SECOND = 5

    def calculate_score(
        self,
        mistakes: int,
        elapsed_seconds: float,
    ) -> int:
        """Return a nonnegative score for a completed drink."""
        if type(mistakes) is not int:
            raise TypeError("Mistakes must be an integer.")

        if mistakes < 0:
            raise ValueError("Mistakes cannot be negative.")

        if (
            isinstance(elapsed_seconds, bool)
            or not isinstance(elapsed_seconds, (int, float))
        ):
            raise TypeError("Elapsed time must be numeric.")

        if not math.isfinite(elapsed_seconds):
            raise ValueError("Elapsed time must be finite.")

        if elapsed_seconds < 0:
            raise ValueError("Elapsed time cannot be negative.")

        rounded_seconds = math.ceil(elapsed_seconds)

        accuracy_points = max(
            0,
            self.BASE_POINTS - mistakes * self.MISTAKE_PENALTY,
        )

        speed_bonus = max(
            0,
            self.MAX_SPEED_BONUS
            - rounded_seconds * self.SPEED_PENALTY_PER_SECOND,
        )

        return accuracy_points + speed_bonus
