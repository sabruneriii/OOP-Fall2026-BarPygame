
"""Sprite paths for the selection-based bartending minigames."""

from types import MappingProxyType
from typing import Mapping

from bartending_game.gameplay.preparation import PreparationStage


OPTION_SPRITES: Mapping[
    PreparationStage, Mapping[str, str]
] = MappingProxyType({
    PreparationStage.GLASS: MappingProxyType({
        "stemmed": (
            "images/sprites/glassware/"
            "empty_stemmed_glass.png"
        ),
        "martini": (
            "images/sprites/glassware/"
            "empty_martini_glass.png"
        ),
    }),
    PreparationStage.LIQUID: MappingProxyType({
        "red": "images/sprites/ingredients/bottle_red.png",
        "blue": "images/sprites/ingredients/bottle_blue.png",
        "yellow": "images/sprites/ingredients/bottle_yellow.png",
    }),
    PreparationStage.GARNISH: MappingProxyType({
        "orange": "images/sprites/garnishes/orange.png",
        "orange_slice": (
            "images/sprites/garnishes/orange_slice.png"
        ),
        "orange_peel": (
            "images/sprites/garnishes/orange_peel.png"
        ),
        "cherry": "images/sprites/garnishes/cherry.png",
        "cherry_slice": (
            "images/sprites/garnishes/cherry_slice.png"
        ),
    }),
})


def get_option_sprite(
    stage: PreparationStage,
    option_id: str,
) -> str:
    """Return the sprite path for a valid selection option."""
    if not isinstance(stage, PreparationStage):
        raise TypeError("stage must be a PreparationStage.")

    if not isinstance(option_id, str):
        raise TypeError("option_id must be a string.")

    stage_sprites = OPTION_SPRITES.get(stage)

    if stage_sprites is None:
        raise ValueError("No sprites for this preparation stage.")

    try:
        return stage_sprites[option_id]
    except KeyError as exc:
        raise ValueError("Unknown sprite option.") from exc
