
"""Unit tests for the deterministic level models."""

from dataclasses import FrozenInstanceError

import pytest

from bartending_game.models.level import LevelConfig, LevelOrder


@pytest.fixture
def valid_orders():
    """Provide a predetermined sequence of customer orders."""
    return (
        LevelOrder("customer_1", "drink_1"),
        LevelOrder("customer_2", "drink_2"),
        LevelOrder("customer_3", "drink_3"),
    )


@pytest.fixture
def valid_level(valid_orders):
    """Create a valid predefined level configuration."""
    return LevelConfig(
        level_id="level_1",
        name="Level 1",
        time_limit_seconds=180,
        orders=valid_orders,
    )


def test_level_order_initialization():
    """A valid order preserves its identifiers."""
    order = LevelOrder(
        customer_id="customer_1",
        drink_id="drink_2",
    )

    assert order.customer_id == "customer_1"
    assert order.drink_id == "drink_2"


@pytest.mark.parametrize(
    "field_name",
    ["customer_id", "drink_id"],
)
@pytest.mark.parametrize(
    "value",
    ["", " ", "\t\n"],
)
def test_empty_order_identifiers_rejected(field_name, value):
    """Order identifiers cannot be empty or whitespace."""
    values = {
        "customer_id": "customer_1",
        "drink_id": "drink_1",
    }
    values[field_name] = value

    with pytest.raises(ValueError):
        LevelOrder(**values)


@pytest.mark.parametrize(
    "field_name",
    ["customer_id", "drink_id"],
)
@pytest.mark.parametrize(
    "value",
    [None, 123, True, 1.5],
)
def test_invalid_order_identifier_types(field_name, value):
    """Order identifiers must be strings."""
    values = {
        "customer_id": "customer_1",
        "drink_id": "drink_1",
    }
    values[field_name] = value

    with pytest.raises(TypeError):
        LevelOrder(**values)


def test_level_order_is_immutable():
    """A predefined order cannot be changed after creation."""
    order = LevelOrder("customer_1", "drink_1")

    with pytest.raises(FrozenInstanceError):
        order.drink_id = "drink_2"


def test_level_initialization(valid_level):
    """A valid level preserves its configuration."""
    assert valid_level.level_id == "level_1"
    assert valid_level.name == "Level 1"
    assert valid_level.time_limit_seconds == 180
    assert len(valid_level.orders) == 3


@pytest.mark.parametrize(
    "field_name",
    ["level_id", "name"],
)
@pytest.mark.parametrize(
    "value",
    ["", " ", "\t\n"],
)
def test_empty_level_identifiers_rejected(
    valid_orders,
    field_name,
    value,
):
    """Level identifiers and names cannot be blank."""
    values = {
        "level_id": "level_1",
        "name": "Level 1",
        "time_limit_seconds": 180,
        "orders": valid_orders,
    }
    values[field_name] = value

    with pytest.raises(ValueError):
        LevelConfig(**values)


@pytest.mark.parametrize(
    "field_name",
    ["level_id", "name"],
)
@pytest.mark.parametrize(
    "value",
    [None, 123, True, 1.5],
)
def test_invalid_level_identifier_types(
    valid_orders,
    field_name,
    value,
):
    """Level identifiers and names must be strings."""
    values = {
        "level_id": "level_1",
        "name": "Level 1",
        "time_limit_seconds": 180,
        "orders": valid_orders,
    }
    values[field_name] = value

    with pytest.raises(TypeError):
        LevelConfig(**values)


@pytest.mark.parametrize(
    "time_limit",
    [0, -1, -100],
)
def test_nonpositive_time_limit_rejected(valid_orders, time_limit):
    """A level must have a positive time limit."""
    with pytest.raises(ValueError):
        LevelConfig(
            "level_1",
            "Level 1",
            time_limit,
            valid_orders,
        )


@pytest.mark.parametrize(
    "time_limit",
    [None, 180.5, "180", True, False],
)
def test_invalid_time_limit_types(valid_orders, time_limit):
    """The time limit must be an integer, excluding booleans."""
    with pytest.raises(TypeError):
        LevelConfig(
            "level_1",
            "Level 1",
            time_limit,
            valid_orders,
        )


def test_empty_order_sequence_rejected():
    """A level must contain at least one order."""
    with pytest.raises(ValueError):
        LevelConfig(
            "level_1",
            "Level 1",
            180,
            (),
        )


@pytest.mark.parametrize(
    "orders",
    [
        [],
        [LevelOrder("customer_1", "drink_1")],
        "customer_1",
        None,
    ],
)
def test_non_tuple_orders_rejected(orders):
    """Level orders must be stored in a tuple."""
    with pytest.raises(TypeError):
        LevelConfig(
            "level_1",
            "Level 1",
            180,
            orders,
        )


@pytest.mark.parametrize(
    "orders",
    [
        ("customer_1",),
        (None,),
        (LevelOrder("customer_1", "drink_1"), "invalid"),
    ],
)
def test_invalid_order_entries_rejected(orders):
    """Each entry must be a LevelOrder instance."""
    with pytest.raises(TypeError):
        LevelConfig(
            "level_1",
            "Level 1",
            180,
            orders,
        )


def test_level_is_immutable(valid_level):
    """A loaded level's configuration cannot be reassigned."""
    with pytest.raises(FrozenInstanceError):
        valid_level.time_limit_seconds = 240


def test_order_sequence_is_preserved(valid_level):
    """Customers appear in exactly the predefined order."""
    customer_ids = tuple(
        order.customer_id for order in valid_level.orders
    )

    assert customer_ids == (
        "customer_1",
        "customer_2",
        "customer_3",
    )


def test_drink_sequence_is_preserved(valid_level):
    """Drink assignments remain in their predefined order."""
    drink_ids = tuple(
        order.drink_id for order in valid_level.orders
    )

    assert drink_ids == (
        "drink_1",
        "drink_2",
        "drink_3",
    )


def test_order_tuple_cannot_be_modified(valid_level):
    """The sequence cannot be modified through list operations."""
    with pytest.raises(AttributeError):
        valid_level.orders.append(
            LevelOrder("customer_4", "drink_1")
        )


def test_equal_level_configurations(valid_orders):
    """Identical level definitions compare equal."""
    first = LevelConfig("level_1", "Level 1", 180, valid_orders)
    second = LevelConfig("level_1", "Level 1", 180, valid_orders)

    assert first == second


def test_different_level_configurations(valid_orders):
    """Different predefined configurations compare unequal."""
    first = LevelConfig("level_1", "Level 1", 180, valid_orders)
    second = LevelConfig("level_2", "Level 2", 180, valid_orders)

    assert first != second
