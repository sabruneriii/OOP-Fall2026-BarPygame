
"""Unit tests for timed gameplay session management."""

from math import inf, nan

import pytest

from bartending_game.gameplay.session import (
    GameSession,
    SessionStatus,
)
from bartending_game.models.catalog import get_customer, get_drink
from bartending_game.models.level import LevelConfig, LevelOrder
from bartending_game.persistence.levels import LevelLoader


@pytest.fixture
def level():
    """Create a deterministic level with three customer orders."""
    return LevelConfig(
        level_id="test_level",
        name="Test Level",
        time_limit_seconds=180,
        orders=(
            LevelOrder("customer_1", "drink_1"),
            LevelOrder("customer_2", "drink_2"),
            LevelOrder("customer_3", "drink_3"),
        ),
    )


@pytest.fixture
def session(level):
    """Create a fresh gameplay session."""
    return GameSession(level)


def test_session_initialization(session, level):
    """A new session begins with the expected values."""
    assert session.level is level
    assert session.status is SessionStatus.ACTIVE
    assert session.remaining_time == 180.0
    assert session.completed_orders == 0


def test_initial_order(session):
    """The first predefined order is active initially."""
    assert session.current_order == LevelOrder(
        "customer_1", "drink_1"
    )


def test_initial_customer(session):
    """The active customer resolves through the catalog."""
    assert session.current_customer is get_customer("customer_1")


def test_initial_drink(session):
    """The active drink resolves through the catalog."""
    assert session.current_drink is get_drink("drink_1")


def test_production_level_starts_correctly():
    """The shipped Level 1 configuration starts correctly."""
    level = LevelLoader().load("level_1")
    session = GameSession(level)

    assert session.level.level_id == "level_1"
    assert session.remaining_time == 180.0
    assert session.current_customer is get_customer("customer_1")
    assert session.current_drink is get_drink("drink_1")


@pytest.mark.parametrize(
    "invalid_level",
    [None, "level_1", 123, True, 1.5],
)
def test_invalid_level_type_rejected(invalid_level):
    """GameSession requires a LevelConfig."""
    with pytest.raises(TypeError):
        GameSession(invalid_level)


def test_unknown_customer_rejected():
    """A level cannot reference an undefined customer."""
    level = LevelConfig(
        level_id="invalid_customer",
        name="Invalid Customer",
        time_limit_seconds=180,
        orders=(
            LevelOrder("customer_99", "drink_1"),
        ),
    )

    with pytest.raises(KeyError):
        GameSession(level)


def test_unknown_drink_rejected():
    """A level cannot reference an undefined drink."""
    level = LevelConfig(
        level_id="invalid_drink",
        name="Invalid Drink",
        time_limit_seconds=180,
        orders=(
            LevelOrder("customer_1", "drink_99"),
        ),
    )

    with pytest.raises(KeyError):
        GameSession(level)


def test_all_references_validated_before_start():
    """Invalid later orders are rejected during initialization."""
    level = LevelConfig(
        level_id="invalid_later_order",
        name="Invalid Later Order",
        time_limit_seconds=180,
        orders=(
            LevelOrder("customer_1", "drink_1"),
            LevelOrder("customer_2", "drink_2"),
            LevelOrder("customer_3", "drink_99"),
        ),
    )

    with pytest.raises(KeyError):
        GameSession(level)


def test_timer_decreases(session):
    """Elapsed time reduces the remaining session time."""
    session.update(10.0)

    assert session.remaining_time == 170.0
    assert session.status is SessionStatus.ACTIVE


def test_fractional_timer_update(session):
    """The timer supports fractional seconds."""
    session.update(0.5)

    assert session.remaining_time == 179.5


def test_multiple_timer_updates(session):
    """Multiple updates accumulate elapsed time."""
    session.update(10.0)
    session.update(20.0)
    session.update(0.5)

    assert session.remaining_time == 149.5


def test_zero_delta_is_valid(session):
    """Updating with zero seconds changes nothing."""
    session.update(0.0)

    assert session.remaining_time == 180.0
    assert session.status is SessionStatus.ACTIVE


def test_integer_delta_is_valid(session):
    """Integer elapsed-time values are accepted."""
    session.update(30)

    assert session.remaining_time == 150.0


@pytest.mark.parametrize(
    "invalid_delta",
    [None, "10", [], {}, True, False],
)
def test_invalid_delta_types_rejected(session, invalid_delta):
    """Elapsed time must be a numeric non-boolean value."""
    with pytest.raises(TypeError):
        session.update(invalid_delta)


@pytest.mark.parametrize(
    "invalid_delta",
    [-1.0, -0.1, nan, inf, -inf],
)
def test_invalid_delta_values_rejected(session, invalid_delta):
    """Negative and non-finite elapsed times are rejected."""
    with pytest.raises(ValueError):
        session.update(invalid_delta)


def test_invalid_update_preserves_time(session):
    """Rejected timer updates do not modify the session."""
    with pytest.raises(ValueError):
        session.update(-5.0)

    assert session.remaining_time == 180.0
    assert session.status is SessionStatus.ACTIVE


