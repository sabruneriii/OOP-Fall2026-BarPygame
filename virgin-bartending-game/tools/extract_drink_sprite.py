
"""Extract one sprite from the original drinks and fruits sheet."""

import argparse
from pathlib import Path

import pygame


GAME_DIR = Path(__file__).resolve().parents[1]
SOURCE = (
    GAME_DIR / "assets/images/spritesheets/drinks_and_fruits.png"
)
OUTPUT_DIR = GAME_DIR / "assets/images/sprites"


def main() -> None:
    """Extract a sprite from a user-specified rectangle."""
    parser = argparse.ArgumentParser()

    parser.add_argument("category")
    parser.add_argument("name")
    parser.add_argument("x", type=int)
    parser.add_argument("y", type=int)
    parser.add_argument("width", type=int)
    parser.add_argument("height", type=int)

    args = parser.parse_args()

    sheet = pygame.image.load(str(SOURCE))
    rectangle = pygame.Rect(
        args.x, args.y, args.width, args.height
    )

    if (
        rectangle.width <= 0
        or rectangle.height <= 0
        or not sheet.get_rect().contains(rectangle)
    ):
        parser.error("Crop rectangle is outside the source image.")

    region = sheet.subsurface(rectangle)

    bounds = region.get_bounding_rect(min_alpha=1)

    if bounds.width == 0 or bounds.height == 0:
        parser.error("The selected region contains no visible pixels.")

    # Add padding and clip it to the selected region.
    bounds = bounds.inflate(20, 20).clip(region.get_rect())

    if bounds.width == 0 or bounds.height == 0:
        parser.error("The padded sprite region is empty.")

    sprite = region.subsurface(bounds).copy()

    destination = OUTPUT_DIR / args.category
    destination.mkdir(parents=True, exist_ok=True)

    output = destination / f"{args.name}.png"

    if output.exists():
        parser.error(f"Output already exists: {output}")

    pygame.image.save(sprite, str(output))

    print(f"Created: {output}")
    print(f"Sprite size: {sprite.get_size()}")


if __name__ == "__main__":
    main()
