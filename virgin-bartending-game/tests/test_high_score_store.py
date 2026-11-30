
"""Tests for persistent high-score storage."""

import json
from pathlib import Path

import pytest
from tempfile import TemporaryDirectory
from hypothesis import given, strategies as st

from bartending_game.models.high_score import ScoreEntry
from bartending_game.persistence.high_scores import HighScoreStore


@pytest.fixture
def score_file(tmp_path: Path) -> Path:
    """Provide an isolated score file for each test."""
    return tmp_path / "save_data" / "high_scores.json"


@pytest.fixture
def store(score_file: Path) -> HighScoreStore:
    """Create a store that cannot alter real game scores."""
    return HighScoreStore(score_file)


def test_missing_file_returns_empty_list(
    store: HighScoreStore,
) -> None:
    """A fresh game has no recorded high scores."""
    assert store.load() == []


def test_load_does_not_create_file(
    store: HighScoreStore,
    score_file: Path,
) -> None:
    """Reading an empty leaderboard does not create a save."""
    store.load()

    assert not score_file.exists()


def test_record_creates_file(
    store: HighScoreStore,
    score_file: Path,
) -> None:
    """Saving the first score creates persistent JSON data."""
    store.record(ScoreEntry("Player", 500))

    assert score_file.is_file()


def test_record_and_reload(
    store: HighScoreStore,
    score_file: Path,
) -> None:
    """Scores remain readable from a new store instance."""
    entry = ScoreEntry("Player", 1200)

    store.record(entry)

    new_store = HighScoreStore(score_file)

    assert new_store.load() == [entry]


def test_scores_sorted_descending(
    store: HighScoreStore,
) -> None:
    """Highest scores appear first."""
    store.record(ScoreEntry("Low", 100))
    store.record(ScoreEntry("High", 900))
    store.record(ScoreEntry("Middle", 500))

    assert [entry.score for entry in store.load()] == [
        900,
        500,
        100,
    ]


def test_top_ten_only(
    store: HighScoreStore,
) -> None:
    """Only the ten highest scores are retained."""
    for score in range(15):
        store.record(ScoreEntry("Player", score))

    scores = store.load()

    assert len(scores) == 10
    assert [entry.score for entry in scores] == list(
        range(14, 4, -1)
    )


def test_lower_score_is_not_retained(
    store: HighScoreStore,
) -> None:
    """A low score cannot displace an existing top-ten result."""
    for score in range(100, 110):
        store.record(ScoreEntry("Player", score))

    store.record(ScoreEntry("New Player", 5))

    assert len(store.load()) == 10
    assert all(entry.score >= 100 for entry in store.load())


def test_tied_scores_preserve_order(
    store: HighScoreStore,
) -> None:
    """Equal scores preserve their original insertion order."""
    store.record(ScoreEntry("First", 500))
    store.record(ScoreEntry("Second", 500))

    assert [entry.name for entry in store.load()] == [
        "First",
        "Second",
    ]


def test_json_format(
    store: HighScoreStore,
    score_file: Path,
) -> None:
    """Saved JSON contains the expected version and entries."""
    store.record(ScoreEntry("Player", 100))

    data = json.loads(score_file.read_text(encoding="utf-8"))

    assert data == {
        "version": 1,
        "scores": [{"name": "Player", "score": 100}],
    }


def test_corrupt_json_rejected(
    store: HighScoreStore,
    score_file: Path,
) -> None:
    """Malformed JSON is rejected without overwriting it."""
    score_file.parent.mkdir(parents=True)
    score_file.write_text("{broken json", encoding="utf-8")

    with pytest.raises(ValueError):
        store.load()

    assert score_file.read_text(
        encoding="utf-8"
    ) == "{broken json"


@pytest.mark.parametrize(
    "payload",
    [
        [],
        {"version": 2, "scores": []},
        {"version": True, "scores": []},
        {"version": 1, "scores": "invalid"},
        {"version": 1, "scores": [123]},
        {"version": 1, "scores": [{"name": "", "score": 10}]},
        {"version": 1, "scores": [{"name": "P", "score": -1}]},
        {"version": 1, "scores": [{"name": "P", "score": True}]},
        {"version": 1, "scores": [{"name": "P"}]},
    ],
)
def test_invalid_file_data_rejected(
    score_file: Path,
    payload: object,
) -> None:
    """Invalid schemas and score entries are rejected."""
    score_file.parent.mkdir(parents=True)
    score_file.write_text(
        json.dumps(payload),
        encoding="utf-8",
    )

    with pytest.raises(ValueError):
        HighScoreStore(score_file).load()


def test_record_rejects_wrong_type(
    store: HighScoreStore,
) -> None:
    """Only validated ScoreEntry objects may be recorded."""
    with pytest.raises(TypeError):
        store.record("invalid")  # type: ignore[arg-type]


@given(
    values=st.lists(
        st.integers(min_value=0, max_value=100_000),
        min_size=0,
        max_size=30,
    )
)
def test_leaderboard_ranking_property(
    values: list[int],
) -> None:
    """Any sequence of scores produces the expected top ten."""
    with TemporaryDirectory() as directory:
        path = Path(directory) / "high_scores.json"
        store = HighScoreStore(path)

        for value in values:
            store.record(ScoreEntry("Player", value))

        expected = sorted(values, reverse=True)[:10]
        actual = [entry.score for entry in store.load()]

        assert actual == expected


def test_default_score_file_path() -> None:
    """The default store uses the project's persistent data directory."""
    store = HighScoreStore()

    project_root = Path(__file__).resolve().parents[1]
    expected_path = (
        project_root / "data" / "high_scores.json"
    )

    assert store._path == expected_path
