
"""Unit and property-based tests for AssetManager."""

from pathlib import Path
from unittest.mock import patch

import pygame
import pytest
from hypothesis import given, strategies as st

from bartending_game.presentation.assets import AssetManager


@pytest.fixture
def image_directory(tmp_path: Path) -> Path:
    """Create a temporary directory with a transparent test image."""
    image = pygame.Surface((16, 12), pygame.SRCALPHA)
    image.fill((0, 0, 0, 0))
    image.set_at((4, 4), (255, 100, 50, 255))

    pygame.image.save(image, str(tmp_path / "test.png"))

    return tmp_path


@pytest.fixture
def asset_manager(image_directory: Path) -> AssetManager:
    """Create an AssetManager using temporary test assets."""
    return AssetManager(image_directory)


def test_load_image(asset_manager: AssetManager) -> None:
    """An existing image loads with its original dimensions."""
    image = asset_manager.load_image("test.png")

    assert image.get_size() == (16, 12)


def test_load_image_preserves_alpha(
    asset_manager: AssetManager,
) -> None:
    """Loading a PNG preserves its transparent pixels."""
    image = asset_manager.load_image("test.png")

    assert image.get_flags() & pygame.SRCALPHA
    assert image.get_at((0, 0)).a == 0
    assert image.get_at((4, 4)).a == 255


def test_missing_image(asset_manager: AssetManager) -> None:
    """Missing image files raise FileNotFoundError."""
    with pytest.raises(FileNotFoundError):
        asset_manager.load_image("missing.png")


def test_original_image_cache(
    asset_manager: AssetManager,
) -> None:
    """Repeated image requests do not reload the file."""
    with patch(
        "pygame.image.load",
        wraps=pygame.image.load,
    ) as mock_load:
        first = asset_manager.load_image("test.png")
        second = asset_manager.load_image("test.png")

    assert first is second
    mock_load.assert_called_once()


def test_scaled_image(
    asset_manager: AssetManager,
) -> None:
    """The scaled image has the requested dimensions."""
    image = asset_manager.get_scaled_image(
        "test.png", (64, 48)
    )

    assert image.get_size() == (64, 48)


def test_scaled_image_cache(
    asset_manager: AssetManager,
) -> None:
    """Repeated requests reuse the scaled image."""
    with patch(
        "pygame.transform.smoothscale",
        wraps=pygame.transform.smoothscale,
    ) as mock_scale:
        first = asset_manager.get_scaled_image(
            "test.png", (64, 48)
        )
        second = asset_manager.get_scaled_image(
            "test.png", (64, 48)
        )

    assert first is second
    mock_scale.assert_called_once()


def test_different_sizes(
    asset_manager: AssetManager,
) -> None:
    """Different sizes have independently cached surfaces."""
    small = asset_manager.get_scaled_image(
        "test.png", (32, 24)
    )
    large = asset_manager.get_scaled_image(
        "test.png", (64, 48)
    )

    assert small is not large
    assert small.get_size() == (32, 24)
    assert large.get_size() == (64, 48)


def test_clear_cache(
    asset_manager: AssetManager,
) -> None:
    """Clearing the cache forces images to be loaded again."""
    original = asset_manager.load_image("test.png")
    scaled = asset_manager.get_scaled_image(
        "test.png", (64, 48)
    )

    asset_manager.clear_cache()

    new_original = asset_manager.load_image("test.png")
    new_scaled = asset_manager.get_scaled_image(
        "test.png", (64, 48)
    )

    assert original is not new_original
    assert scaled is not new_scaled


@pytest.mark.parametrize(
    "invalid_path",
    [
        "../outside.png",
        "images/../../outside.png",
    ],
)
def test_path_traversal_rejected(
    asset_manager: AssetManager,
    invalid_path: str,
) -> None:
    """Paths outside the asset directory are rejected."""
    with pytest.raises(ValueError):
        asset_manager.load_image(invalid_path)


def test_absolute_path_rejected(
    asset_manager: AssetManager,
    image_directory: Path,
) -> None:
    """Absolute image paths are rejected."""
    with pytest.raises(ValueError):
        asset_manager.load_image(
            image_directory / "test.png"
        )


@given(
    width=st.integers(min_value=1, max_value=256),
    height=st.integers(min_value=1, max_value=256),
)
def test_valid_scaling_dimensions(
    width: int,
    height: int,
) -> None:
    """Valid sizes produce images with the requested dimensions."""
    manager = AssetManager()

    original = pygame.Surface((16, 12), pygame.SRCALPHA)

    with patch.object(
        manager,
        "load_image",
        return_value=original,
    ):
        result = manager.get_scaled_image(
            "images/sprites/ui/play_button.png",
            (width, height),
        )

    assert result.get_size() == (width, height)


@given(
    width=st.integers(min_value=-100, max_value=100),
    height=st.integers(min_value=-100, max_value=100),
)
def test_invalid_scaling_dimensions(
    width: int,
    height: int,
) -> None:
    """Reject every size containing a nonpositive dimension."""
    if width > 0 and height > 0:
        return

    manager = AssetManager()

    with pytest.raises(ValueError):
        manager.get_scaled_image(
            "images/sprites/ui/play_button.png",
            (width, height),
        )
