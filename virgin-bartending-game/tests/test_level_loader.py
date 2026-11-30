
"""Unit tests for loading deterministic level configurations."""

import json

from pathlib import Path

import pytest

from bartending_game.models.level import LevelConfig, LevelOrder
from bartending_game.persistence.levels import LevelLoader


@pytest.fixture
def valid_level_data():
    """Provide a complete predefined level configuration."""
    return {
        "level_id": "level_1",
        "name": "Level 1",
        "time_limit_seconds": 180,
        "orders": [
            {
                "customer_id": "customer_1",
                "drink_id": "drink_1",
            },
            {
                "customer_id": "customer_2",
                "drink_id": "drink_2",
            },
            {
                "customer_id": "customer_3",
                "drink_id": "drink_3",
            },
        ],
    }


@pytest.fixture
def level_directory(tmp_path):
    """Create an isolated directory for level JSON files."""
    directory = tmp_path / "levels"
    directory.mkdir()
    return directory


def write_level(directory, level_id, data):
    """Write JSON test data to an isolated level directory."""
    path = directory / f"{level_id}.json"
    path.write_text(
        json.dumps(data),
        encoding="utf-8",
    )
    return path


def test_default_directory():
    """The default directory points to the game's level data."""
    expected = (
        Path(__file__).resolve().parents[1]
        / "data"
        / "levels"
    )

    loader = LevelLoader()

    assert loader.DEFAULT_DIRECTORY == expected


def test_valid_level_loads(level_directory, valid_level_data):
    """Valid JSON produces a validated LevelConfig."""
    write_level(level_directory, "level_1", valid_level_data)

    loader = LevelLoader(level_directory)
    level = loader.load("level_1")

    assert isinstance(level, LevelConfig)
    assert level.level_id == "level_1"
    assert level.name == "Level 1"
    assert level.time_limit_seconds == 180
    assert len(level.orders) == 3
    assert all(
        isinstance(order, LevelOrder)
        for order in level.orders
    )


def test_order_sequence_is_preserved(
    level_directory,
    valid_level_data,
):
    """Orders retain the precise sequence defined in JSON."""
    write_level(level_directory, "level_1", valid_level_data)

    loader = LevelLoader(level_directory)
    level = loader.load("level_1")

    assert level.orders == (
        LevelOrder("customer_1", "drink_1"),
        LevelOrder("customer_2", "drink_2"),
        LevelOrder("customer_3", "drink_3"),
    )


def test_repeated_loading_is_deterministic(
    level_directory,
    valid_level_data,
):
    """Loading the same file repeatedly produces equal levels."""
    write_level(level_directory, "level_1", valid_level_data)

    loader = LevelLoader(level_directory)

    first = loader.load("level_1")
    second = loader.load("level_1")

    assert first == second
    assert first is not second


def test_missing_level_file(level_directory):
    """Missing levels raise FileNotFoundError."""
    loader = LevelLoader(level_directory)

    with pytest.raises(FileNotFoundError):
        loader.load("level_1")


def test_malformed_json(level_directory):
    """Invalid JSON raises JSONDecodeError."""
    path = level_directory / "level_1.json"
    path.write_text(
        '{"level_id": "level_1",',
        encoding="utf-8",
    )

    loader = LevelLoader(level_directory)

    with pytest.raises(json.JSONDecodeError):
        loader.load("level_1")


@pytest.mark.parametrize(
    "data",
    [
        [],
        None,
        "invalid",
        123,
        True,
    ],
)
def test_non_object_root_rejected(level_directory, data):
    """The JSON root must be an object."""
    write_level(level_directory, "level_1", data)

    loader = LevelLoader(level_directory)

    with pytest.raises(ValueError):
        loader.load("level_1")


@pytest.mark.parametrize(
    "missing_field",
    ["level_id", "name", "time_limit_seconds", "orders"],
)
def test_missing_level_fields(
    level_directory,
    valid_level_data,
    missing_field,
):
    """Missing required level fields are rejected."""
    del valid_level_data[missing_field]

    write_level(level_directory, "level_1", valid_level_data)

    with pytest.raises(ValueError):
        LevelLoader(level_directory).load("level_1")


