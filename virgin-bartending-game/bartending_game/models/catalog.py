
"""Predefined customers and drinks available throughout the game."""

from types import MappingProxyType
from typing import Mapping

from bartending_game.models.customer import Customer
from bartending_game.models.drink import Drink


def _customer(customer_id: str, name: str, alternate: str) -> Customer:
    """Build a customer definition using the shared sprite layout."""
    directory = f"images/sprites/customers/{customer_id}"

    return Customer(
        customer_id=customer_id,
        name=name,
        full_body_sprite=f"{directory}/full_body.png",
        neutral_portrait=f"{directory}/portrait_neutral.png",
        alternate_portrait=f"{directory}/{alternate}.png",
    )


_CUSTOMERS: Mapping[str, Customer] = MappingProxyType({
    "customer_1": _customer(
        "customer_1", "Customer 1", "portrait_displeased"
    ),
    "customer_2": _customer(
        "customer_2", "Customer 2", "portrait_winking"
    ),
    "customer_3": _customer(
        "customer_3", "Customer 3", "portrait_happy"
    ),
})


_DRINKS: Mapping[str, Drink] = MappingProxyType({
    "drink_1": Drink(
        drink_id="drink_1",
        name="Drink 1",
        glass_id="stemmed",
        ingredient_id="red",
        garnish_id="orange_peel",
        completed_sprite=(
            "images/sprites/completed_drinks/completed_drink_1.png"
        ),
    ),
    "drink_2": Drink(
        drink_id="drink_2",
        name="Drink 2",
        glass_id="martini",
        ingredient_id="blue",
        garnish_id="orange_peel",
        completed_sprite=(
            "images/sprites/completed_drinks/completed_drink_2.png"
        ),
    ),
    "drink_3": Drink(
        drink_id="drink_3",
        name="Drink 3",
        glass_id="martini",
        ingredient_id="yellow",
        garnish_id="cherry_slice",
        completed_sprite=(
            "images/sprites/completed_drinks/completed_drink_3.png"
        ),
    ),
})


def get_customer(customer_id: str) -> Customer:
    """Return a predefined customer by ID.

    Raises:
        KeyError: If the customer is not defined.
    """
    return _CUSTOMERS[customer_id]


def get_drink(drink_id: str) -> Drink:
    """Return a predefined drink by ID.

    Raises:
        KeyError: If the drink is not defined.
    """
    return _DRINKS[drink_id]


def get_customers() -> Mapping[str, Customer]:
    """Return a read-only view of all predefined customers."""
    return _CUSTOMERS


def get_drinks() -> Mapping[str, Drink]:
    """Return a read-only view of all predefined drinks."""
    return _DRINKS
