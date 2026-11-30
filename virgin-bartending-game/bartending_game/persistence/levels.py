
"""Load predefined bartending levels from JSON files."""

import json
import re

from pathlib import Path
from typing import Any

from bartending_game.models.level import LevelConfig, LevelOrder


class LevelLoader:
    """Read and validate deterministic level configurations."""

    DEFAULT_DIRECTORY = (
        Path(__file__).resolve().parents[2]
        / "data"
        / "levels"
    )

    def __init__(
        self,
        directory: Path | None = None,
    ) -> None:
        """Configure the directory containing level files."""
        self._directory = (
            directory
            if directory is not None
            else self.DEFAULT_DIRECTORY
        )

    def load(self, level_id: str) -> LevelConfig:
        """Load a predefined level by its identifier."""
        if not isinstance(level_id, str):
            raise TypeError("level_id must be a string.")

        if re.fullmatch(r"[a-z0-9_]+", level_id) is None:
            raise ValueError("Invalid level identifier.")

        path = self._directory / f"{level_id}.json"

        with path.open("r", encoding="utf-8") as file:
            data: Any = json.load(file)

        if not isinstance(data, dict):
            raise ValueError(
                "Level configuration must be a JSON object."
            )

        try:
            raw_orders = data["orders"]

            if not isinstance(raw_orders, list):
                raise ValueError(
                    "Level orders must be a JSON array."
                )

            orders = tuple(
                LevelOrder(
                    customer_id=order["customer_id"],
                    drink_id=order["drink_id"],
                )
                for order in raw_orders
            )

            level = LevelConfig(
                level_id=data["level_id"],
                name=data["name"],
                time_limit_seconds=data["time_limit_seconds"],
                orders=orders,
            )

        except (KeyError, TypeError, ValueError) as error:
            raise ValueError(
                "Invalid level configuration."
            ) from error

        if level.level_id != level_id:
            raise ValueError(
                "Level identifier does not match filename."
            )

        return level
