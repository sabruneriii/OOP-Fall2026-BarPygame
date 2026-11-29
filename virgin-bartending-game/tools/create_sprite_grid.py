
"""Create a coordinate-grid reference for sprite extraction."""

from pathlib import Path

import pygame


GAME_DIR = Path(__file__).resolve().parents[1]
SOURCE = GAME_DIR / "assets/images/spritesheets/drinks_and_fruits.png"
OUTPUT = GAME_DIR / "docs/sprite-preparation/drinks_grid.png"

GRID_SPACING = 250


def main() -> None:
    """Overlay a coordinate grid without changing the original image."""
    pygame.init()

    try:
        # Initialize a minimal display for convert_alpha().
        pygame.display.set_mode((1, 1))

        image = pygame.image.load(str(SOURCE)).convert_alpha()
        width, height = image.get_size()

        # Make a separate canvas to preserve the original sheet.
        canvas = pygame.Surface((width, height), pygame.SRCALPHA)
        canvas.fill((55, 55, 55, 255))
        canvas.blit(image, (0, 0))

        font = pygame.font.SysFont(None, 38)

        for x in range(0, width, GRID_SPACING):
            pygame.draw.line(
                canvas, (255, 80, 80), (x, 0), (x, height), 2
            )
            label = font.render(str(x), True, (255, 255, 255))
            canvas.blit(label, (x + 5, 5))

        for y in range(0, height, GRID_SPACING):
            pygame.draw.line(
                canvas, (255, 80, 80), (0, y), (width, y), 2
            )
            label = font.render(str(y), True, (255, 255, 255))
            canvas.blit(label, (5, y + 5))

        OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        pygame.image.save(canvas, str(OUTPUT))

        print(f"Grid saved: {OUTPUT}")
        print(f"Dimensions: {width} x {height}")
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
