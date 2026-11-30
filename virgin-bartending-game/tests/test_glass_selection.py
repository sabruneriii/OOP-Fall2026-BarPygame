
"""Unit tests for the GlassSelection minigame."""

import pytest

from bartending_game.gameplay.minigames.base import (
    SelectionMinigame,
    SelectionResult,
)
from bartending_game.gameplay.minigames.glass import GlassSelection
from bartending_game.models.catalog import get_drink


@pytest.fixture
def glass_game():
    """Create a glass minigame for Drink 1."""
    return GlassSelection(get_drink("drink_1"))


def test_inherits_selection_minigame(glass_game):
    """GlassSelection inherits the abstract minigame base."""
    assert isinstance(glass_game, SelectionMinigame)


def test_uses_inherited_template_method():
    """GlassSelection does not replace the template algorithm."""
    assert GlassSelection.make_selection is (
        SelectionMinigame.make_selection
    )


def test_drink_property(glass_game):
    """The minigame retains its associated recipe."""
    assert glass_game.drink is get_drink("drink_1")


def test_available_glass_options(glass_game):
    """Both glass types are available for selection."""
    assert glass_game.available_options() == (
        "stemmed",
        "martini",
    )


@pytest.mark.parametrize(
    "drink_id,expected_glass",
    [
        ("drink_1", "stemmed"),
        ("drink_2", "martini"),
        ("drink_3", "martini"),
    ],
)
def test_correct_glass_for_each_drink(drink_id, expected_glass):
    """Each drink uses its configured glass type."""
    game = GlassSelection(get_drink(drink_id))

    assert game.correct_option() == expected_glass


@pytest.mark.parametrize(
    "drink_id,correct_glass",
    [
        ("drink_1", "stemmed"),
        ("drink_2", "martini"),
        ("drink_3", "martini"),
    ],
)
def test_correct_glass_selection(drink_id, correct_glass):
    """Selecting the required glass returns a correct result."""
    game = GlassSelection(get_drink(drink_id))

    result = game.make_selection(correct_glass)

    assert isinstance(result, SelectionResult)
    assert result.selected_id == correct_glass
    assert result.correct is True


@pytest.mark.parametrize(
    "drink_id,wrong_glass",
    [
        ("drink_1", "martini"),
        ("drink_2", "stemmed"),
        ("drink_3", "stemmed"),
    ],
)
def test_incorrect_glass_selection(drink_id, wrong_glass):
    """A wrong but valid glass returns an incorrect result."""
    game = GlassSelection(get_drink(drink_id))

    result = game.make_selection(wrong_glass)

    assert result.selected_id == wrong_glass
    assert result.correct is False


@pytest.mark.parametrize(
    "invalid_option",
    ["", "cup", "wine_glass", "STEMMED", "Martini"],
)
def test_unknown_glass_rejected(glass_game, invalid_option):
    """Unknown glass identifiers raise ValueError."""
    with pytest.raises(ValueError, match="Unknown selection option"):
        glass_game.make_selection(invalid_option)


@pytest.mark.parametrize(
    "invalid_option",
    [None, 123, True, 1.5, ["stemmed"]],
)
def test_invalid_selection_type_rejected(glass_game, invalid_option):
    """Non-string selections raise TypeError."""
    with pytest.raises(TypeError, match="selected_id must be a string"):
        glass_game.make_selection(invalid_option)


@pytest.mark.parametrize(
    "invalid_drink",
    [None, "drink_1", 123, True],
)
def test_invalid_drink_rejected(invalid_drink):
    """The minigame requires a valid Drink object."""
    with pytest.raises(TypeError, match="drink must be a Drink"):
        GlassSelection(invalid_drink)


def test_repeated_incorrect_attempts(glass_game):
    """Incorrect attempts do not prevent future success."""
    first = glass_game.make_selection("martini")
    second = glass_game.make_selection("martini")
    third = glass_game.make_selection("stemmed")

    assert first.correct is False
    assert second.correct is False
    assert third.correct is True


def test_selection_does_not_modify_recipe(glass_game):
    """Making selections cannot modify the recipe."""
    original_drink = glass_game.drink

    glass_game.make_selection("martini")
    glass_game.make_selection("stemmed")

    assert glass_game.drink is original_drink
    assert glass_game.drink.glass_id == "stemmed"


def test_glass_selection_does_not_manage_preparation(glass_game):
    """Preparation stage advancement belongs to the controller."""
    assert not hasattr(glass_game, "advance")
    assert not hasattr(glass_game, "record_mistake")


def test_glass_selection_does_not_manage_audio(glass_game):
    """Audio playback remains the presentation layer's job."""
    assert not hasattr(glass_game, "play_sound")
    assert not hasattr(glass_game, "audio_manager")


def test_glass_selection_does_not_manage_scoring(glass_game):
    """Scoring remains independent of selection validation."""
    assert not hasattr(glass_game, "score")
    assert not hasattr(glass_game, "calculate_score")
