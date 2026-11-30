
"""Unit tests for the drink preparation controller."""

import pytest

from bartending_game.gameplay.minigames.glass import GlassSelection
from bartending_game.gameplay.minigames.liquid import LiquidSelection
from bartending_game.gameplay.minigames.garnish import GarnishSelection

from bartending_game.gameplay.preparation import (
    DrinkPreparation,
    PreparationStage,
)
from bartending_game.models.catalog import get_drink


@pytest.fixture
def preparation():
    """Create a fresh preparation for the first drink."""
    return DrinkPreparation(get_drink("drink_1"))


def test_initialization(preparation):
    """Preparation starts at Glass Selection."""
    assert preparation.drink.drink_id == "drink_1"
    assert preparation.stage is PreparationStage.GLASS
    assert preparation.mistakes == 0
    assert preparation.is_complete is False


@pytest.mark.parametrize(
    "invalid_drink",
    [None, "drink_1", 123, True, 1.5],
)
def test_invalid_drink_rejected(invalid_drink):
    """Only valid Drink objects may start preparation."""
    with pytest.raises(TypeError, match="drink must be a Drink"):
        DrinkPreparation(invalid_drink)


@pytest.mark.parametrize(
    "drink_id",
    ["drink_1", "drink_2", "drink_3"],
)
def test_all_catalog_drinks_supported(drink_id):
    """Every configured drink can be prepared."""
    drink = get_drink(drink_id)
    preparation = DrinkPreparation(drink)

    assert preparation.drink is drink
    assert preparation.stage is PreparationStage.GLASS


def test_advance_to_liquid(preparation):
    """Completing Glass Selection advances to Liquid Selection."""
    preparation.advance()

    assert preparation.stage is PreparationStage.LIQUID
    assert preparation.is_complete is False


def test_advance_to_garnish(preparation):
    """Completing Liquid Selection advances to Garnish Selection."""
    preparation.advance()
    preparation.advance()

    assert preparation.stage is PreparationStage.GARNISH
    assert preparation.is_complete is False


def test_advance_to_complete(preparation):
    """Completing Garnish Selection finishes preparation."""
    preparation.advance()
    preparation.advance()
    preparation.advance()

    assert preparation.stage is PreparationStage.COMPLETE
    assert preparation.is_complete is True


def test_stage_order(preparation):
    """Stages always occur in the intended sequence."""
    expected_stages = (
        PreparationStage.GLASS,
        PreparationStage.LIQUID,
        PreparationStage.GARNISH,
        PreparationStage.COMPLETE,
    )

    assert preparation.stage is expected_stages[0]

    for expected_stage in expected_stages[1:]:
        preparation.advance()
        assert preparation.stage is expected_stage


def test_cannot_advance_after_completion(preparation):
    """Completed preparations reject further advancement."""
    for _ in range(3):
        preparation.advance()

    with pytest.raises(
        RuntimeError,
        match="Cannot advance a completed preparation",
    ):
        preparation.advance()

    assert preparation.stage is PreparationStage.COMPLETE


def test_record_one_mistake(preparation):
    """A mistake increments the counter without advancing."""
    preparation.record_mistake()

    assert preparation.mistakes == 1
    assert preparation.stage is PreparationStage.GLASS


def test_record_multiple_mistakes(preparation):
    """Mistakes accumulate across repeated attempts."""
    for _ in range(4):
        preparation.record_mistake()

    assert preparation.mistakes == 4
    assert preparation.stage is PreparationStage.GLASS


def test_mistakes_persist_across_stages(preparation):
    """Advancing stages does not reset the mistake counter."""
    preparation.record_mistake()
    preparation.advance()

    preparation.record_mistake()
    preparation.record_mistake()
    preparation.advance()

    assert preparation.stage is PreparationStage.GARNISH
    assert preparation.mistakes == 3


def test_mistake_does_not_change_stage(preparation):
    """An incorrect attempt requires retrying the same stage."""
    preparation.advance()
    preparation.record_mistake()

    assert preparation.stage is PreparationStage.LIQUID
    assert preparation.mistakes == 1


