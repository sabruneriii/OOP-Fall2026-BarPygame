
"""Tests for the game's extracted PNG sprites."""

from pathlib import Path

import pygame
import pytest


SPRITE_DIR = (
    Path(__file__).resolve().parents[1]
    / "assets"
    / "images"
    / "sprites"
)

SPRITES = [
    # Customer 1
    "customers/customer_1/full_body.png",
    "customers/customer_1/portrait_neutral.png",
    "customers/customer_1/portrait_displeased.png",

    # Customer 2
    "customers/customer_2/full_body.png",
    "customers/customer_2/portrait_neutral.png",
    "customers/customer_2/portrait_winking.png",

    # Customer 3
    "customers/customer_3/full_body.png",
    "customers/customer_3/portrait_neutral.png",
    "customers/customer_3/portrait_happy.png",

    # Preparation tools
    "tools/cocktail_shaker.png",
    "tools/fruit_peeler.png",

    # Glassware
    "glassware/empty_stemmed_glass.png",
    "glassware/empty_martini_glass.png",
    "glassware/filled_glass_1.png",
    "glassware/filled_glass_2.png",
    "glassware/filled_glass_3.png",

    # Ingredients
    "ingredients/bottle_red.png",
    "ingredients/bottle_blue.png",
    "ingredients/bottle_yellow.png",

    # Garnishes
    "garnishes/orange.png",
    "garnishes/orange_slice.png",
    "garnishes/orange_peel.png",
    "garnishes/cherry.png",
    "garnishes/cherry_slice.png",

    # Completed drinks
    "completed_drinks/completed_drink_1.png",
    "completed_drinks/completed_drink_2.png",
    "completed_drinks/completed_drink_3.png",

    # User interface
    "ui/play_button.png",
    "ui/exit_button.png",
    "ui/settings_button.png",
    "ui/cursor.png",
]


@pytest.mark.parametrize("filename", SPRITES)
def test_sprite_loads(filename: str) -> None:
    """Verify each sprite exists, loads, and has transparency."""
    path = SPRITE_DIR / filename

    assert path.is_file(), f"Missing sprite: {path}"

    image = pygame.image.load(str(path))

    assert image.get_width() > 0
    assert image.get_height() > 0

    assert image.get_flags() & pygame.SRCALPHA, (
        f"Sprite lacks per-pixel alpha: {filename}"
    )

    bounds = image.get_bounding_rect(min_alpha=1)

    assert bounds.width > 0
    assert bounds.height > 0


def test_sprite_inventory() -> None:
    """Verify the expected sprite collection is complete."""
    actual = {
        str(path.relative_to(SPRITE_DIR))
        for path in SPRITE_DIR.rglob("*.png")
    }

    assert actual == set(SPRITES)
