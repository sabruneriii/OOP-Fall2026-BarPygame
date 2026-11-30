
"""Centralized loading and caching of graphical assets."""

from pathlib import Path

import pygame


DEFAULT_ASSET_ROOT = (
    Path(__file__).resolve().parents[2] / "assets"
)


class AssetManager:
    """Load and cache images used by the game."""

    def __init__(
        self,
        asset_root: Path | None = None,
    ) -> None:
        """Initialize the manager with an asset directory."""
        root = asset_root if asset_root is not None else DEFAULT_ASSET_ROOT

        self._asset_root = root.resolve()
        self._image_cache: dict[Path, pygame.Surface] = {}
        self._scaled_cache: dict[
            tuple[Path, tuple[int, int]],
            pygame.Surface,
        ] = {}

    def _resolve_path(self, relative_path: str | Path) -> Path:
        """Resolve a relative path inside the asset directory."""
        path = Path(relative_path)

        if path.is_absolute():
            raise ValueError("Asset paths must be relative.")

        resolved = (self._asset_root / path).resolve()

        try:
            resolved.relative_to(self._asset_root)
        except ValueError as error:
            raise ValueError(
                "Asset path must remain inside the asset directory."
            ) from error

        return resolved

    def load_image(
        self,
        relative_path: str | Path,
    ) -> pygame.Surface:
        """Load an image once and cache its original surface."""
        path = self._resolve_path(relative_path)

        if path not in self._image_cache:
            if not path.is_file():
                raise FileNotFoundError(
                    f"Image asset not found: {path}"
                )

            self._image_cache[path] = pygame.image.load(
                str(path)
            )

        return self._image_cache[path]

    def get_scaled_image(
        self,
        relative_path: str | Path,
        size: tuple[int, int],
    ) -> pygame.Surface:
        """Return a cached image scaled to the requested size."""
        width, height = size

        if width <= 0 or height <= 0:
            raise ValueError(
                "Image dimensions must be greater than zero."
            )

        path = self._resolve_path(relative_path)
        key = (path, size)

        if key not in self._scaled_cache:
            original = self.load_image(relative_path)

            self._scaled_cache[key] = (
                pygame.transform.smoothscale(
                    original,
                    size,
                )
            )

        return self._scaled_cache[key]

    def clear_cache(self) -> None:
        """Remove all cached original and scaled images."""
        self._image_cache.clear()
        self._scaled_cache.clear()
