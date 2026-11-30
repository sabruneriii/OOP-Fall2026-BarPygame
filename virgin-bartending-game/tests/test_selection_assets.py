
"""Tests for the selection minigame sprite catalog."""

from pathlib import Path

import pytest

from bartending_game.gameplay.minigames.garnish import GarnishSelection
from bartending_game.gameplay.minigames.glass import GlassSelection
from bartending_game.gameplay.minigames.liquid import LiquidSelection
from bartending_game.gameplay.preparation import PreparationStage
from bartending_game.models.catalog import get_drink
from bartending_game.presentation.selection_assets import (
    OPTION_SPRITES,
    get_option_sprite,
)


ASSETS_DIRECTORY = (
    Path(__file__).resolve().parents[1] / "assets"
)


@pytest.mark.parametrize(
    "stage,option_id,expected_path",
    [
        (
            PreparationStage.GLASS,
            "stemmed",
            "images/sprites/glassware/empty_stemmed_glass.png",
        ),
        (
            PreparationStage.GLASS,
            "martini",
            "images/sprites/glassware/empty_martini_glass.png",
        ),
        (
            PreparationStage.LIQUID,
            "red",
            "images/sprites/ingredients/bottle_red.png",
        ),
        (
            PreparationStage.LIQUID,
            "blue",
            "images/sprites/ingredients/bottle_blue.png",
        ),
        (
            PreparationStage.LIQUID,
            "yellow",
            "images/sprites/ingredients/bottle_yellow.png",
        ),
        (
            PreparationStage.GARNISH,
            "orange",
            "images/sprites/garnishes/orange.png",
        ),
        (
            PreparationStage.GARNISH,
            "orange_slice",
            "images/sprites/garnishes/orange_slice.png",
        ),
        (
            PreparationStage.GARNISH,
            "orange_peel",
            "images/sprites/garnishes/orange_peel.png",
        ),
        (
            PreparationStage.GARNISH,
            "cherry",
            "images/sprites/garnishes/cherry.png",
        ),
        (
            PreparationStage.GARNISH,
            "cherry_slice",
            "images/sprites/garnishes/cherry_slice.png",
        ),
    ],
)
def test_option_sprite_paths(stage, option_id, expected_path):
    """Each selection option maps to its expected sprite."""
    assert get_option_sprite(stage, option_id) == expected_path


@pytest.mark.parametrize(
    "stage",
    [
        PreparationStage.GLASS,
        PreparationStage.LIQUID,
        PreparationStage.GARNISH,
    ],
)
def test_every_sprite_file_exists(stage):
    """Every configured selection sprite exists on disk."""
    for sprite_path in OPTION_SPRITES[stage].values():
        assert (ASSETS_DIRECTORY / sprite_path).is_file()


@pytest.mark.parametrize(
    "stage,selection_class",
    [
        (PreparationStage.GLASS, GlassSelection),
        (PreparationStage.LIQUID, LiquidSelection),
        (PreparationStage.GARNISH, GarnishSelection),
    ],
)
def test_minigame_options_match_sprite_catalog(
    stage,
    selection_class,
):
    """Each minigame exposes exactly the mapped sprite options."""
    minigame = selection_class(get_drink("drink_1"))

    assert set(minigame.available_options()) == set(
        OPTION_SPRITES[stage]
    )


@pytest.mark.parametrize(
    "stage",
    [
        PreparationStage.GLASS,
        PreparationStage.LIQUID,
        PreparationStage.GARNISH,
    ],
)
def test_sprite_mappings_are_immutable(stage):
    """Individual stage mappings cannot be modified."""
    with pytest.raises(TypeError):
        OPTION_SPRITES[stage]["new_option"] = "new_sprite.png"


def test_outer_sprite_mapping_is_immutable():
    """The catalog cannot gain or replace a stage mapping."""
    with pytest.raises(TypeError):
        OPTION_SPRITES[PreparationStage.COMPLETE] = {}


def test_complete_stage_has_no_sprite_mapping():
    """Completed preparations have no selectable sprites."""
    assert PreparationStage.COMPLETE not in OPTION_SPRITES

    with pytest.raises(
        ValueError,
        match="No sprites for this preparation stage",
    ):
        get_option_sprite(PreparationStage.COMPLETE, "stemmed")


@pytest.mark.parametrize(
    "stage",
    [
        PreparationStage.GLASS,
        PreparationStage.LIQUID,
        PreparationStage.GARNISH,
    ],
)
def test_unknown_sprite_option_rejected(stage):
    """Unknown choices cannot resolve to a sprite."""
    with pytest.raises(
        ValueError,
        match="Unknown sprite option",
    ):
        get_option_sprite(stage, "unknown_option")


@pytest.mark.parametrize(
    "invalid_stage",
    [
        None,
        "GLASS",
        123,
        True,
    ],
)
def test_invalid_stage_type_rejected(invalid_stage):
    """Stage arguments must be PreparationStage values."""
    with pytest.raises(
        TypeError,
        match="stage must be a PreparationStage",
    ):
        get_option_sprite(invalid_stage, "stemmed")


@pytest.mark.parametrize(
    "invalid_option",
    [
        None,
        123,
        True,
        ["stemmed"],
    ],
)
def test_invalid_option_type_rejected(invalid_option):
    """Sprite option identifiers must be strings."""
    with pytest.raises(
        TypeError,
        match="option_id must be a string",
    ):
        get_option_sprite(
            PreparationStage.GLASS,
            invalid_option,
        )


def test_different_stages_use_different_sprite_sets():
    """Stage-specific selections have distinct sprite sets."""
    glass_paths = set(
        OPTION_SPRITES[PreparationStage.GLASS].values()
    )
    liquid_paths = set(
        OPTION_SPRITES[PreparationStage.LIQUID].values()
    )
    garnish_paths = set(
        OPTION_SPRITES[PreparationStage.GARNISH].values()
    )

    assert glass_paths.isdisjoint(liquid_paths)
    assert glass_paths.isdisjoint(garnish_paths)
    assert liquid_paths.isdisjoint(garnish_paths)
