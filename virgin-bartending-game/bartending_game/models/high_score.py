
"""Validated high-score entry for a completed game session."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ScoreEntry:
    """Represent one player's completed-session score."""

    name: str
    score: int

    MAX_NAME_LENGTH = 24

    def __post_init__(self) -> None:
        """Validate and normalize score information."""
        if not isinstance(self.name, str):
            raise TypeError("Player name must be a string.")

        normalized_name = self.name.strip()

        if not normalized_name:
            raise ValueError("Player name cannot be empty.")

        if len(normalized_name) > self.MAX_NAME_LENGTH:
            raise ValueError("Player name is too long.")

        if isinstance(self.score, bool) or not isinstance(
            self.score, int
        ):
            raise TypeError("Score must be an integer.")

        if self.score < 0:
            raise ValueError("Score cannot be negative.")

        object.__setattr__(
            self,
            "name",
            normalized_name,
        )
