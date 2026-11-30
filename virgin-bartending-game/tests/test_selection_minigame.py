
"""Unit tests for the SelectionMinigame Template Method."""

from dataclasses import FrozenInstanceError
from unittest.mock import Mock

import pytest

from bartending_game.gameplay.minigames.base import (
    SelectionMinigame,
    SelectionResult,
)
from bartending_game.models.catalog import get_drink


class ExampleSelection(SelectionMinigame):
    """Concrete implementation used to test the template algorithm."""

    def available_options(self) -> tuple[str, ...]:
        """Provide three selectable choices."""
        return ("red", "blue", "yellow")

    def correct_option(self) -> str:
        """Use the drink's required ingredient as the answer."""
        return self.drink.ingredient_id


@pytest.fixture
def minigame():
    """Create a selection minigame for Drink 1."""
    return ExampleSelection(get_drink("drink_1"))


def test_base_class_is_abstract():
    """The template class cannot be instantiated directly."""
    with pytest.raises(TypeError):
        SelectionMinigame(get_drink("drink_1"))


def test_missing_available_options_is_abstract():
    """Subclasses must implement the available-options hook."""
    class MissingOptions(SelectionMinigame):
        def correct_option(self) -> str:
            return "red"

    with pytest.raises(TypeError):
        MissingOptions(get_drink("drink_1"))


def test_missing_correct_option_is_abstract():
    """Subclasses must implement the correct-answer hook."""
    class MissingAnswer(SelectionMinigame):
        def available_options(self) -> tuple[str, ...]:
            return ("red", "blue")

    with pytest.raises(TypeError):
        MissingAnswer(get_drink("drink_1"))


def test_concrete_minigame_inherits_template():
    """Concrete classes use the parent's selection algorithm."""
    assert ExampleSelection.make_selection is (
        SelectionMinigame.make_selection
    )


def test_drink_property(minigame):
    """A selection minigame exposes its requested drink."""
    assert minigame.drink is get_drink("drink_1")


@pytest.mark.parametrize(
    "invalid_drink",
    [None, "drink_1", 123, True, 1.5],
)
def test_invalid_drink_rejected(invalid_drink):
    """Construction requires a real Drink object."""
    with pytest.raises(TypeError, match="drink must be a Drink"):
        ExampleSelection(invalid_drink)


def test_available_options(minigame):
    """A concrete minigame supplies its own available options."""
    assert minigame.available_options() == (
        "red",
        "blue",
        "yellow",
    )


def test_correct_option(minigame):
    """A concrete minigame reads the answer from its recipe."""
    assert minigame.correct_option() == "red"


def test_correct_selection(minigame):
    """Choosing the recipe's required option succeeds."""
    result = minigame.make_selection("red")

    assert isinstance(result, SelectionResult)
    assert result.selected_id == "red"
    assert result.correct is True


@pytest.mark.parametrize("selected_id", ["blue", "yellow"])
def test_incorrect_valid_selection(minigame, selected_id):
    """Wrong but available choices return an incorrect result."""
    result = minigame.make_selection(selected_id)

    assert result.selected_id == selected_id
    assert result.correct is False


@pytest.mark.parametrize(
    "selected_id",
    ["green", "", "orange", "RED"],
)
def test_unknown_selection_rejected(minigame, selected_id):
    """Unrecognized option IDs are rejected."""
    with pytest.raises(ValueError, match="Unknown selection option"):
        minigame.make_selection(selected_id)


@pytest.mark.parametrize(
    "selected_id",
    [None, 123, True, 1.5, ["red"], {"id": "red"}],
)
def test_invalid_selection_type_rejected(minigame, selected_id):
    """Non-string option IDs raise TypeError."""
    with pytest.raises(TypeError, match="selected_id must be a string"):
        minigame.make_selection(selected_id)


@pytest.mark.parametrize(
    "drink_id",
    ["drink_1", "drink_2", "drink_3"],
)
def test_template_works_with_all_recipes(drink_id):
    """The same algorithm works with all catalog drinks."""
    minigame = ExampleSelection(get_drink(drink_id))

    result = minigame.make_selection(
        minigame.correct_option()
    )

    assert result.correct is True


def test_selection_result_is_immutable(minigame):
    """Selection outcomes cannot be modified after creation."""
    result = minigame.make_selection("red")

    with pytest.raises(FrozenInstanceError):
        result.correct = False


def test_selection_result_equality():
    """Equivalent selection results compare equally."""
    first = SelectionResult(selected_id="red", correct=True)
    second = SelectionResult(selected_id="red", correct=True)

    assert first == second


def test_template_calls_subclass_hooks(minigame, monkeypatch):
    """The template invokes the subclass-defined steps."""
    options_hook = Mock(
        return_value=("red", "blue", "yellow")
    )
    answer_hook = Mock(return_value="red")

    monkeypatch.setattr(
        minigame,
        "available_options",
        options_hook,
    )
    monkeypatch.setattr(
        minigame,
        "correct_option",
        answer_hook,
    )

    result = minigame.make_selection("red")

    assert result.correct is True
    options_hook.assert_called_once_with()
    answer_hook.assert_called_once_with()


def test_invalid_selection_skips_answer_hook(
    minigame,
    monkeypatch,
):
    """Unknown choices are rejected before answer lookup."""
    answer_hook = Mock(return_value="red")

    monkeypatch.setattr(
        minigame,
        "correct_option",
        answer_hook,
    )

    with pytest.raises(ValueError):
        minigame.make_selection("green")

    answer_hook.assert_not_called()


def test_selection_does_not_modify_recipe(minigame):
    """Validation cannot change the immutable Drink definition."""
    original_drink = minigame.drink

    minigame.make_selection("blue")
    minigame.make_selection("red")

    assert minigame.drink is original_drink
    assert minigame.drink.ingredient_id == "red"


def test_template_does_not_manage_scoring(minigame):
    """Point calculation remains outside the minigame."""
    assert not hasattr(minigame, "score")
    assert not hasattr(minigame, "calculate_score")


def test_template_does_not_manage_preparation(minigame):
    """Stage progression remains with DrinkPreparation."""
    assert not hasattr(minigame, "advance")
    assert not hasattr(minigame, "record_mistake")
