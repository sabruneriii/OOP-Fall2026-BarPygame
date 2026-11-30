
"""Unit tests for immutable customer definitions."""

from dataclasses import FrozenInstanceError

import pytest

from bartending_game.models.customer import Customer


@pytest.fixture
def valid_customer():
    """Create a valid customer using existing sprite paths."""
    return Customer(
        customer_id="customer_1",
        name="Customer 1",
        full_body_sprite=(
            "images/sprites/customers/customer_1/full_body.png"
        ),
        neutral_portrait=(
            "images/sprites/customers/customer_1/"
            "portrait_neutral.png"
        ),
        alternate_portrait=(
            "images/sprites/customers/customer_1/"
            "portrait_displeased.png"
        ),
    )


def test_customer_initialization(valid_customer):
    """A valid customer preserves all required information."""
    assert valid_customer.customer_id == "customer_1"
    assert valid_customer.name == "Customer 1"
    assert valid_customer.full_body_sprite == (
        "images/sprites/customers/customer_1/full_body.png"
    )
    assert valid_customer.neutral_portrait == (
        "images/sprites/customers/customer_1/"
        "portrait_neutral.png"
    )
    assert valid_customer.alternate_portrait == (
        "images/sprites/customers/customer_1/"
        "portrait_displeased.png"
    )


@pytest.mark.parametrize(
    "field_name",
    [
        "customer_id",
        "name",
        "full_body_sprite",
        "neutral_portrait",
        "alternate_portrait",
    ],
)
@pytest.mark.parametrize(
    "invalid_value",
    ["", " ", "\t\n"],
)
def test_empty_customer_fields_rejected(
    valid_customer,
    field_name,
    invalid_value,
):
    """Customer fields cannot be empty or whitespace."""
    values = {
        "customer_id": valid_customer.customer_id,
        "name": valid_customer.name,
        "full_body_sprite": valid_customer.full_body_sprite,
        "neutral_portrait": valid_customer.neutral_portrait,
        "alternate_portrait": valid_customer.alternate_portrait,
    }
    values[field_name] = invalid_value

    with pytest.raises(ValueError):
        Customer(**values)


@pytest.mark.parametrize(
    "field_name",
    [
        "customer_id",
        "name",
        "full_body_sprite",
        "neutral_portrait",
        "alternate_portrait",
    ],
)
@pytest.mark.parametrize(
    "invalid_value",
    [None, 123, True, 1.5],
)
def test_invalid_customer_field_types(
    valid_customer,
    field_name,
    invalid_value,
):
    """All customer fields must contain strings."""
    values = {
        "customer_id": valid_customer.customer_id,
        "name": valid_customer.name,
        "full_body_sprite": valid_customer.full_body_sprite,
        "neutral_portrait": valid_customer.neutral_portrait,
        "alternate_portrait": valid_customer.alternate_portrait,
    }
    values[field_name] = invalid_value

    with pytest.raises(TypeError):
        Customer(**values)


@pytest.mark.parametrize(
    "field_name,new_value",
    [
        ("customer_id", "customer_2"),
        ("name", "New Name"),
        ("full_body_sprite", "other/full_body.png"),
        ("neutral_portrait", "other/neutral.png"),
        ("alternate_portrait", "other/alternate.png"),
    ],
)
def test_customer_is_immutable(
    valid_customer,
    field_name,
    new_value,
):
    """Customer fields cannot be modified after creation."""
    with pytest.raises(FrozenInstanceError):
        setattr(valid_customer, field_name, new_value)


def test_equal_customers(valid_customer):
    """Identical customer definitions compare equal."""
    other = Customer(
        customer_id="customer_1",
        name="Customer 1",
        full_body_sprite=valid_customer.full_body_sprite,
        neutral_portrait=valid_customer.neutral_portrait,
        alternate_portrait=valid_customer.alternate_portrait,
    )

    assert valid_customer == other
    assert valid_customer is not other


def test_different_customers(valid_customer):
    """Different customer definitions compare unequal."""
    other = Customer(
        customer_id="customer_2",
        name="Customer 2",
        full_body_sprite=valid_customer.full_body_sprite,
        neutral_portrait=valid_customer.neutral_portrait,
        alternate_portrait=valid_customer.alternate_portrait,
    )

    assert valid_customer != other


def test_customer_is_hashable(valid_customer):
    """Immutable customers can be used in sets."""
    customers = {valid_customer}

    assert valid_customer in customers


def test_customer_does_not_store_order(valid_customer):
    """Drink assignments belong to LevelOrder, not Customer."""
    assert not hasattr(valid_customer, "drink_id")


def test_customer_does_not_store_mood(valid_customer):
    """Customer reactions belong to runtime gameplay state."""
    assert not hasattr(valid_customer, "mood")
