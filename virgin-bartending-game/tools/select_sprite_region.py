
"""Select crop coordinates interactively from a sprite sheet."""

from pathlib import Path

import pygame


GAME_DIR = Path(__file__).resolve().parents[1]
SOURCE = (
    GAME_DIR / "assets/images/spritesheets/drinks_and_fruits.png"
)

WINDOW_WIDTH = 1100
WINDOW_HEIGHT = 850
HEADER_HEIGHT = 65


class SpriteSelector:
    """Interactive viewer for selecting sprite crop rectangles."""

    def __init__(self) -> None:
        """Initialize the display, image, and selection state."""
        pygame.init()

        self.screen = pygame.display.set_mode(
            (WINDOW_WIDTH, WINDOW_HEIGHT)
        )
        pygame.display.set_caption("Sprite Region Selector")

        self.font = pygame.font.Font(None, 26)
        self.clock = pygame.time.Clock()

        self.sheet = pygame.image.load(str(SOURCE)).convert_alpha()
        self.width, self.height = self.sheet.get_size()

        viewport_height = WINDOW_HEIGHT - HEADER_HEIGHT

        self.scale = min(
            (WINDOW_WIDTH - 20) / self.width,
            (viewport_height - 20) / self.height,
        )
        self.minimum_scale = self.scale

        self.offset_x = (
            WINDOW_WIDTH - self.width * self.scale
        ) / 2
        self.offset_y = (
            HEADER_HEIGHT
            + (viewport_height - self.height * self.scale) / 2
        )

        self.scaled_sheet = self.make_scaled_sheet()

        self.selecting = False
        self.panning = False
        self.start = (0, 0)
        self.current = (0, 0)
        self.last_selection = None
        self.running = True

    def make_scaled_sheet(self) -> pygame.Surface:
        """Create the image displayed at the current zoom."""
        return pygame.transform.smoothscale(
            self.sheet,
            (
                max(1, round(self.width * self.scale)),
                max(1, round(self.height * self.scale)),
            ),
        )

    def source_position(
        self, position: tuple[int, int]
    ) -> tuple[int, int]:
        """Convert window coordinates into source coordinates."""
        x = (position[0] - self.offset_x) / self.scale
        y = (position[1] - self.offset_y) / self.scale

        return (
            max(0, min(self.width, round(x))),
            max(0, min(self.height, round(y))),
        )

    def zoom(self, steps: int) -> None:
        """Zoom around the current mouse position."""
        mouse_x, mouse_y = pygame.mouse.get_pos()

        old_scale = self.scale
        self.scale = max(
            self.minimum_scale,
            min(1.0, self.scale * (1.25 ** steps)),
        )

        ratio = self.scale / old_scale

        self.offset_x = (
            mouse_x - (mouse_x - self.offset_x) * ratio
        )
        self.offset_y = (
            mouse_y - (mouse_y - self.offset_y) * ratio
        )

        self.scaled_sheet = self.make_scaled_sheet()

    def finish_selection(
        self, position: tuple[int, int]
    ) -> None:
        """Finish a selection and print its source rectangle."""
        self.selecting = False
        self.current = self.source_position(position)

        left = min(self.start[0], self.current[0])
        top = min(self.start[1], self.current[1])
        right = max(self.start[0], self.current[0])
        bottom = max(self.start[1], self.current[1])

        width = right - left
        height = bottom - top

        if width <= 0 or height <= 0:
            return

        self.last_selection = (left, top, width, height)

        print(
            f"\nSelected rectangle:\n"
            f"X: {left}\n"
            f"Y: {top}\n"
            f"Width: {width}\n"
            f"Height: {height}\n"
            f"Crop arguments: {left} {top} {width} {height}",
            flush=True,
        )

    def handle_event(self, event: pygame.event.Event) -> None:
        """Process keyboard and mouse input."""
        if event.type == pygame.QUIT:
            self.running = False

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.running = False

        elif event.type == pygame.MOUSEWHEEL:
            self.zoom(event.y)

        elif event.type == pygame.MOUSEBUTTONDOWN:
            self.handle_mouse_down(event)

        elif event.type == pygame.MOUSEBUTTONUP:
            self.handle_mouse_up(event)

        elif event.type == pygame.MOUSEMOTION:
            self.handle_mouse_motion(event)

    def handle_mouse_down(
        self, event: pygame.event.Event
    ) -> None:
        """Start selecting or panning."""
        if event.button == 1:
            self.selecting = True
            self.start = self.source_position(event.pos)
            self.current = self.start

        elif event.button == 3:
            self.panning = True

    def handle_mouse_up(
        self, event: pygame.event.Event
    ) -> None:
        """Stop selecting or panning."""
        if event.button == 3:
            self.panning = False

        elif event.button == 1 and self.selecting:
            self.finish_selection(event.pos)

    def handle_mouse_motion(
        self, event: pygame.event.Event
    ) -> None:
        """Update the selection or image position."""
        if self.selecting:
            self.current = self.source_position(event.pos)

        if self.panning:
            self.offset_x += event.rel[0]
            self.offset_y += event.rel[1]

    def draw_selection(self) -> None:
        """Draw the active or most recent selection."""
        selection = self.last_selection

        if self.selecting:
            left = min(self.start[0], self.current[0])
            top = min(self.start[1], self.current[1])
            right = max(self.start[0], self.current[0])
            bottom = max(self.start[1], self.current[1])

            selection = (
                left, top, right - left, bottom - top
            )

        if selection is None:
            return

        x, y, width, height = selection

        rectangle = pygame.Rect(
            round(self.offset_x + x * self.scale),
            round(self.offset_y + y * self.scale),
            round(width * self.scale),
            round(height * self.scale),
        )

        pygame.draw.rect(
            self.screen, (255, 225, 60), rectangle, 3
        )

    def draw_header(self) -> None:
        """Display controls and image information."""
        pygame.draw.rect(
            self.screen,
            (25, 25, 30),
            (0, 0, WINDOW_WIDTH, HEADER_HEIGHT),
        )

        instructions = (
            "Left drag: Select  |  Wheel: Zoom  |  "
            "Right drag: Pan  |  Esc: Quit"
        )

        label = self.font.render(
            instructions, True, (255, 255, 255)
        )
        self.screen.blit(label, (14, 10))

        zoom_label = self.font.render(
            f"Zoom: {self.scale:.2f}x  |  "
            f"Source: {self.width} x {self.height}",
            True,
            (200, 200, 200),
        )
        self.screen.blit(zoom_label, (14, 36))

    def draw(self) -> None:
        """Render the sprite sheet and selection overlay."""
        self.screen.fill((45, 45, 50))

        self.screen.blit(
            self.scaled_sheet,
            (round(self.offset_x), round(self.offset_y)),
        )

        self.draw_selection()
        self.draw_header()

        pygame.display.flip()

    def run(self) -> None:
        """Run the interactive selection window."""
        try:
            while self.running:
                for event in pygame.event.get():
                    self.handle_event(event)

                self.draw()
                self.clock.tick(30)
        finally:
            pygame.quit()


def main() -> None:
    """Launch the sprite selector."""
    selector = SpriteSelector()
    selector.run()


if __name__ == "__main__":
    main()
