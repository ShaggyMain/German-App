"""SQLite on a real file."""

import sqlite3
from datetime import UTC, datetime
from pathlib import Path

import pytest

from trasa_core.diagnostics import Launch, ProbeStatus
from trasa_storage import diagnostics
from trasa_storage.diagnostics import LaunchLog, check_sqlite

START = datetime(2026, 12, 29, 18, 5, 7, 123, tzinfo=UTC)


def test_launches_survive_reopening_the_file(tmp_path: Path) -> None:
    path = tmp_path / "probes.db"
    LaunchLog(path).add(Launch("1", START))

    reopened = LaunchLog(path)
    reopened.add(Launch("2", START.replace(year=2027)))

    assert reopened.all() == (Launch("1", START), Launch("2", START.replace(year=2027)))


def test_a_new_log_is_empty(tmp_path: Path) -> None:
    assert LaunchLog(tmp_path / "probes.db").all() == ()


def test_this_sqlite_has_everything_and_leaves_no_files(tmp_path: Path) -> None:
    result = check_sqlite(tmp_path / "features.db")

    assert result.status is ProbeStatus.PASSED, result.summary
    assert result.summary == f"SQLite {sqlite3.sqlite_version}"
    assert result.details == ("działa: WAL, FTS5, STRICT, JSON, tygodnie ISO",)
    assert list(tmp_path.iterdir()) == []


def test_an_old_sqlite_is_reported(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(diagnostics.sqlite3, "sqlite_version_info", (3, 45, 3))

    result = check_sqlite(tmp_path / "features.db")

    assert result.status is ProbeStatus.FAILED
    assert "co najmniej 3.46" in result.summary


def test_a_missing_feature_is_named(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def broken(_: sqlite3.Connection) -> bool:
        raise sqlite3.OperationalError("no such module: fts5")

    monkeypatch.setattr(diagnostics, "_has_fts5", broken)

    result = check_sqlite(tmp_path / "features.db")

    assert result.status is ProbeStatus.FAILED
    assert result.summary.endswith("nie działa: FTS5")
