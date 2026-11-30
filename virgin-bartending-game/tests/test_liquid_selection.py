
"""Unit tests for the LiquidSelection minigame."""

import pytest

from bartending_game.gameplay.minigames.base import (
    SelectionMinigame,
    SelectionResult,
)
from bartending_game.gameplay.minigames.liquid import LiquidSelection
from bartending_game.models.catalog import get_drink


@pytest.fixture
def liquid_game():
    """Create a liquid minigame for Drink 1."""
    return LiquidSelection(get_drink("drink_1"))


def test_inherits_selection_minigame(liquid_game):
    """LiquidSelection inherits the abstract minigame base."""
    assert isinstance(liquid_game, SelectionMinigame)


def test_uses_inherited_template_method():
    """LiquidSelection does not override the template algorithm."""
    assert LiquidSelection.make_selection is (
        SelectionMinigame.make_selection
    )


def test_drink_property(liquid_game):
    """The minigame retains its associated recipe."""
    assert liquid_game.drink is get_drink("drink_1")


def test_available_liquid_options(liquid_game):
    """All three colored liquids are available."""
    assert liquid_game.available_options() == (
        "red",
        "blue",
        "yellow",
    )


@pytest.mark.parametrize(
    "drink_id,expected_liquid",
    [
        ("drink_1", "red"),
        ("drink_2", "blue"),
        ("drink_3", "yellow"),
    ],
)
def test_correct_liquid_for_each_drink(drink_id, expected_liquid):
    """Each recipe supplies its required liquid."""
    game = LiquidSelection(get_drink(drink_id))

    assert game.correct_option() == expected_liquid


@pytest.mark.parametrize(
    "drink_id,correct_liquid",
    [
        ("drink_1", "red"),
        ("drink_2", "blue"),
        ("drink_3", "yellow"),
    ],
)
def test_correct_liquid_selection(drink_id, correct_liquid):
    """Selecting the required liquid returns a correct result."""
    game = LiquidSelection(get_drink(drink_id))

    result = game.make_selection(correct_liquid)

    assert isinstance(result, SelectionResult)
    assert result.selected_id == correct_liquid
    assert result.correct is True


@pytest.mark.parametrize(
    "drink_id,wrong_liquid",
    [
        ("drink_1", "blue"),
        ("drink_1", "yellow"),
        ("drink_2", "red"),
        ("drink_2", "yellow"),
        ("drink_3", "red"),
        ("drink_3", "blue"),
    ],
)
def test_incorrect_liquid_selection(drink_id, wrong_liquid):
    """Wrong but available liquids return incorrect results."""
    game = LiquidSelection(get_drink(drink_id))

    result = game.make_selection(wrong_liquid)

    assert result.selected_id == wrong_liquid
    assert result.correct is False


@pytest.mark.parametrize(
    "invalid_option",
    ["", "green", "orange", "RED", "Blue"],
)
def test_unknown_liquid_rejected(liquid_game, invalid_option):
    """Unknown liquid identifiers raise ValueError."""
    with pytest.raises(ValueError, match="Unknown selection option"):
        liquid_game.make_selection(invalid_option)


@pytest.mark.parametrize(
    "invalid_option",
    [None, 123, True, 1.5, ["red"]],
)
def test_invalid_selection_type_rejected(liquid_game, invalid_option):
    """Non-string selections raise TypeError."""
    with pytest.raises(TypeError, match="selected_id must be a string"):
        liquid_game.make_selection(invalid_option)


@pytest.mark.parametrize(
    "invalid_drink",
    [None, "drink_1", 123, True],
)
def test_invalid_drink_rejected(invalid_drink):
    """The minigame requires a valid Drink object."""
    with pytest.raises(TypeError, match="drink must be a Drink"):
        LiquidSelection(invalid_drink)


def test_repeated_incorrect_attempts(liquid_game):
    """Incorrect attempts do not prevent future success."""
    first = liquid_game.make_selection("blue")
    second = liquid_game.make_selection("yellow")
    third = liquid_game.make_selection("red")

    assert first.correct is False
    assert second.correct is False
    assert third.correct is True


def test_selection_does_not_modify_recipe(liquid_game):
    """Selecting liquids cannot change the stored recipe."""
    original_drink = liquid_game.drink

    liquid_game.make_selection("blue")
    liquid_game.make_selection("red")

    assert liquid_game.drink is original_drink
    assert liquid_game.drink.ingredient_id == "red"


def test_liquid_selection_does_not_manage_preparation(liquid_game):
    """Stage progression belongs to DrinkPreparation."""
    assert not hasattr(liquid_game, "advance")
    assert not hasattr(liquid_game, "record_mistake")


def test_liquid_selection_does_not_manage_audio(liquid_game):
    """Audio playback belongs to the presentation layer."""
    assert not hasattr(liquid_game, "play_sound")
    assert not hasattr(liquid_game, "audio_manager")


def test_liquid_selection_does_not_manage_scoring(liquid_game):
    """Scoring is separate from selection validation."""
    assert not hasattr(liquid_game, "score")
    assert not hasattr(liquid_game, "calculate_score")