def test_cannot_record_mistake_after_completion(preparation):
    """No additional mistakes are accepted after completion."""
    for _ in range(3):
        preparation.advance()

    with pytest.raises(
        RuntimeError,
        match="Cannot record mistakes after completion",
    ):
        preparation.record_mistake()

    assert preparation.mistakes == 0


def test_completion_preserves_mistakes(preparation):
    """Finishing preparation retains the final mistake total."""
    preparation.record_mistake()
    preparation.advance()
    preparation.advance()
    preparation.record_mistake()
    preparation.advance()

    assert preparation.is_complete is True
    assert preparation.mistakes == 2


def test_separate_preparations_are_independent():
    """Preparing one drink does not modify another preparation."""
    first = DrinkPreparation(get_drink("drink_1"))
    second = DrinkPreparation(get_drink("drink_2"))

    first.advance()
    first.record_mistake()

    assert first.stage is PreparationStage.LIQUID
    assert first.mistakes == 1

    assert second.stage is PreparationStage.GLASS
    assert second.mistakes == 0


def test_same_drink_can_be_prepared_multiple_times():
    """Separate attempts for the same recipe remain independent."""
    drink = get_drink("drink_1")

    first = DrinkPreparation(drink)
    second = DrinkPreparation(drink)

    first.advance()
    first.advance()

    assert first.stage is PreparationStage.GARNISH
    assert second.stage is PreparationStage.GLASS
    assert first.drink is second.drink


def test_controller_does_not_modify_drink(preparation):
    """Stage progression never changes the recipe definition."""
    original_drink = preparation.drink

    preparation.record_mistake()
    preparation.advance()
    preparation.advance()
    preparation.advance()

    assert preparation.drink is original_drink
    assert preparation.drink.glass_id == "stemmed"
    assert preparation.drink.ingredient_id == "red"
    assert preparation.drink.garnish_id == "orange_peel"


def test_controller_does_not_manage_session_timer(preparation):
    """Preparation remains independent of level time management."""
    assert not hasattr(preparation, "remaining_time")
    assert not hasattr(preparation, "update")


def test_controller_does_not_calculate_score(preparation):
    """Scoring belongs to a separate Strategy implementation."""
    assert not hasattr(preparation, "score")
    assert not hasattr(preparation, "calculate_score")


# Integrated minigame and preparation controller tests.


def test_initial_minigame_is_glass(preparation):
    """Preparation starts with the GlassSelection minigame."""
    assert isinstance(
        preparation.current_minigame,
        GlassSelection,
    )


def test_liquid_minigame_after_correct_glass(preparation):
    """Correct glass selection activates LiquidSelection."""
    result = preparation.make_selection("stemmed")

    assert result.correct is True
    assert preparation.stage is PreparationStage.LIQUID
    assert isinstance(
        preparation.current_minigame,
        LiquidSelection,
    )


def test_garnish_minigame_after_correct_liquid(preparation):
    """Correct liquid selection activates GarnishSelection."""
    preparation.make_selection("stemmed")
    result = preparation.make_selection("red")

    assert result.correct is True
    assert preparation.stage is PreparationStage.GARNISH
    assert isinstance(
        preparation.current_minigame,
        GarnishSelection,
    )


def test_complete_preparation_using_selections(preparation):
    """Three correct selections complete a drink."""
    preparation.make_selection("stemmed")
    preparation.make_selection("red")
    result = preparation.make_selection("orange_peel")

    assert result.correct is True
    assert preparation.is_complete is True
    assert preparation.stage is PreparationStage.COMPLETE
    assert preparation.current_minigame is None
    assert preparation.mistakes == 0


@pytest.mark.parametrize(
    "drink_id,glass,liquid,garnish",
    [
        ("drink_1", "stemmed", "red", "orange_peel"),
        ("drink_2", "martini", "blue", "orange_peel"),
        ("drink_3", "martini", "yellow", "cherry_slice"),
    ],
)
def test_complete_all_drink_recipes(
    drink_id,
    glass,
    liquid,
    garnish,
):
    """Every configured recipe can be completed."""
    preparation = DrinkPreparation(get_drink(drink_id))

    preparation.make_selection(glass)
    preparation.make_selection(liquid)
    preparation.make_selection(garnish)

    assert preparation.is_complete is True
    assert preparation.mistakes == 0


