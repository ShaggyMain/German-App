"""Technical probes of stage 1: what is checked, how it is judged and the report.

This module only judges facts collected elsewhere: `apps/client/probes` talks to the
device and the network, `trasa_storage.diagnostics` talks to SQLite.
"""

import unicodedata
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime
from enum import Enum

UMLAUT_SAMPLE = "äöüß"
START_LIMIT_SECONDS = 4.0


class ProbeStatus(Enum):
    """State of one probe; the value is the text shown on the screen and in the report."""

    PENDING = "do zrobienia"
    IN_PROGRESS = "w toku"
    PASSED = "zaliczona"
    FAILED = "niezaliczona"


@dataclass(frozen=True, slots=True)
class Probe:
    """Definition of one probe from docs/SPEC.md, section 16, stage 1."""

    number: int
    title: str
    criterion: str
    required: bool = False


PROBES: tuple[Probe, ...] = (
    Probe(1, "Uruchomienie aplikacji", "widać ekran prób", required=True),
    Probe(2, "Baza po aktualizacji", "zapis przetrwał instalację nowszej wersji", required=True),
    Probe(3, "SQLite", "jest wersja co najmniej 3.46 i działają potrzebne funkcje"),
    Probe(4, "Odtwarzanie MP3", "słychać dźwięk", required=True),
    Probe(5, "Nagrywanie", "powstaje WAV 16 kHz mono i słychać w nim głos"),
    Probe(
        6,
        "Połączenie z komputerem",
        "dobry odcisk certyfikatu przechodzi, a zły jest odrzucany",
        required=True,
    ),
    Probe(7, "Wykrywanie komputera", "aplikacja sama znajduje komputer w sieci"),
    Probe(8, "Biblioteka mowy", "sherpa-onnx się ładuje"),
    Probe(9, "Litery ä ö ü ß", "wpisany tekst zgadza się ze wzorem", required=True),
    Probe(10, "Czas startu i rozmiar", "start trwa poniżej 4 s"),
)


@dataclass(frozen=True, slots=True)
class ProbeResult:
    """What a probe found: one sentence and optional technical details."""

    status: ProbeStatus
    summary: str
    details: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class Launch:
    """One start of the application, remembered between updates."""

    build: str
    started_at: datetime


@dataclass(frozen=True, slots=True)
class Environment:
    """The device and versions the probes ran on."""

    device: str
    system: str
    app_version: str
    build: str
    python_version: str
    flet_version: str


def judge_update(current_build: str, launches: Sequence[Launch]) -> ProbeResult:
    """Probe 2: a start saved by another build proves that the update kept the data."""
    earlier = [launch for launch in launches if launch.build != current_build]
    if not earlier:
        return ProbeResult(
            ProbeStatus.IN_PROGRESS,
            f"Zapisano start kompilacji {current_build}. "
            "Zainstaluj nowszą bez odinstalowania i otwórz aplikację ponownie.",
        )
    kept = earlier[-1]
    return ProbeResult(
        ProbeStatus.PASSED,
        f"W kompilacji {current_build} jest nadal zapis z kompilacji {kept.build}",
        (f"zapis z {_date(kept.started_at)}", f"wszystkich zapisów: {len(launches)}"),
    )


def judge_umlauts(typed: str) -> ProbeResult:
    """Probe 9: compare the typed text with the sample, in whatever form it was encoded."""
    text = typed.strip()
    composed = unicodedata.normalize("NFC", text)
    if composed == UMLAUT_SAMPLE:
        encoding = "znaki pojedyncze (NFC)" if text == composed else "znaki złożone (NFD)"
        return ProbeResult(ProbeStatus.PASSED, f"Wpisano {composed}", (encoding,))
    if UMLAUT_SAMPLE.startswith(composed):
        return ProbeResult(ProbeStatus.PENDING, "")
    return ProbeResult(
        ProbeStatus.FAILED,
        f"Wpisano „{composed}”, a wzór to „{UMLAUT_SAMPLE}”",
        (" ".join(f"U+{ord(char):04X}" for char in text),),
    )


def judge_start(seconds: float | None, package_bytes: int | None) -> ProbeResult:
    """Probe 10: judge the start time and note the size of the installed package."""
    details: tuple[str, ...] = ()
    if package_bytes is not None:
        details = (f"rozmiar APK: {format_decimal(package_bytes / 1_000_000)} MB",)
    if seconds is None:
        return ProbeResult(ProbeStatus.FAILED, "Nie udało się zmierzyć czasu startu", details)
    passed = seconds < START_LIMIT_SECONDS
    return ProbeResult(
        ProbeStatus.PASSED if passed else ProbeStatus.FAILED,
        f"Start trwał {format_decimal(seconds)} s",
        details,
    )


def count_required(results: Mapping[int, ProbeResult]) -> tuple[int, int]:
    """How many required probes passed, and how many there are."""
    required = [probe.number for probe in PROBES if probe.required]
    passed = [
        number
        for number in required
        if number in results and results[number].status is ProbeStatus.PASSED
    ]
    return len(passed), len(required)


def render_report(
    environment: Environment, created_at: datetime, results: Mapping[int, ProbeResult]
) -> str:
    """Describe one device as a Markdown section, ready to paste into docs/spike.md."""
    env = environment
    passed, required = count_required(results)
    lines = [
        f"### {env.device}, {env.system}",
        "",
        f"- Data: {_date(created_at)}",
        f"- Aplikacja: {env.app_version}, kompilacja {env.build}",
        f"- Python {env.python_version}, Flet {env.flet_version}",
        f"- Obowiązkowe próby: {passed} z {required}",
        "",
        "| Próba | Wynik | Co się stało |",
        "|---|---|---|",
    ]
    for probe in PROBES:
        result = results.get(probe.number, ProbeResult(ProbeStatus.PENDING, ""))
        title = f"{probe.number}. {probe.title}"
        if probe.required:
            title = f"**{title}**"
        notes = "; ".join(note for note in (result.summary, *result.details) if note)
        lines.append(f"| {title} | {result.status.value} | {_cell(notes)} |")
    return "\n".join(lines) + "\n"


def format_decimal(value: float) -> str:
    """Format with one decimal place and the Polish decimal comma."""
    return f"{value:.1f}".replace(".", ",")


def _date(moment: datetime) -> str:
    return f"{moment:%d.%m.%Y %H:%M}"


def _cell(text: str) -> str:
    """Keep free text inside one Markdown table cell."""
    return " ".join(text.split()).replace("|", "\\|")
