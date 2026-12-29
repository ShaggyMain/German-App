"""SQLite probes of stage 1. They use their own file and never touch `user.db`."""

import sqlite3
from collections.abc import Callable, Iterator
from contextlib import closing, contextmanager
from datetime import datetime
from pathlib import Path

from trasa_core.diagnostics import Launch, ProbeResult, ProbeStatus

MINIMUM_SQLITE_VERSION = (3, 46, 0)

_LAUNCH_TABLE = """
CREATE TABLE IF NOT EXISTS probe_launch (
  id INTEGER PRIMARY KEY,
  build TEXT NOT NULL,
  started_at TEXT NOT NULL
) STRICT
"""


class LaunchLog:
    """Remembers application starts so that an update can be shown to keep the data."""

    def __init__(self, path: Path) -> None:
        self._path = path

    def add(self, launch: Launch) -> None:
        """Store one start; the row is on disk when this method returns."""
        with self._transaction() as connection:
            connection.execute(_LAUNCH_TABLE)
            connection.execute(
                "INSERT INTO probe_launch (build, started_at) VALUES (?, ?)",
                (launch.build, launch.started_at.isoformat()),
            )

    def all(self) -> tuple[Launch, ...]:
        """Return the stored starts, oldest first."""
        with self._transaction() as connection:
            connection.execute(_LAUNCH_TABLE)
            rows = connection.execute(
                "SELECT build, started_at FROM probe_launch ORDER BY id"
            ).fetchall()
        return tuple(Launch(build, datetime.fromisoformat(started)) for build, started in rows)

    @contextmanager
    def _transaction(self) -> Iterator[sqlite3.Connection]:
        """Open the file with the settings from the specification, section 9."""
        with closing(sqlite3.connect(self._path, timeout=5.0)) as connection:
            connection.execute("PRAGMA journal_mode = WAL")
            connection.execute("PRAGMA foreign_keys = ON")
            with connection:
                yield connection


def check_sqlite(scratch_file: Path) -> ProbeResult:
    """Probe 3: check the version and every SQLite feature the specification relies on."""
    checks: dict[str, Callable[[sqlite3.Connection], bool]] = {
        "WAL": _has_wal,
        "FTS5": _has_fts5,
        "STRICT": _has_strict_tables,
        "JSON": _has_json,
        "tygodnie ISO": _has_iso_weeks,
    }
    missing = [name for name, check in checks.items() if not _passes(check, scratch_file)]
    version_ok = sqlite3.sqlite_version_info >= MINIMUM_SQLITE_VERSION
    summary = f"SQLite {sqlite3.sqlite_version}"
    if not version_ok:
        summary += ", wymagana wersja to co najmniej 3.46"
    if missing:
        summary += f", nie działa: {', '.join(missing)}"
    working = [name for name in checks if name not in missing]
    return ProbeResult(
        ProbeStatus.PASSED if version_ok and not missing else ProbeStatus.FAILED,
        summary,
        (f"działa: {', '.join(working)}",) if working else (),
    )


def _passes(check: Callable[[sqlite3.Connection], bool], path: Path) -> bool:
    """Run one check in a file of its own; an SQL error means the feature is missing."""
    path.unlink(missing_ok=True)
    try:
        with closing(sqlite3.connect(path)) as connection:
            return check(connection)
    except sqlite3.Error:
        return False
    finally:
        for suffix in ("", "-wal", "-shm"):
            path.with_name(path.name + suffix).unlink(missing_ok=True)


def _has_wal(connection: sqlite3.Connection) -> bool:
    return bool(connection.execute("PRAGMA journal_mode = WAL").fetchone() == ("wal",))


def _has_fts5(connection: sqlite3.Connection) -> bool:
    connection.execute(
        "CREATE VIRTUAL TABLE entry USING fts5(text, tokenize = 'unicode61 remove_diacritics 2')"
    )
    connection.execute("INSERT INTO entry (text) VALUES ('die Übung, die Straße')")
    found = connection.execute("SELECT count(*) FROM entry WHERE entry MATCH 'ubung'").fetchone()
    return bool(found == (1,))


def _has_strict_tables(connection: sqlite3.Connection) -> bool:
    connection.execute("CREATE TABLE strict_table (value INTEGER NOT NULL) STRICT")
    try:
        connection.execute("INSERT INTO strict_table (value) VALUES ('text')")
    except sqlite3.IntegrityError:
        return True
    return False


def _has_json(connection: sqlite3.Connection) -> bool:
    row = connection.execute(
        """SELECT json_valid('{"a": [1, 2]}'), json_extract('{"a": [1, 2]}', '$.a[1]')"""
    ).fetchone()
    return bool(row == (1, 2))


def _has_iso_weeks(connection: sqlite3.Connection) -> bool:
    # 1 January 2027 still belongs to the last week of 2026.
    week = connection.execute("SELECT strftime('%G-W%V', '2027-01-01')").fetchone()
    return bool(week == ("2026-W53",))
