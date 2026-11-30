
"""Unit tests for the game-wide customer and drink catalog."""

from dataclasses import FrozenInstanceError
from pathlib import Path

import pytest

from bartending_game.models.catalog import (
    get_customer,
    get_customers,
    get_drink,
    get_drinks,
)
from bartending_game.models.customer import Customer
from bartending_game.models.drink import Drink
from bartending_game.persistence.levels import LevelLoader


@pytest.mark.parametrize(
    "customer_id",
    ["customer_1", "customer_2", "customer_3"],
)
def test_customer_lookup(customer_id):
    """All three predefined customers can be retrieved."""
    customer = get_customer(customer_id)

    assert isinstance(customer, Customer)
    assert customer.customer_id == customer_id
    assert customer.name == customer_id.replace("_", " ").title()


@pytest.mark.parametrize(
    "drink_id",
    ["drink_1", "drink_2", "drink_3"],
)
def test_drink_lookup(drink_id):
    """All three predefined drinks can be retrieved."""
    drink = get_drink(drink_id)

    assert isinstance(drink, Drink)
    assert drink.drink_id == drink_id
    assert drink.name == drink_id.replace("_", " ").title()


def test_catalog_contains_expected_customers():
    """The catalog contains the three intended customers."""
    assert set(get_customers()) == {
        "customer_1",
        "customer_2",
        "customer_3",
    }


def test_catalog_contains_expected_drinks():
    """The catalog contains the three intended drinks."""
    assert set(get_drinks()) == {
        "drink_1",
        "drink_2",
        "drink_3",
    }


@pytest.mark.parametrize(
    "customer_id,alternate",
    [
        ("customer_1", "portrait_displeased"),
        ("customer_2", "portrait_winking"),
        ("customer_3", "portrait_happy"),
    ],
)
def test_customer_sprite_paths(customer_id, alternate):
    """Customer definitions reference the correct sprite files."""
    customer = get_customer(customer_id)
    directory = f"images/sprites/customers/{customer_id}"

    assert customer.full_body_sprite == f"{directory}/full_body.png"
    assert customer.neutral_portrait == (
        f"{directory}/portrait_neutral.png"
    )
    assert customer.alternate_portrait == (
        f"{directory}/{alternate}.png"
    )


@pytest.mark.parametrize(
    "drink_id,glass_id,ingredient_id,garnish_id",
    [
        ("drink_1", "stemmed", "red", "orange_peel"),
        ("drink_2", "martini", "blue", "orange_peel"),
        ("drink_3", "martini", "yellow", "cherry_slice"),
    ],
)
def test_drink_recipes(
    drink_id, glass_id, ingredient_id, garnish_id
):
    """The catalog preserves the finalized drink recipes."""
    drink = get_drink(drink_id)

    assert drink.glass_id == glass_id
    assert drink.ingredient_id == ingredient_id
    assert drink.garnish_id == garnish_id
    assert drink.completed_sprite == (
        "images/sprites/completed_drinks/"
        f"completed_{drink_id}.png"
    )


@pytest.mark.parametrize(
    "customer_id",
    ["unknown", "customer_4", ""],
)
def test_unknown_customer_rejected(customer_id):
    """Unknown customer identifiers raise KeyError."""
    with pytest.raises(KeyError):
        get_customer(customer_id)


@pytest.mark.parametrize(
    "drink_id",
    ["unknown", "drink_4", ""],
)
def test_unknown_drink_rejected(drink_id):
    """Unknown drink identifiers raise KeyError."""
    with pytest.raises(KeyError):
        get_drink(drink_id)


def test_customer_catalog_is_read_only():
    """Callers cannot replace catalog customer entries."""
    with pytest.raises(TypeError):
        get_customers()["customer_1"] = get_customer("customer_2")


def test_drink_catalog_is_read_only():
    """Callers cannot replace catalog drink entries."""
    with pytest.raises(TypeError):
        get_drinks()["drink_1"] = get_drink("drink_2")


def test_customer_definitions_are_immutable():
    """Callers cannot modify retrieved customer definitions."""
    customer = get_customer("customer_1")

    with pytest.raises(FrozenInstanceError):
        customer.name = "Changed"


def test_drink_definitions_are_immutable():
    """Callers cannot modify retrieved drink definitions."""
    drink = get_drink("drink_1")

    with pytest.raises(FrozenInstanceError):
        drink.ingredient_id = "blue"


def test_customer_lookup_returns_same_definition():
    """Repeated lookup returns the shared definition."""
    assert get_customer("customer_1") is get_customer("customer_1")


def test_drink_lookup_returns_same_definition():
    """Repeated lookup returns the shared definition."""
    assert get_drink("drink_1") is get_drink("drink_1")


@pytest.mark.parametrize(
    "customer_id",
    ["customer_1", "customer_2", "customer_3"],
)
def test_customer_sprite_files_exist(customer_id):
    """Each catalog customer references existing sprite files."""
    asset_root = Path(__file__).resolve().parents[1] / "assets"

    customer = get_customer(customer_id)

    for relative_path in (
        customer.full_body_sprite,
        customer.neutral_portrait,
        customer.alternate_portrait,
    ):
        assert (asset_root / relative_path).is_file()


@pytest.mark.parametrize(
    "drink_id",
    ["drink_1", "drink_2", "drink_3"],
)
def test_completed_drink_sprite_exists(drink_id):
    """Every catalog drink references an existing completed sprite."""
    asset_root = Path(__file__).resolve().parents[1] / "assets"
    drink = get_drink(drink_id)

    assert (asset_root / drink.completed_sprite).is_file()


def test_production_level_orders_resolve():
    """Every customer and drink in Level 1 exists in the catalog."""
    level = LevelLoader().load("level_1")

    for order in level.orders:
        assert get_customer(order.customer_id).customer_id == (
            order.customer_id
        )
        assert get_drink(order.drink_id).drink_id == order.drink_id
