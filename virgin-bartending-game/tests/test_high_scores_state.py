
"""Tests for the graphical high-scores screen."""

from unittest.mock import Mock

import pygame
import pytest

from bartending_game import config
from bartending_game.application.states.high_scores import HighScoresState
from bartending_game.models.high_score import ScoreEntry
from bartending_game.persistence.high_scores import HighScoreStore
from bartending_game.presentation.assets import AssetManager


@pytest.fixture
def initialized_pygame() -> None:
    """Initialize the video and font systems for rendering tests."""
    pygame.init()
    pygame.display.set_mode(config.WINDOW_SIZE)
    yield
    pygame.quit()


@pytest.fixture
def assets(initialized_pygame: None) -> Mock:
    """Provide a background image without loading disk assets."""
    asset_manager = Mock(spec=AssetManager)
    background = pygame.Surface(config.WINDOW_SIZE)
    background.fill((25, 25, 25))
    asset_manager.get_scaled_image.return_value = background
    return asset_manager


@pytest.fixture
def store() -> Mock:
    """Provide a leaderboard independent of real save data."""
    score_store = Mock(spec=HighScoreStore)
    score_store.load.return_value = []
    return score_store


def create_state(
    assets: Mock,
    store: Mock,
    on_back: Mock | None = None,
    on_click: Mock | None = None,
) -> HighScoresState:
    """Create the high-scores state with mock collaborators."""
    if on_back is None:
        on_back = Mock()

    return HighScoresState(
        assets=assets,
        store=store,
        on_back=on_back,
        on_ui_click=on_click,
    )


def test_background_loaded(
    assets: Mock,
    store: Mock,
) -> None:
    """The screen requests its designated background image."""
    create_state(assets, store)

    assets.get_scaled_image.assert_called_once_with(
        HighScoresState.BACKGROUND_PATH,
        config.WINDOW_SIZE,
    )


def test_scores_loaded_on_creation(
    assets: Mock,
    store: Mock,
) -> None:
    """Saved scores are loaded when the screen is entered."""
    entries = [
        ScoreEntry("First", 900),
        ScoreEntry("Second", 500),
    ]
    store.load.return_value = entries

    state = create_state(assets, store)

    store.load.assert_called_once_with()
    assert state._entries == entries


def test_empty_leaderboard(
    assets: Mock,
    store: Mock,
) -> None:
    """An empty leaderboard has no entries or error."""
    state = create_state(assets, store)

    assert state._entries == []
    assert state._load_error is False


def test_invalid_save_is_handled(
    assets: Mock,
    store: Mock,
) -> None:
    """Invalid saved data produces an error screen."""
    store.load.side_effect = ValueError("Invalid data")

    state = create_state(assets, store)

    assert state._entries == []
    assert state._load_error is True


def test_back_button(
    assets: Mock,
    store: Mock,
) -> None:
    """Clicking Back invokes the navigation callback."""
    on_back = Mock()
    state = create_state(assets, store, on_back=on_back)

    state.handle_event(
        pygame.event.Event(
            pygame.MOUSEBUTTONDOWN,
            {
                "button": 1,
                "pos": HighScoresState.BACK_RECT.center,
            },
        )
    )

    on_back.assert_called_once_with()


def test_back_click_plays_sound(
    assets: Mock,
    store: Mock,
) -> None:
    """A mouse click on Back requests the UI sound effect."""
    on_click = Mock()
    state = create_state(assets, store, on_click=on_click)

    state.handle_event(
        pygame.event.Event(
            pygame.MOUSEBUTTONDOWN,
            {
                "button": 1,
                "pos": HighScoresState.BACK_RECT.center,
            },
        )
    )

    on_click.assert_called_once_with()


def test_escape_returns_to_menu(
    assets: Mock,
    store: Mock,
) -> None:
    """Escape invokes Back without a mouse-click sound."""
    on_back = Mock()
    on_click = Mock()
    state = create_state(
        assets,
        store,
        on_back=on_back,
        on_click=on_click,
    )

    state.handle_event(
        pygame.event.Event(
            pygame.KEYDOWN,
            {"key": pygame.K_ESCAPE},
        )
    )

    on_back.assert_called_once_with()
    on_click.assert_not_called()


def test_outside_click_is_ignored(
    assets: Mock,
    store: Mock,
) -> None:
    """Clicks outside Back do not cause navigation."""
    on_back = Mock()
    on_click = Mock()
    state = create_state(
        assets,
        store,
        on_back=on_back,
        on_click=on_click,
    )

    state.handle_event(
        pygame.event.Event(
            pygame.MOUSEBUTTONDOWN,
            {"button": 1, "pos": (10, 10)},
        )
    )

    on_back.assert_not_called()
    on_click.assert_not_called()


def test_other_key_is_ignored(
    assets: Mock,
    store: Mock,
) -> None:
    """Only Escape triggers keyboard navigation."""
    on_back = Mock()
    state = create_state(assets, store, on_back=on_back)

    state.handle_event(
        pygame.event.Event(
            pygame.KEYDOWN,
            {"key": pygame.K_SPACE},
        )
    )

    on_back.assert_not_called()


@pytest.mark.parametrize("mode", ["empty", "populated", "error"])
def test_screen_renders(
    assets: Mock,
    store: Mock,
    mode: str,
) -> None:
    """All three leaderboard modes render without an exception."""
    if mode == "populated":
        store.load.return_value = [
            ScoreEntry("Player One", 2500),
            ScoreEntry("Player Two", 1850),
        ]
    elif mode == "error":
        store.load.side_effect = ValueError("Corrupt save")

    state = create_state(assets, store)

    surface = pygame.Surface(config.WINDOW_SIZE)
    state.render(surface)

    assert surface.get_size() == config.WINDOW_SIZE


def test_ten_scores_render(
    assets: Mock,
    store: Mock,
) -> None:
    """The leaderboard supports a full set of ten scores."""
    store.load.return_value = [
        ScoreEntry(f"Player {index}", 1000 - index)
        for index in range(10)
    ]

    state = create_state(assets, store)
    surface = pygame.Surface(config.WINDOW_SIZE)

    state.render(surface)

    assert len(state._entries) == 10


def test_update_does_not_modify_entries(
    assets: Mock,
    store: Mock,
) -> None:
    """Frame updates leave the leaderboard unchanged."""
    entries = [ScoreEntry("Player", 100)]
    store.load.return_value = entries

    state = create_state(assets, store)
    state.update(1.0 / 60.0)

    assert state._entries == entries
    store.load.assert_called_once_with()
