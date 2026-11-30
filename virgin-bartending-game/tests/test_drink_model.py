
"""Unit tests for immutable drink definitions."""

from dataclasses import FrozenInstanceError

import pytest

from bartending_game.models.drink import Drink


@pytest.fixture
def valid_drink():
    """Create a valid drink using an existing completed sprite."""
    return Drink(
        drink_id="drink_1",
        name="Drink 1",
        glass_id="stemmed",
        ingredient_id="red",
        garnish_id="orange_peel",
        completed_sprite=(
            "images/sprites/completed_drinks/"
            "completed_drink_1.png"
        ),
    )


def test_drink_initialization(valid_drink):
    """A valid drink preserves its recipe information."""
    assert valid_drink.drink_id == "drink_1"
    assert valid_drink.name == "Drink 1"
    assert valid_drink.glass_id == "stemmed"
    assert valid_drink.ingredient_id == "red"
    assert valid_drink.garnish_id == "orange_peel"
    assert valid_drink.completed_sprite == (
        "images/sprites/completed_drinks/"
        "completed_drink_1.png"
    )


@pytest.mark.parametrize(
    "field_name",
    [
        "drink_id",
        "name",
        "glass_id",
        "ingredient_id",
        "garnish_id",
        "completed_sprite",
    ],
)
@pytest.mark.parametrize(
    "invalid_value",
    ["", " ", "\t\n"],
)
def test_empty_drink_fields_rejected(
    valid_drink,
    field_name,
    invalid_value,
):
    """Drink fields cannot be empty or whitespace."""
    values = {
        "drink_id": valid_drink.drink_id,
        "name": valid_drink.name,
        "glass_id": valid_drink.glass_id,
        "ingredient_id": valid_drink.ingredient_id,
        "garnish_id": valid_drink.garnish_id,
        "completed_sprite": valid_drink.completed_sprite,
    }
    values[field_name] = invalid_value

    with pytest.raises(ValueError):
        Drink(**values)


@pytest.mark.parametrize(
    "field_name",
    [
        "drink_id",
        "name",
        "glass_id",
        "ingredient_id",
        "garnish_id",
        "completed_sprite",
    ],
)
@pytest.mark.parametrize(
    "invalid_value",
    [None, 123, True, 1.5],
)
def test_invalid_drink_field_types(
    valid_drink,
    field_name,
    invalid_value,
):
    """All drink fields must contain strings."""
    values = {
        "drink_id": valid_drink.drink_id,
        "name": valid_drink.name,
        "glass_id": valid_drink.glass_id,
        "ingredient_id": valid_drink.ingredient_id,
        "garnish_id": valid_drink.garnish_id,
        "completed_sprite": valid_drink.completed_sprite,
    }
    values[field_name] = invalid_value

    with pytest.raises(TypeError):
        Drink(**values)


@pytest.mark.parametrize(
    "field_name,new_value",
    [
        ("drink_id", "drink_2"),
        ("name", "Different Drink"),
        ("glass_id", "martini"),
        ("ingredient_id", "blue"),
        ("garnish_id", "cherry_slice"),
        ("completed_sprite", "other/drink.png"),
    ],
)
def test_drink_is_immutable(
    valid_drink,
    field_name,
    new_value,
):
    """Drink definitions cannot change after creation."""
    with pytest.raises(FrozenInstanceError):
        setattr(valid_drink, field_name, new_value)


def test_equal_drinks(valid_drink):
    """Identical drink definitions compare equal."""
    other = Drink(
        drink_id="drink_1",
        name="Drink 1",
        glass_id="stemmed",
        ingredient_id="red",
        garnish_id="orange_peel",
        completed_sprite=valid_drink.completed_sprite,
    )

    assert valid_drink == other
    assert valid_drink is not other


def test_different_drinks(valid_drink):
    """Different drink definitions compare unequal."""
    other = Drink(
        drink_id="drink_2",
        name="Drink 2",
        glass_id="martini",
        ingredient_id="blue",
        garnish_id="orange_peel",
        completed_sprite=(
            "images/sprites/completed_drinks/"
            "completed_drink_2.png"
        ),
    )

    assert valid_drink != other


def test_drink_is_hashable(valid_drink):
    """Immutable drinks can be stored in sets."""
    drinks = {valid_drink}

    assert valid_drink in drinks


def test_drink_does_not_store_customer(valid_drink):
    """Customer assignments belong to LevelOrder."""
    assert not hasattr(valid_drink, "customer_id")


def test_drink_does_not_store_gameplay_progress(valid_drink):
    """Minigame progress belongs to runtime gameplay state."""
    assert not hasattr(valid_drink, "progress")


def test_yellow_ingredient_is_valid():
    """Drink 3 can specify the correct yellow ingredient."""
    drink = Drink(
        drink_id="drink_3",
        name="Drink 3",
        glass_id="martini",
        ingredient_id="yellow",
        garnish_id="cherry_slice",
        completed_sprite=(
            "images/sprites/completed_drinks/"
            "completed_drink_3.png"
        ),
    )

    assert drink.glass_id == "martini"
    assert drink.ingredient_id == "yellow"
    assert drink.garnish_id == "cherry_slice"
