
"""Unit and property-based tests for the Button class."""

from unittest.mock import Mock

import pygame
import pytest
from hypothesis import given, strategies as st

from bartending_game.presentation.buttons import Button


def make_button(callback: Mock | None = None) -> Button:
    """Create a text button for testing."""
    action = callback if callback is not None else Mock()

    return Button(
        pygame.Rect(10, 20, 100, 50),
        action,
        label="Test",
    )


def make_mouse_event(
    position: tuple[int, int],
    button: int = 1,
) -> pygame.event.Event:
    """Create a simulated mouse button event."""
    return pygame.event.Event(
        pygame.MOUSEBUTTONDOWN,
        {"pos": position, "button": button},
    )


def test_text_button_initialization() -> None:
    """A text-based button stores the correct dimensions."""
    button = make_button()

    assert button.rect == pygame.Rect(10, 20, 100, 50)


def test_image_button_initialization() -> None:
    """An image-based button accepts a correctly sized image."""
    image = pygame.Surface((100, 50))

    button = Button(
        pygame.Rect(10, 20, 100, 50),
        Mock(),
        image=image,
    )

    assert button.rect.size == image.get_size()


@pytest.mark.parametrize(
    "size",
    [(0, 50), (100, 0), (-1, 50), (100, -1)],
)
def test_invalid_button_dimensions(
    size: tuple[int, int],
) -> None:
    """Buttons cannot have nonpositive dimensions."""
    with pytest.raises(ValueError):
        Button(
            pygame.Rect((10, 20), size),
            Mock(),
            label="Invalid",
        )


def test_missing_button_content() -> None:
    """A button must provide an image or label."""
    with pytest.raises(ValueError):
        Button(pygame.Rect(0, 0, 100, 50), Mock())


def test_multiple_button_content() -> None:
    """A button cannot provide an image and label together."""
    image = pygame.Surface((100, 50))

    with pytest.raises(ValueError):
        Button(
            pygame.Rect(0, 0, 100, 50),
            Mock(),
            image=image,
            label="Both",
        )


def test_wrong_image_dimensions() -> None:
    """The image must fit the button's rectangle."""
    image = pygame.Surface((50, 25))

    with pytest.raises(ValueError):
        Button(
            pygame.Rect(0, 0, 100, 50),
            Mock(),
            image=image,
        )


def test_hitbox_is_defensively_copied() -> None:
    """Changing external rectangles cannot modify the button."""
    original = pygame.Rect(10, 20, 100, 50)
    button = Button(original, Mock(), label="Test")

    original.move_ip(200, 200)
    returned = button.rect
    returned.move_ip(300, 300)

    assert button.rect == pygame.Rect(10, 20, 100, 50)


def test_left_click_activates_callback() -> None:
    """A left click inside the button activates its action."""
    callback = Mock()
    button = make_button(callback)

    activated = button.handle_event(
        make_mouse_event((50, 40))
    )

    assert activated is True
    callback.assert_called_once_with()


def test_click_outside_does_not_activate() -> None:
    """Clicking outside the button does not activate it."""
    callback = Mock()
    button = make_button(callback)

    activated = button.handle_event(
        make_mouse_event((200, 200))
    )

    assert activated is False
    callback.assert_not_called()


def test_right_click_does_not_activate() -> None:
    """Right mouse clicks do not activate the button."""
    callback = Mock()
    button = make_button(callback)

    activated = button.handle_event(
        make_mouse_event((50, 40), button=3)
    )

    assert activated is False
    callback.assert_not_called()


def test_other_events_are_ignored() -> None:
    """Non-mouse-button events are ignored."""
    callback = Mock()
    button = make_button(callback)

    event = pygame.event.Event(
        pygame.KEYDOWN,
        {"key": pygame.K_SPACE},
    )

    assert button.handle_event(event) is False
    callback.assert_not_called()


def test_draw_image_button() -> None:
    """An image-based button draws at the expected location."""
    surface = pygame.Surface((200, 150))
    surface.fill((0, 0, 0))

    image = pygame.Surface((100, 50))
    image.fill((200, 50, 25))

    button = Button(
        pygame.Rect(10, 20, 100, 50),
        Mock(),
        image=image,
    )

    button.draw(surface)

    assert surface.get_at((10, 20))[:3] == (200, 50, 25)
    assert surface.get_at((0, 0))[:3] == (0, 0, 0)


def test_draw_text_button() -> None:
    """A text button renders its background."""
    pygame.font.init()

    try:
        surface = pygame.Surface((200, 150))
        surface.fill((0, 0, 0))

        button = make_button()
        button.draw(surface)

        assert surface.get_at((20, 25))[:3] == (
            Button.BACKGROUND_COLOR
        )
    finally:
        pygame.font.quit()


@given(
    x=st.integers(min_value=-100, max_value=200),
    y=st.integers(min_value=-100, max_value=150),
)
def test_hitbox_property(x: int, y: int) -> None:
    """A point activates a button exactly when it is inside."""
    callback = Mock()
    button = make_button(callback)

    expected = 10 <= x < 110 and 20 <= y < 70

    assert button.contains((x, y)) is expected

    activated = button.handle_event(
        make_mouse_event((x, y))
    )

    assert activated is expected

    if expected:
        callback.assert_called_once_with()
    else:
        callback.assert_not_called()