@pytest.mark.parametrize(
    "invalid_value",
    [
        None,
        "customer_1",
        {},
        42,
    ],
)
def test_orders_must_be_array(
    level_directory,
    valid_level_data,
    invalid_value,
):
    """Orders must be represented by a JSON array."""
    valid_level_data["orders"] = invalid_value

    write_level(level_directory, "level_1", valid_level_data)

    with pytest.raises(ValueError):
        LevelLoader(level_directory).load("level_1")


def test_empty_orders_rejected(level_directory, valid_level_data):
    """An empty order array is not a valid level."""
    valid_level_data["orders"] = []

    write_level(level_directory, "level_1", valid_level_data)

    with pytest.raises(ValueError):
        LevelLoader(level_directory).load("level_1")


@pytest.mark.parametrize(
    "invalid_order",
    [
        {},
        {"customer_id": "customer_1"},
        {"drink_id": "drink_1"},
        None,
        "customer_1",
        [],
        123,
    ],
)
def test_invalid_order_entries(
    level_directory,
    valid_level_data,
    invalid_order,
):
    """Malformed customer order entries are rejected."""
    valid_level_data["orders"] = [invalid_order]

    write_level(level_directory, "level_1", valid_level_data)

    with pytest.raises(ValueError):
        LevelLoader(level_directory).load("level_1")


@pytest.mark.parametrize(
    "field_name,invalid_value",
    [
        ("customer_id", ""),
        ("customer_id", " "),
        ("customer_id", None),
        ("customer_id", 123),
        ("drink_id", ""),
        ("drink_id", " "),
        ("drink_id", None),
        ("drink_id", 123),
    ],
)
def test_invalid_order_identifiers(
    level_directory,
    valid_level_data,
    field_name,
    invalid_value,
):
    """Invalid customer and drink identifiers are rejected."""
    valid_level_data["orders"][0][field_name] = invalid_value

    write_level(level_directory, "level_1", valid_level_data)

    with pytest.raises(ValueError):
        LevelLoader(level_directory).load("level_1")


@pytest.mark.parametrize(
    "invalid_time",
    [0, -1, 180.5, "180", None, True],
)
def test_invalid_time_limits(
    level_directory,
    valid_level_data,
    invalid_time,
):
    """Invalid level durations are rejected."""
    valid_level_data["time_limit_seconds"] = invalid_time

    write_level(level_directory, "level_1", valid_level_data)

    with pytest.raises(ValueError):
        LevelLoader(level_directory).load("level_1")


@pytest.mark.parametrize(
    "invalid_id",
    [
        "../secret",
        "../../etc/passwd",
        "/absolute",
        "level-1",
        "level 1",
        "",
        "LEVEL_1",
    ],
)
def test_unsafe_level_ids_rejected(level_directory, invalid_id):
    """Identifiers cannot escape the configured directory."""
    loader = LevelLoader(level_directory)

    with pytest.raises(ValueError):
        loader.load(invalid_id)


@pytest.mark.parametrize(
    "invalid_id",
    [None, 123, True, 1.5],
)
def test_non_string_level_ids_rejected(level_directory, invalid_id):
    """The level identifier must be a string."""
    loader = LevelLoader(level_directory)

    with pytest.raises(TypeError):
        loader.load(invalid_id)


def test_filename_id_mismatch(
    level_directory,
    valid_level_data,
):
    """The file's declared level ID must match its filename."""
    valid_level_data["level_id"] = "level_2"

    write_level(level_directory, "level_1", valid_level_data)

    with pytest.raises(
        ValueError,
        match="does not match filename",
    ):
        LevelLoader(level_directory).load("level_1")


def test_invalid_level_name(level_directory, valid_level_data):
    """The loader rejects an invalid level name."""
    valid_level_data["name"] = " "

    write_level(level_directory, "level_1", valid_level_data)

    with pytest.raises(ValueError):
        LevelLoader(level_directory).load("level_1")


def test_missing_directory(tmp_path):
    """A nonexistent level directory cannot be loaded."""
    loader = LevelLoader(tmp_path / "does_not_exist")

    with pytest.raises(FileNotFoundError):
        loader.load("level_1")


def test_production_level_one_configuration():
    """The shipped Level 1 file loads with the expected sequence."""
    level = LevelLoader().load("level_1")

    assert level.level_id == "level_1"
    assert level.name == "Level 1"
    assert level.time_limit_seconds == 180

    assert level.orders == (
        LevelOrder("customer_1", "drink_1"),
        LevelOrder("customer_2", "drink_2"),
        LevelOrder("customer_3", "drink_3"),
    )
