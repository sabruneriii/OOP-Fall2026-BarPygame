
"""Tests for the reusable horizontal Slider component."""

from unittest.mock import Mock

import pygame
import pytest
from hypothesis import given, strategies as st

from bartending_game.presentation.sliders import Slider


SLIDER_RECT = pygame.Rect(100, 200, 400, 40)


def make_slider(
    value: float = 0.5,
    callback: Mock | None = None,
) -> Slider:
    """Create a slider with a controlled callback."""
    if callback is None:
        callback = Mock()

    return Slider(
        SLIDER_RECT,
        "Music Volume",
        value,
        callback,
    )


def mouse_event(
    event_type: int,
    x: int,
    y: int = 220,
    button: int = 1,
) -> pygame.event.Event:
    """Create a mouse event for slider testing."""
    return pygame.event.Event(
        event_type,
        {"pos": (x, y), "button": button},
    )


def test_slider_initialization() -> None:
    """The slider retains its label-independent input state."""
    slider = make_slider(0.5)

    assert slider.value == 0.5
    assert slider.rect == SLIDER_RECT


def test_slider_rect_is_defensively_copied() -> None:
    """Callers cannot change the slider's rectangle."""
    slider = make_slider()

    copied = slider.rect
    copied.x = 900

    assert slider.rect == SLIDER_RECT


@pytest.mark.parametrize(
    "size",
    [(0, 40), (1, 40), (-10, 40), (400, 0), (400, -5)],
)
def test_invalid_slider_dimensions(
    size: tuple[int, int],
) -> None:
    """Invalid rectangles cannot construct sliders."""
    rect = pygame.Rect((100, 200), size)

    with pytest.raises(ValueError):
        Slider(rect, "Volume", 0.5, Mock())


def test_empty_label_rejected() -> None:
    """A slider requires a visible label."""
    with pytest.raises(ValueError):
        Slider(SLIDER_RECT, "", 0.5, Mock())


@pytest.mark.parametrize("value", [0.0, 0.5, 1.0])
def test_valid_initial_values(value: float) -> None:
    """The normalized boundaries are accepted."""
    assert make_slider(value).value == value


@pytest.mark.parametrize(
    "value",
    [-0.1, 1.1, float("nan"), float("inf"), float("-inf")],
)
def test_invalid_initial_values(value: float) -> None:
    """Out-of-range and nonfinite values are rejected."""
    with pytest.raises(ValueError):
        make_slider(value)


@pytest.mark.parametrize("value", [None, "0.5", True, False])
def test_invalid_value_types(value: object) -> None:
    """Incorrect value types are rejected."""
    with pytest.raises(TypeError):
        Slider(SLIDER_RECT, "Volume", value, Mock())  # type: ignore[arg-type]


def test_set_value_does_not_notify() -> None:
    """Programmatic synchronization does not invoke callbacks."""
    callback = Mock()
    slider = make_slider(callback=callback)

    slider.set_value(0.75)

    assert slider.value == 0.75
    callback.assert_not_called()


def test_invalid_set_value_preserves_previous() -> None:
    """An invalid update leaves the current value unchanged."""
    slider = make_slider(0.4)

    with pytest.raises(ValueError):
        slider.set_value(1.5)

    assert slider.value == 0.4


def test_left_click_updates_value() -> None:
    """Clicking the rightmost position selects full volume."""
    callback = Mock()
    slider = make_slider(0.5, callback)

    handled = slider.handle_event(
        mouse_event(pygame.MOUSEBUTTONDOWN, 499)
    )

    assert handled is True
    assert slider.value == 1.0
    callback.assert_called_once_with(1.0)


def test_left_click_selects_minimum() -> None:
    """Clicking the leftmost position selects zero."""
    callback = Mock()
    slider = make_slider(0.5, callback)

    slider.handle_event(
        mouse_event(pygame.MOUSEBUTTONDOWN, 100)
    )

    assert slider.value == 0.0
    callback.assert_called_once_with(0.0)


def test_click_outside_is_ignored() -> None:
    """A click outside the track does not start dragging."""
    callback = Mock()
    slider = make_slider(callback=callback)

    handled = slider.handle_event(
        mouse_event(pygame.MOUSEBUTTONDOWN, 50)
    )

    assert handled is False
    assert slider.value == 0.5
    callback.assert_not_called()


