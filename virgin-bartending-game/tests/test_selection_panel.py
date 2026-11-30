
"""Tests for the clickable minigame selection panel."""

from unittest.mock import Mock

import pygame
import pytest

from bartending_game.gameplay.minigames.garnish import GarnishSelection
from bartending_game.gameplay.minigames.glass import GlassSelection
from bartending_game.gameplay.minigames.liquid import LiquidSelection
from bartending_game.gameplay.preparation import PreparationStage
from bartending_game.models.catalog import get_drink
from bartending_game.presentation.selection_assets import (
    get_option_sprite,
)
from bartending_game.presentation.selection_panel import SelectionPanel


@pytest.fixture
def panel_assets():
    """Provide an asset manager mock returning matching surfaces."""
    assets = Mock()
    assets.get_scaled_image.side_effect = (
        lambda path, size: pygame.Surface(size)
    )
    return assets


@pytest.fixture
def glass_panel(panel_assets):
    """Build a glass selection panel and capture its callback."""
    on_select = Mock()
    panel = SelectionPanel(
        panel_assets,
        PreparationStage.GLASS,
        GlassSelection(get_drink("drink_1")),
        on_select,
    )
    return panel, on_select


@pytest.mark.parametrize(
    "stage,selection_class,expected_count",
    [
        (PreparationStage.GLASS, GlassSelection, 2),
        (PreparationStage.LIQUID, LiquidSelection, 3),
        (PreparationStage.GARNISH, GarnishSelection, 5),
    ],
)
def test_panel_creates_correct_number_of_buttons(
    panel_assets,
    stage,
    selection_class,
    expected_count,
):
    """Each preparation stage creates one button per choice."""
    panel = SelectionPanel(
        panel_assets,
        stage,
        selection_class(get_drink("drink_1")),
        Mock(),
    )

    assert panel.stage is stage
    assert len(panel.buttons) == expected_count


def test_panel_loads_glass_sprites(panel_assets):
    """Glass buttons load both configured glassware images."""
    SelectionPanel(
        panel_assets,
        PreparationStage.GLASS,
        GlassSelection(get_drink("drink_1")),
        Mock(),
    )

    assert panel_assets.get_scaled_image.call_count == 2

    for option in ("stemmed", "martini"):
        panel_assets.get_scaled_image.assert_any_call(
            get_option_sprite(PreparationStage.GLASS, option),
            SelectionPanel.OPTION_SIZE,
        )


def test_panel_loads_liquid_sprites(panel_assets):
    """Liquid buttons load all three bottle images."""
    SelectionPanel(
        panel_assets,
        PreparationStage.LIQUID,
        LiquidSelection(get_drink("drink_1")),
        Mock(),
    )

    for option in ("red", "blue", "yellow"):
        panel_assets.get_scaled_image.assert_any_call(
            get_option_sprite(PreparationStage.LIQUID, option),
            SelectionPanel.OPTION_SIZE,
        )


def test_panel_loads_garnish_sprites(panel_assets):
    """Garnish buttons load all five garnish images."""
    SelectionPanel(
        panel_assets,
        PreparationStage.GARNISH,
        GarnishSelection(get_drink("drink_1")),
        Mock(),
    )

    assert panel_assets.get_scaled_image.call_count == 5

    for option in (
        "orange",
        "orange_slice",
        "orange_peel",
        "cherry",
        "cherry_slice",
    ):
        panel_assets.get_scaled_image.assert_any_call(
            get_option_sprite(PreparationStage.GARNISH, option),
            SelectionPanel.OPTION_SIZE,
        )


def test_buttons_have_expected_size(glass_panel):
    """Every clickable option has the configured dimensions."""
    panel, _ = glass_panel

    for button in panel.buttons:
        assert button.rect.size == SelectionPanel.OPTION_SIZE


@pytest.mark.parametrize(
    "stage,selection_class",
    [
        (PreparationStage.GLASS, GlassSelection),
        (PreparationStage.LIQUID, LiquidSelection),
        (PreparationStage.GARNISH, GarnishSelection),
    ],
)
def test_buttons_are_centered(
    panel_assets,
    stage,
    selection_class,
):
    """The entire group of options is horizontally centered."""
    panel = SelectionPanel(
        panel_assets,
        stage,
        selection_class(get_drink("drink_1")),
        Mock(),
    )

    first = panel.buttons[0].rect
    last = panel.buttons[-1].rect

    assert first.left + last.right == (
        2 * SelectionPanel.CENTER_X
    )


@pytest.mark.parametrize(
    "stage,selection_class",
    [
        (PreparationStage.GLASS, GlassSelection),
        (PreparationStage.LIQUID, LiquidSelection),
        (PreparationStage.GARNISH, GarnishSelection),
    ],
)
def test_buttons_have_consistent_spacing(
    panel_assets,
    stage,
    selection_class,
):
    """Adjacent selection buttons have the configured gap."""
    panel = SelectionPanel(
        panel_assets,
        stage,
        selection_class(get_drink("drink_1")),
        Mock(),
    )

    for left, right in zip(panel.buttons, panel.buttons[1:]):
        assert (
            right.rect.left - left.rect.right
            == SelectionPanel.OPTION_GAP
        )


