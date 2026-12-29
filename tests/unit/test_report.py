"""Judging the probes and writing the report, without a device."""

import unicodedata
from datetime import UTC, datetime, timedelta

import pytest

from trasa_core.diagnostics import (
    PROBES,
    Environment,
    Launch,
    ProbeResult,
    ProbeStatus,
    count_required,
    judge_start,
    judge_umlauts,
    judge_update,
    render_report,
)
from trasa_core.probe_protocol import fingerprint_of, short_fingerprint

START = datetime(2026, 12, 29, 18, 5, tzinfo=UTC)
PHONE = Environment("Firma Model", "Android 17 (SDK 37)", "0.1.0", "12", "3.13.18", "1.2.2")


def test_probes_match_the_specification() -> None:
    assert [probe.number for probe in PROBES] == list(range(1, 11))
    assert [probe.number for probe in PROBES if probe.required] == [1, 2, 4, 6, 9]


def test_update_waits_until_another_build_has_started() -> None:
    result = judge_update("1", [Launch("1", START), Launch("1", START + timedelta(hours=1))])

    assert result.status is ProbeStatus.IN_PROGRESS
    assert "kompilacji 1" in result.summary


def test_update_passes_when_the_earlier_start_is_still_there() -> None:
    result = judge_update("2", [Launch("1", START), Launch("2", START + timedelta(days=1))])

    assert result.status is ProbeStatus.PASSED
    assert "z kompilacji 1" in result.summary
    assert "29.12.2026 18:05" in result.details[0]


@pytest.mark.parametrize("form", ["NFC", "NFD"])
def test_umlauts_pass_in_both_encodings(form: str) -> None:
    typed = unicodedata.normalize(form, "äöüß")

    result = judge_umlauts(f" {typed} ")

    assert result.status is ProbeStatus.PASSED
    assert form in result.details[0]


@pytest.mark.parametrize("typed", ["", "  ", "ä", "äöü"])
def test_unfinished_umlauts_are_not_a_mistake(typed: str) -> None:
    assert judge_umlauts(typed).status is ProbeStatus.PENDING


@pytest.mark.parametrize("typed", ["aous", "äöüss", "ÄÖÜß", "äöüß."])
def test_wrong_umlauts_fail(typed: str) -> None:
    assert judge_umlauts(typed).status is ProbeStatus.FAILED


@pytest.mark.parametrize(
    ("seconds", "status"),
    [(3.99, ProbeStatus.PASSED), (4.0, ProbeStatus.FAILED), (None, ProbeStatus.FAILED)],
)
def test_start_limit(seconds: float | None, status: ProbeStatus) -> None:
    assert judge_start(seconds, None).status is status


def test_start_describes_time_and_size_in_polish() -> None:
    result = judge_start(2.34, 78_449_999)

    assert result.summary == "Start trwał 2,3 s"
    assert result.details == ("rozmiar APK: 78,4 MB",)


def test_only_passed_required_probes_are_counted() -> None:
    results = {
        1: ProbeResult(ProbeStatus.PASSED, ""),
        2: ProbeResult(ProbeStatus.IN_PROGRESS, ""),
        3: ProbeResult(ProbeStatus.PASSED, ""),
    }

    assert count_required(results) == (1, 5)


def test_report_has_one_row_for_every_probe() -> None:
    results = {
        1: ProbeResult(ProbeStatus.PASSED, "Aplikacja działa"),
        6: ProbeResult(ProbeStatus.FAILED, "Błąd | sieci", ("wiersz 1\nwiersz 2",)),
    }

    lines = render_report(PHONE, START, results).splitlines()

    assert lines[0] == "### Firma Model, Android 17 (SDK 37)"
    assert "- Obowiązkowe próby: 1 z 5" in lines
    rows = lines[lines.index("|---|---|---|") + 1 :]
    assert len(rows) == len(PROBES)
    assert rows[0] == "| **1. Uruchomienie aplikacji** | zaliczona | Aplikacja działa |"
    assert rows[2] == "| 3. SQLite | do zrobienia |  |"
    assert rows[5].endswith("| niezaliczona | Błąd \\| sieci; wiersz 1 wiersz 2 |")


def test_short_fingerprint_is_easy_to_compare() -> None:
    fingerprint = fingerprint_of(b"certificate")

    assert len(fingerprint) == 64
    assert short_fingerprint(fingerprint).replace(" ", "") == fingerprint[:16].upper()
    assert [len(group) for group in short_fingerprint(fingerprint).split()] == [4, 4, 4, 4]