def test_right_click_is_ignored() -> None:
    """Right mouse clicks cannot modify the slider."""
    callback = Mock()
    slider = make_slider(callback=callback)

    handled = slider.handle_event(
        mouse_event(pygame.MOUSEBUTTONDOWN, 499, button=3)
    )

    assert handled is False
    callback.assert_not_called()


def test_dragging_updates_value() -> None:
    """Dragging the mouse updates the selected value."""
    callback = Mock()
    slider = make_slider(0.0, callback)

    slider.handle_event(
        mouse_event(pygame.MOUSEBUTTONDOWN, 100)
    )

    handled = slider.handle_event(
        mouse_event(pygame.MOUSEMOTION, 499)
    )

    assert handled is True
    assert slider.value == 1.0
    callback.assert_called_once_with(1.0)


def test_dragging_clamps_beyond_track() -> None:
    """Dragging beyond the track remains within valid limits."""
    slider = make_slider(0.5)

    slider.handle_event(
        mouse_event(pygame.MOUSEBUTTONDOWN, 300)
    )

    slider.handle_event(
        mouse_event(pygame.MOUSEMOTION, -100)
    )
    assert slider.value == 0.0

    slider.handle_event(
        mouse_event(pygame.MOUSEMOTION, 1000)
    )
    assert slider.value == 1.0


def test_release_ends_dragging() -> None:
    """Mouse release prevents further motion updates."""
    callback = Mock()
    slider = make_slider(0.5, callback)

    slider.handle_event(
        mouse_event(pygame.MOUSEBUTTONDOWN, 100)
    )

    handled = slider.handle_event(
        mouse_event(pygame.MOUSEBUTTONUP, 499)
    )

    assert handled is True
    assert slider.value == 1.0

    callback.reset_mock()

    handled = slider.handle_event(
        mouse_event(pygame.MOUSEMOTION, 100)
    )

    assert handled is False
    assert slider.value == 1.0
    callback.assert_not_called()


def test_motion_without_dragging_is_ignored() -> None:
    """Mouse motion alone cannot modify the slider."""
    callback = Mock()
    slider = make_slider(callback=callback)

    handled = slider.handle_event(
        mouse_event(pygame.MOUSEMOTION, 499)
    )

    assert handled is False
    callback.assert_not_called()


def test_release_without_dragging_is_ignored() -> None:
    """An unrelated mouse release does nothing."""
    slider = make_slider()

    assert slider.handle_event(
        mouse_event(pygame.MOUSEBUTTONUP, 499)
    ) is False


def test_click_at_existing_value_does_not_notify() -> None:
    """Unchanged values do not trigger callbacks."""
    callback = Mock()
    slider = make_slider(0.0, callback)

    slider.handle_event(
        mouse_event(pygame.MOUSEBUTTONDOWN, 100)
    )

    callback.assert_not_called()


def test_slider_draw() -> None:
    """Rendering places the handle at the expected position."""
    pygame.font.init()

    try:
        slider = make_slider(0.0)
        surface = pygame.Surface((640, 360))
        surface.fill((0, 0, 0))

        slider.draw(surface)

        assert surface.get_at((100, 220))[:3] == (
            Slider.KNOB_COLOR
        )
    finally:
        pygame.font.quit()


@given(
    value=st.floats(
        min_value=0.0,
        max_value=1.0,
        allow_nan=False,
        allow_infinity=False,
    )
)
def test_valid_value_property(value: float) -> None:
    """Every valid normalized value is stored accurately."""
    slider = make_slider(value)
    assert slider.value == value


@given(x=st.integers(min_value=-1000, max_value=2000))
def test_mouse_mapping_property(x: int) -> None:
    """Mouse coordinates always map to valid normalized values."""
    slider = make_slider(0.5)

    slider.handle_event(
        mouse_event(pygame.MOUSEBUTTONDOWN, 300)
    )

    slider.handle_event(
        mouse_event(pygame.MOUSEMOTION, x)
    )

    expected_x = max(100, min(x, 499))
    expected = (expected_x - 100) / 399

    assert slider.value == pytest.approx(expected)
    assert 0.0 <= slider.value <= 1.0