def test_buttons_use_configured_vertical_position(glass_panel):
    """All option buttons appear at the expected height."""
    panel, _ = glass_panel

    assert all(
        button.rect.top == SelectionPanel.TOP_Y
        for button in panel.buttons
    )


@pytest.mark.parametrize(
    "index,expected_option",
    [
        (0, "stemmed"),
        (1, "martini"),
    ],
)
def test_clicking_glass_button_calls_correct_option(
    glass_panel,
    index,
    expected_option,
):
    """Each button sends its own option identifier."""
    panel, on_select = glass_panel

    event = pygame.event.Event(
        pygame.MOUSEBUTTONDOWN,
        {
            "button": 1,
            "pos": panel.buttons[index].rect.center,
        },
    )

    assert panel.handle_event(event) is True
    on_select.assert_called_once_with(expected_option)


@pytest.mark.parametrize(
    "stage,selection_class",
    [
        (PreparationStage.LIQUID, LiquidSelection),
        (PreparationStage.GARNISH, GarnishSelection),
    ],
)
def test_all_options_dispatch_correct_identifiers(
    panel_assets,
    stage,
    selection_class,
):
    """Every option invokes the callback with its own ID."""
    on_select = Mock()
    panel = SelectionPanel(
        panel_assets,
        stage,
        selection_class(get_drink("drink_1")),
        on_select,
    )

    expected_options = (
        selection_class(get_drink("drink_1")).available_options()
    )

    for index, option in enumerate(expected_options):
        on_select.reset_mock()
        event = pygame.event.Event(
            pygame.MOUSEBUTTONDOWN,
            {
                "button": 1,
                "pos": panel.buttons[index].rect.center,
            },
        )

        assert panel.handle_event(event) is True
        on_select.assert_called_once_with(option)


def test_click_outside_options_is_ignored(glass_panel):
    """Clicking outside the panel does not trigger selection."""
    panel, on_select = glass_panel
    event = pygame.event.Event(
        pygame.MOUSEBUTTONDOWN,
        {"button": 1, "pos": (0, 0)},
    )

    assert panel.handle_event(event) is False
    on_select.assert_not_called()


def test_right_click_is_ignored(glass_panel):
    """Only the left mouse button activates selections."""
    panel, on_select = glass_panel
    event = pygame.event.Event(
        pygame.MOUSEBUTTONDOWN,
        {
            "button": 3,
            "pos": panel.buttons[0].rect.center,
        },
    )

    assert panel.handle_event(event) is False
    on_select.assert_not_called()


def test_keyboard_event_is_ignored(glass_panel):
    """Unrelated keyboard input cannot activate buttons."""
    panel, on_select = glass_panel
    event = pygame.event.Event(
        pygame.KEYDOWN,
        {"key": pygame.K_SPACE},
    )

    assert panel.handle_event(event) is False
    on_select.assert_not_called()


def test_panel_draws_all_buttons(glass_panel):
    """Drawing the panel renders every option without error."""
    panel, _ = glass_panel
    surface = pygame.Surface((1280, 720))

    panel.draw(surface)


def test_buttons_property_is_immutable_sequence(glass_panel):
    """The public button collection is a tuple."""
    panel, _ = glass_panel

    assert isinstance(panel.buttons, tuple)

    with pytest.raises(AttributeError):
        panel.buttons.append(None)


@pytest.mark.parametrize(
    "invalid_stage",
    [None, "GLASS", 123],
)
def test_invalid_stage_rejected(panel_assets, invalid_stage):
    """The constructor rejects non-enum stage values."""
    with pytest.raises(
        TypeError,
        match="stage must be a PreparationStage",
    ):
        SelectionPanel(
            panel_assets,
            invalid_stage,
            GlassSelection(get_drink("drink_1")),
            Mock(),
        )


@pytest.mark.parametrize(
    "invalid_minigame",
    [None, "glass", 123],
)
def test_invalid_minigame_rejected(
    panel_assets,
    invalid_minigame,
):
    """The constructor requires a SelectionMinigame."""
    with pytest.raises(
        TypeError,
        match="minigame must be a SelectionMinigame",
    ):
        SelectionPanel(
            panel_assets,
            PreparationStage.GLASS,
            invalid_minigame,
            Mock(),
        )


def test_panel_draws_on_supplied_surface(glass_panel):
    """Rendering uses the supplied Pygame surface."""
    panel, _ = glass_panel
    surface = pygame.Surface((1280, 720))

    panel.draw(surface)

    assert surface.get_size() == (1280, 720)
