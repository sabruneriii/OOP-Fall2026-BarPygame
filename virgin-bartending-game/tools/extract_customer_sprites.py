
"""Extract individual customer illustrations from PNG sheets."""

import argparse
from pathlib import Path

import pygame


GAME_DIR = Path(__file__).resolve().parents[1]
IMAGE_DIR = GAME_DIR / "assets" / "images"

# Output names for each customer's illustrations.
# Customers 2 and 3 use temporary names until reviewed.
CUSTOMER_SPRITES = {
    1: (
        "full_body.png",
        "portrait_displeased.png",
        "portrait_neutral.png",
    ),
    2: (
        "full_body.png",
        "portrait_neutral.png",
        "portrait_winking.png",
    ),
    3: (
        "full_body.png",
        "portrait_neutral.png",
        "portrait_happy.png",
    ),
}


def extract_customer(customer_number: int) -> None:
    """Extract illustrations from the selected customer sheet."""
    source = (
        IMAGE_DIR / "characters"
        / f"character_{customer_number}.png"
    )

    destination = (
        IMAGE_DIR / "sprites" / "customers"
        / f"customer_{customer_number}"
    )

    if not source.is_file():
        raise FileNotFoundError(source)

    names = CUSTOMER_SPRITES[customer_number]

    # Refuse to overwrite previously extracted artwork.
    existing = [
        name for name in names
        if (destination / name).exists()
    ]

    if existing:
        raise FileExistsError(
            f"Sprites already exist in {destination}: {existing}"
        )

    sheet = pygame.image.load(str(source))
    width, height = sheet.get_size()

    # Initial extraction regions.
    # These must be visually checked for each customer.
    boundaries = (0, width // 3, 2 * width // 3, width)

    sprites = []

    for index, filename in enumerate(names):
        left = boundaries[index]
        right = boundaries[index + 1]

        region = sheet.subsurface(
            pygame.Rect(left, 0, right - left, height)
        )

        bounds = region.get_bounding_rect(min_alpha=1)

        if bounds.width == 0 or bounds.height == 0:
            raise ValueError(
                f"No visible artwork found for {filename}"
            )

        # Add transparent padding without crossing region edges.
        bounds = bounds.inflate(20, 20).clip(region.get_rect())

        sprite = region.subsurface(bounds).copy()
        sprites.append((filename, sprite))

    destination.mkdir(parents=True, exist_ok=True)

    for filename, sprite in sprites:
        output = destination / filename
        pygame.image.save(sprite, str(output))

        print(
            f"Created {output.relative_to(GAME_DIR)} "
            f"({sprite.get_width()} x {sprite.get_height()})"
        )


def main() -> None:
    """Run the customer sprite extraction utility."""
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "customer",
        type=int,
        choices=(1, 2, 3),
        help="Customer sheet to extract",
    )

    args = parser.parse_args()
    extract_customer(args.customer)


if __name__ == "__main__":
    main()