def test_incorrect_glass_stays_on_glass(preparation):
    """Incorrect glass choices require another attempt."""
    result = preparation.make_selection("martini")

    assert result.correct is False
    assert preparation.stage is PreparationStage.GLASS
    assert preparation.mistakes == 1


def test_incorrect_liquid_stays_on_liquid(preparation):
    """Incorrect liquids do not advance preparation."""
    preparation.make_selection("stemmed")
    result = preparation.make_selection("blue")

    assert result.correct is False
    assert preparation.stage is PreparationStage.LIQUID
    assert preparation.mistakes == 1


def test_incorrect_garnish_stays_on_garnish(preparation):
    """Incorrect garnishes do not complete preparation."""
    preparation.make_selection("stemmed")
    preparation.make_selection("red")
    result = preparation.make_selection("cherry")

    assert result.correct is False
    assert preparation.stage is PreparationStage.GARNISH
    assert preparation.mistakes == 1
    assert preparation.is_complete is False


def test_mistakes_accumulate_across_minigames(preparation):
    """Mistakes are retained across preparation stages."""
    preparation.make_selection("martini")
    preparation.make_selection("stemmed")

    preparation.make_selection("blue")
    preparation.make_selection("red")

    preparation.make_selection("cherry")
    preparation.make_selection("orange_peel")

    assert preparation.is_complete is True
    assert preparation.mistakes == 3


def test_invalid_glass_does_not_change_progress(preparation):
    """Unknown glass options do not count as mistakes."""
    with pytest.raises(ValueError, match="Unknown selection option"):
        preparation.make_selection("wine_glass")

    assert preparation.stage is PreparationStage.GLASS
    assert preparation.mistakes == 0


def test_invalid_liquid_does_not_change_progress(preparation):
    """Unknown liquid options preserve the current stage."""
    preparation.make_selection("stemmed")

    with pytest.raises(ValueError, match="Unknown selection option"):
        preparation.make_selection("green")

    assert preparation.stage is PreparationStage.LIQUID
    assert preparation.mistakes == 0


def test_invalid_garnish_does_not_change_progress(preparation):
    """Unknown garnishes cannot finish preparation."""
    preparation.make_selection("stemmed")
    preparation.make_selection("red")

    with pytest.raises(ValueError, match="Unknown selection option"):
        preparation.make_selection("banana")

    assert preparation.stage is PreparationStage.GARNISH
    assert preparation.mistakes == 0
    assert preparation.is_complete is False


@pytest.mark.parametrize(
    "invalid_selection",
    [None, 123, True, 1.5, ["stemmed"]],
)
def test_invalid_selection_types_preserve_progress(
    preparation,
    invalid_selection,
):
    """Non-string selections cannot modify controller state."""
    with pytest.raises(TypeError):
        preparation.make_selection(invalid_selection)

    assert preparation.stage is PreparationStage.GLASS
    assert preparation.mistakes == 0


def test_cannot_select_after_completion(preparation):
    """Completed preparations reject further selections."""
    preparation.make_selection("stemmed")
    preparation.make_selection("red")
    preparation.make_selection("orange_peel")

    with pytest.raises(
        RuntimeError,
        match="Cannot select options after completion",
    ):
        preparation.make_selection("stemmed")

    assert preparation.is_complete is True
    assert preparation.mistakes == 0


def test_correct_selection_after_mistake(preparation):
    """A player can recover from an incorrect choice."""
    preparation.make_selection("martini")
    result = preparation.make_selection("stemmed")

    assert result.correct is True
    assert preparation.stage is PreparationStage.LIQUID
    assert preparation.mistakes == 1


def test_current_minigame_uses_requested_drink(preparation):
    """Every minigame uses the same requested recipe."""
    requested_drink = preparation.drink

    assert preparation.current_minigame.drink is requested_drink

    preparation.make_selection("stemmed")
    assert preparation.current_minigame.drink is requested_drink

    preparation.make_selection("red")
    assert preparation.current_minigame.drink is requested_drink
