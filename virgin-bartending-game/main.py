
"""Entry point for the Virgin Bartending Game."""

from bartending_game.application.app import GameApp


def main() -> None:
    """Create and run the game application."""
    GameApp().run()


if __name__ == "__main__":  # pragma: no cover
    main()
