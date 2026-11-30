
"""Persistent JSON storage for the game's high-score leaderboard."""

import json
import os
import tempfile
from pathlib import Path
from typing import Any

from bartending_game.models.high_score import ScoreEntry


class HighScoreStore:
    """Load, rank, and persist the ten highest game scores."""

    MAX_ENTRIES = 10
    FORMAT_VERSION = 1

    def __init__(self, path: Path | None = None) -> None:
        """Choose the local high-score file."""
        if path is None:
            project_root = Path(__file__).resolve().parents[2]
            path = project_root / "data" / "high_scores.json"

        self._path = path

    def load(self) -> list[ScoreEntry]:
        """Load validated scores in descending order."""
        if not self._path.exists():
            return []

        raw_data = self._read_json()
        raw_scores = self._validate_document(raw_data)

        entries = [
            self._parse_entry(item)
            for item in raw_scores
        ]

        entries.sort(
            key=lambda entry: entry.score,
            reverse=True,
        )

        return entries[:self.MAX_ENTRIES]

    def _read_json(self) -> Any:
        """Read and decode the high-score JSON document."""
        try:
            return json.loads(
                self._path.read_text(encoding="utf-8")
            )
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            raise ValueError(
                "High-score file contains invalid JSON data."
            ) from exc

    def _validate_document(self, raw_data: Any) -> list[Any]:
        """Validate the document version and scores collection."""
        if not isinstance(raw_data, dict):
            raise ValueError(
                "High-score data must be a JSON object."
            )

        if (
            type(raw_data.get("version")) is not int
            or raw_data["version"] != self.FORMAT_VERSION
        ):
            raise ValueError(
                "Unsupported high-score file version."
            )

        raw_scores = raw_data.get("scores")

        if not isinstance(raw_scores, list):
            raise ValueError(
                "High-score data must contain a scores list."
            )

        return raw_scores

    @staticmethod
    def _parse_entry(item: Any) -> ScoreEntry:
        """Convert a JSON object into a validated score entry."""
        if not isinstance(item, dict):
            raise ValueError(
                "Each high-score entry must be an object."
            )

        if set(item) != {"name", "score"}:
            raise ValueError(
                "High-score entry has unexpected fields."
            )

        try:
            return ScoreEntry(
                name=item["name"],
                score=item["score"],
            )
        except (TypeError, ValueError) as exc:
            raise ValueError(
                "High-score file contains an invalid entry."
            ) from exc

    def record(self, entry: ScoreEntry) -> list[ScoreEntry]:
        """Add a score, persist the leaderboard, and return it."""
        if not isinstance(entry, ScoreEntry):
            raise TypeError("Expected a ScoreEntry instance.")

        entries = self.load()
        entries.append(entry)

        entries.sort(
            key=lambda item: item.score,
            reverse=True,
        )

        entries = entries[:self.MAX_ENTRIES]

        self._save(entries)

        return entries

    def _save(self, entries: list[ScoreEntry]) -> None:
        """Write the leaderboard using an atomic file replacement."""
        self._path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        payload = {
            "version": self.FORMAT_VERSION,
            "scores": [
                {
                    "name": entry.name,
                    "score": entry.score,
                }
                for entry in entries
            ],
        }

        temporary_path: Path | None = None

        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=self._path.parent,
                prefix=".high_scores_",
                suffix=".tmp",
                delete=False,
            ) as temporary_file:
                temporary_path = Path(temporary_file.name)

                json.dump(
                    payload,
                    temporary_file,
                    indent=2,
                )
                temporary_file.write("\n")

            os.replace(temporary_path, self._path)

        finally:
            if temporary_path is not None:
                temporary_path.unlink(missing_ok=True)