def test_timer_reaches_zero(session):
    """Exactly exhausting the timer causes a timeout."""
    session.update(180.0)

    assert session.remaining_time == 0.0
    assert session.status is SessionStatus.TIMED_OUT


def test_timer_cannot_be_negative(session):
    """Elapsed time beyond the limit is clamped to zero."""
    session.update(500.0)

    assert session.remaining_time == 0.0
    assert session.status is SessionStatus.TIMED_OUT


def test_timeout_removes_active_order(session):
    """Timed-out sessions no longer expose an active order."""
    session.update(180.0)

    assert session.current_order is None
    assert session.current_customer is None
    assert session.current_drink is None


def test_timeout_preserves_completed_orders(session):
    """Previously completed orders remain counted."""
    session.complete_order()
    session.update(180.0)

    assert session.completed_orders == 1
    assert session.status is SessionStatus.TIMED_OUT


def test_timer_does_not_advance_after_timeout(session):
    """A timed-out session cannot lose additional time."""
    session.update(180.0)
    session.update(20.0)

    assert session.remaining_time == 0.0


def test_complete_first_order(session):
    """Completing an order advances to the next customer."""
    session.complete_order()

    assert session.completed_orders == 1
    assert session.status is SessionStatus.ACTIVE
    assert session.current_order == LevelOrder(
        "customer_2", "drink_2"
    )
    assert session.current_customer is get_customer("customer_2")
    assert session.current_drink is get_drink("drink_2")


def test_complete_second_order(session):
    """Order progression follows the predefined sequence."""
    session.complete_order()
    session.complete_order()

    assert session.completed_orders == 2
    assert session.current_order == LevelOrder(
        "customer_3", "drink_3"
    )
    assert session.current_customer is get_customer("customer_3")
    assert session.current_drink is get_drink("drink_3")


def test_complete_all_orders(session):
    """Finishing every order completes the session."""
    session.complete_order()
    session.complete_order()
    session.complete_order()

    assert session.completed_orders == 3
    assert session.status is SessionStatus.COMPLETED
    assert session.current_order is None
    assert session.current_customer is None
    assert session.current_drink is None


def test_completion_preserves_remaining_time(session):
    """Completing orders does not consume or reset time."""
    session.update(25.0)

    for _ in range(3):
        session.complete_order()

    assert session.remaining_time == 155.0
    assert session.status is SessionStatus.COMPLETED


def test_timer_does_not_advance_after_completion(session):
    """Completed sessions retain their remaining time."""
    for _ in range(3):
        session.complete_order()

    session.update(60.0)

    assert session.remaining_time == 180.0
    assert session.status is SessionStatus.COMPLETED


def test_cannot_complete_order_after_timeout(session):
    """Orders cannot be completed after time expires."""
    session.update(180.0)

    with pytest.raises(RuntimeError):
        session.complete_order()

    assert session.completed_orders == 0


def test_cannot_complete_order_after_completion(session):
    """Orders cannot advance beyond the final customer."""
    for _ in range(3):
        session.complete_order()

    with pytest.raises(RuntimeError):
        session.complete_order()

    assert session.completed_orders == 3


def test_completion_does_not_reset_timer(session):
    """Moving between customers preserves the session timer."""
    session.update(40.0)
    session.complete_order()

    assert session.remaining_time == 140.0
    assert session.current_order == LevelOrder(
        "customer_2", "drink_2"
    )


def test_session_uses_fixed_order_sequence(session):
    """All orders are presented in their configured order."""
    observed_orders = []

    while session.status is SessionStatus.ACTIVE:
        observed_orders.append(session.current_order)
        session.complete_order()

    assert observed_orders == [
        LevelOrder("customer_1", "drink_1"),
        LevelOrder("customer_2", "drink_2"),
        LevelOrder("customer_3", "drink_3"),
    ]


def test_single_order_level_completes():
    """A level with one order completes after one drink."""
    level = LevelConfig(
        level_id="single_order",
        name="Single Order",
        time_limit_seconds=30,
        orders=(LevelOrder("customer_1", "drink_1"),),
    )
    session = GameSession(level)

    assert session.status is SessionStatus.ACTIVE

    session.complete_order()

    assert session.completed_orders == 1
    assert session.status is SessionStatus.COMPLETED
    assert session.current_order is None


def test_separate_sessions_are_independent(level):
    """Session instances do not share runtime progress."""
    first = GameSession(level)
    second = GameSession(level)

    first.update(15.0)
    first.complete_order()

    assert first.completed_orders == 1
    assert first.remaining_time == 165.0

    assert second.completed_orders == 0
    assert second.remaining_time == 180.0
    assert second.status is SessionStatus.ACTIVE


def test_session_does_not_modify_level(level):
    """Runtime changes do not alter the level configuration."""
    session = GameSession(level)

    session.update(60.0)
    session.complete_order()

    assert level.time_limit_seconds == 180
    assert level.orders[0] == LevelOrder(
        "customer_1", "drink_1"
    )


def test_session_does_not_store_score(session):
    """Scoring belongs to the future Strategy implementation."""
    assert not hasattr(session, "score")
