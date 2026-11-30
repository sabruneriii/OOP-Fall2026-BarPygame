
"""Unit tests for the GarnishSelection minigame."""

import pytest

from bartending_game.gameplay.minigames.base import (
    SelectionMinigame,
    SelectionResult,
)
from bartending_game.gameplay.minigames.garnish import GarnishSelection
from bartending_game.models.catalog import get_drink


@pytest.fixture
def garnish_game():
    """Create a garnish minigame for Drink 1."""
    return GarnishSelection(get_drink("drink_1"))


def test_inherits_selection_minigame(garnish_game):
    """GarnishSelection inherits the abstract minigame base."""
    assert isinstance(garnish_game, SelectionMinigame)


def test_uses_inherited_template_method():
    """GarnishSelection uses the parent's selection algorithm."""
    assert GarnishSelection.make_selection is (
        SelectionMinigame.make_selection
    )


def test_drink_property(garnish_game):
    """The minigame retains its associated recipe."""
    assert garnish_game.drink is get_drink("drink_1")


def test_available_garnish_options(garnish_game):
    """All five garnish choices are available."""
    assert garnish_game.available_options() == (
        "orange",
        "orange_slice",
        "orange_peel",
        "cherry",
        "cherry_slice",
    )


def test_garnish_options_are_unique(garnish_game):
    """Each available garnish has a unique identifier."""
    options = garnish_game.available_options()

    assert len(options) == len(set(options))


@pytest.mark.parametrize(
    "drink_id,expected_garnish",
    [
        ("drink_1", "orange_peel"),
        ("drink_2", "orange_peel"),
        ("drink_3", "cherry_slice"),
    ],
)
def test_correct_garnish_for_each_drink(
    drink_id,
    expected_garnish,
):
    """Every recipe specifies its required garnish."""
    game = GarnishSelection(get_drink(drink_id))

    assert game.correct_option() == expected_garnish


@pytest.mark.parametrize(
    "drink_id,correct_garnish",
    [
        ("drink_1", "orange_peel"),
        ("drink_2", "orange_peel"),
        ("drink_3", "cherry_slice"),
    ],
)
def test_correct_garnish_selection(
    drink_id,
    correct_garnish,
):
    """Selecting the required garnish returns a correct result."""
    game = GarnishSelection(get_drink(drink_id))

    result = game.make_selection(correct_garnish)

    assert isinstance(result, SelectionResult)
    assert result.selected_id == correct_garnish
    assert result.correct is True


@pytest.mark.parametrize(
    "drink_id",
    ["drink_1", "drink_2", "drink_3"],
)
def test_every_wrong_garnish_is_incorrect(drink_id):
    """Every wrong but available garnish returns False."""
    game = GarnishSelection(get_drink(drink_id))
    correct_garnish = game.correct_option()

    for option in game.available_options():
        if option == correct_garnish:
            continue

        result = game.make_selection(option)

        assert result.selected_id == option
        assert result.correct is False


@pytest.mark.parametrize(
    "invalid_option",
    [
        "",
        "banana",
        "lime",
        "orange_wedge",
        "ORANGE_PEEL",
        "Cherry_Slice",
    ],
)
def test_unknown_garnish_rejected(
    garnish_game,
    invalid_option,
):
    """Unknown garnish identifiers raise ValueError."""
    with pytest.raises(
        ValueError,
        match="Unknown selection option",
    ):
        garnish_game.make_selection(invalid_option)


@pytest.mark.parametrize(
    "invalid_option",
    [
        None,
        123,
        True,
        1.5,
        ["orange_peel"],
        {"garnish": "orange_peel"},
    ],
)
def test_invalid_selection_type_rejected(
    garnish_game,
    invalid_option,
):
    """Non-string selections raise TypeError."""
    with pytest.raises(
        TypeError,
        match="selected_id must be a string",
    ):
        garnish_game.make_selection(invalid_option)


@pytest.mark.parametrize(
    "invalid_drink",
    [None, "drink_1", 123, True],
)
def test_invalid_drink_rejected(invalid_drink):
    """GarnishSelection requires a valid Drink object."""
    with pytest.raises(
        TypeError,
        match="drink must be a Drink",
    ):
        GarnishSelection(invalid_drink)


def test_repeated_incorrect_attempts(garnish_game):
    """Incorrect attempts do not prevent future success."""
    first = garnish_game.make_selection("cherry")
    second = garnish_game.make_selection("orange")
    third = garnish_game.make_selection("orange_peel")

    assert first.correct is False
    assert second.correct is False
    assert third.correct is True


def test_similar_garnishes_remain_distinct(garnish_game):
    """An orange is not equivalent to orange peel."""
    orange = garnish_game.make_selection("orange")
    orange_slice = garnish_game.make_selection("orange_slice")
    orange_peel = garnish_game.make_selection("orange_peel")

    assert orange.correct is False
    assert orange_slice.correct is False
    assert orange_peel.correct is True


def test_cherry_and_cherry_slice_are_distinct():
    """Drink 3 requires cherry slice, not whole cherry."""
    game = GarnishSelection(get_drink("drink_3"))

    whole_cherry = game.make_selection("cherry")
    cherry_slice = game.make_selection("cherry_slice")

    assert whole_cherry.correct is False
    assert cherry_slice.correct is True


def test_selection_does_not_modify_recipe(garnish_game):
    """Selecting garnishes cannot modify the recipe."""
    original_drink = garnish_game.drink

    garnish_game.make_selection("cherry")
    garnish_game.make_selection("orange_peel")

    assert garnish_game.drink is original_drink
    assert garnish_game.drink.garnish_id == "orange_peel"


def test_garnish_selection_does_not_manage_preparation(
    garnish_game,
):
    """Stage progression belongs to DrinkPreparation."""
    assert not hasattr(garnish_game, "advance")
    assert not hasattr(garnish_game, "record_mistake")


def test_garnish_selection_does_not_manage_audio(garnish_game):
    """Audio playback remains outside the minigame."""
    assert not hasattr(garnish_game, "play_sound")
    assert not hasattr(garnish_game, "audio_manager")


def test_garnish_selection_does_not_manage_scoring(garnish_game):
    """Scoring belongs to a separate Strategy implementation."""
    assert not hasattr(garnish_game, "score")
    assert not hasattr(garnish_game, "calculate_score")
