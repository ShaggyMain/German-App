"""Screen with the ten technical probes of stage 1 and a report to copy."""

import asyncio
import os
from collections.abc import Awaitable, Callable
from datetime import UTC, datetime
from functools import partial
from pathlib import Path

import flet as ft
import flet_audio as fta
import flet_audio_recorder as far

from probes import network, recording, runtime
from probes.environment import read_environment
from trasa_core.diagnostics import (
    PROBES,
    UMLAUT_SAMPLE,
    Environment,
    Launch,
    Probe,
    ProbeResult,
    ProbeStatus,
    count_required,
    judge_start,
    judge_umlauts,
    judge_update,
    render_report,
)
from trasa_core.probe_protocol import short_fingerprint
from trasa_storage.diagnostics import LaunchLog, check_sqlite

# Colours of German road signs, docs/SPEC.md, section 8.
YELLOW = "#FFD100"
BLUE = "#00559C"
RED = "#C00D26"
GREEN = "#08703A"
GREY = "#5A6270"
BLACK = "#000000"
WHITE = "#FFFFFF"

TOUCH_HEIGHT = 48
CONTENT_WIDTH = 720
RECORDING_SECONDS = 3
SAMPLE_SOUND = "probe.mp3"  # in apps/client/assets
SERVER_HELP = (
    "Najpierw uruchom na komputerze, w folderze projektu, polecenie "
    "„uv run python tools/probe_server.py”. Pokaże ono adres i odcisk."
)

# Every status has its own icon and text, so colour is never the only signal.
_BADGES = {
    ProbeStatus.PENDING: (ft.Icons.RADIO_BUTTON_UNCHECKED, GREY, WHITE),
    ProbeStatus.IN_PROGRESS: (ft.Icons.HOURGLASS_EMPTY, YELLOW, BLACK),
    ProbeStatus.PASSED: (ft.Icons.CHECK_CIRCLE, GREEN, WHITE),
    ProbeStatus.FAILED: (ft.Icons.CANCEL, RED, WHITE),
}

_PRIMARY_BUTTON = ft.ButtonStyle(
    bgcolor={
        ft.ControlState.DEFAULT: BLUE,
        ft.ControlState.DISABLED: ft.Colors.with_opacity(0.12, ft.Colors.ON_SURFACE),
    },
    color={
        ft.ControlState.DEFAULT: WHITE,
        ft.ControlState.DISABLED: ft.Colors.with_opacity(0.6, ft.Colors.ON_SURFACE),
    },
)

type Step = Callable[[], Awaitable[None]]


def button(
    text: str, on_click: Step, icon: ft.IconData | None = None, *, primary: bool = True
) -> ft.Control:
    """A button that is at least 48 px high."""
    if primary:
        return ft.FilledButton(
            text, icon=icon, on_click=on_click, height=TOUCH_HEIGHT, style=_PRIMARY_BUTTON
        )
    return ft.OutlinedButton(text, icon=icon, on_click=on_click, height=TOUCH_HEIGHT)


class ProbeCard:
    """One probe on the screen: its state, what was found and the next step."""

    def __init__(self, probe: Probe, on_change: Callable[[], None]) -> None:
        self.result = ProbeResult(ProbeStatus.PENDING, "")
        self.busy = False
        self.anchor = f"card-{probe.number}"
        self._on_change = on_change
        self._icon = ft.Icon(ft.Icons.RADIO_BUTTON_UNCHECKED, size=16)
        self._status = ft.Text(size=13, weight=ft.FontWeight.W_600, key=f"status-{probe.number}")
        self._badge = ft.Container(
            ft.Row([self._icon, self._status], spacing=6, tight=True),
            padding=ft.Padding.symmetric(horizontal=10, vertical=4),
            border_radius=12,
        )
        self._summary = ft.Text(selectable=True, key=f"summary-{probe.number}")
        self._details = ft.Text(size=13, selectable=True, color=ft.Colors.ON_SURFACE_VARIANT)
        self._controls = ft.Column(spacing=12, visible=False)
        self._question = ft.Column(spacing=8, visible=False)
        self.view = ft.Container(
            ft.Column(
                [
                    ft.Text(f"{probe.number}. {probe.title}", size=18, weight=ft.FontWeight.W_600),
                    ft.Text(f"Zaliczona, gdy {probe.criterion}."),
                    ft.Row(
                        [self._badge, ft.Text("próba obowiązkowa", visible=probe.required)],
                        spacing=10,
                        wrap=True,
                    ),
                    self._summary,
                    self._details,
                    self._controls,
                    self._question,
                ],
                spacing=8,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            ),
            padding=16,
            border_radius=12,
            border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
            bgcolor=ft.Colors.SURFACE_CONTAINER_LOW,
            key=ft.ScrollKey(self.anchor),  # type: ignore[call-arg]  # Flet hides the argument
        )
        self._render()

    def add_controls(self, *controls: ft.Control) -> None:
        """Add the permanent fields and buttons of this probe."""
        self._controls.controls.extend(controls)
        self._controls.visible = True

    def set_busy(self, busy: bool) -> None:
        """Switch the fields and buttons off while a step is running."""
        self.busy = self._controls.disabled = busy
        self._on_change()

    def show(self, result: ProbeResult) -> None:
        """Replace the result and close the open question."""
        self.result = result
        self._question.visible = False
        self._render()
        self._on_change()

    def ask(self, question: str, on_yes: Step, refusal: str, *extra: ft.Control) -> None:
        """Ask about something only a person can hear or see; "Nie" fails the probe."""

        async def on_no() -> None:
            self.show(ProbeResult(ProbeStatus.FAILED, refusal, self.result.details))

        self._question.controls = [
            *extra,
            ft.Text(question, weight=ft.FontWeight.W_600),
            ft.Row([button("Tak", on_yes), button("Nie", on_no, primary=False)], spacing=12),
        ]
        self._question.visible = True
        self._on_change()

    def _render(self) -> None:
        icon, background, foreground = _BADGES[self.result.status]
        self._icon.icon = icon
        self._icon.color = self._status.color = foreground
        self._badge.bgcolor = background
        self._status.value = self.result.status.value
        self._summary.value = self.result.summary
        self._summary.visible = bool(self.result.summary)
        self._details.value = "\n".join(self.result.details)
        self._details.visible = bool(self.result.details)


class DiagnosticsScreen:
    """Runs the probes and collects their results in one report."""

    def __init__(self, page: ft.Page) -> None:
        self._page = page
        self._data = Path(os.environ["FLET_APP_STORAGE_DATA"])
        self._temp = Path(os.environ["FLET_APP_STORAGE_TEMP"])
        self._environment: Environment | None = None
        self._cards = {probe.number: ProbeCard(probe, self._refresh) for probe in PROBES}
        self._player = fta.Audio(release_mode=fta.ReleaseMode.STOP)
        self._recorder = far.AudioRecorder()
        self._progress = ft.Text(size=18, weight=ft.FontWeight.W_600, key="progress")
        self._device = ft.Text(selectable=True)
        self._list = ft.Column(scroll=ft.ScrollMode.AUTO)
        self._copy = button("Kopiuj raport", self._copy_report, ft.Icons.CONTENT_COPY)
        self._copy.disabled = True
        self._address = ft.TextField(
            label="Adres z ekranu komputera",
            hint_text="na przykład 192.168.1.20",
            helper="Próba 7 może znaleźć adres sama.",
            autocorrect=False,
            enable_suggestions=False,
            # Leave room for the button below the field when the keyboard is open.
            scroll_padding=ft.Padding.only(top=20, bottom=120),
            on_submit=partial(self._run, 6, self._connect),
            key="address",
        )
        self._umlauts = ft.TextField(
            label=f"Wpisz: {UMLAUT_SAMPLE}",
            autocorrect=False,
            enable_suggestions=False,
            on_change=self._check_umlauts,
            key="umlauts",
        )

    async def open(self) -> None:
        """Show the screen, measure the start and run the probes that need no person."""
        self._page.title = "Trasa: próby techniczne"
        self._page.theme = ft.Theme(color_scheme_seed=BLUE)
        self._page.dark_theme = ft.Theme(color_scheme_seed=BLUE)
        self._page.padding = 0
        self._page.appbar = ft.AppBar(
            title=ft.Text("Trasa: próby techniczne"),
            bgcolor=YELLOW,
            color=BLACK,
            elevation_on_scroll=0,
        )
        self._add_controls()
        self._page.add(self._layout())
        # The client handles messages in order: when it answers, it already has the screen.
        environment = await read_environment(self._page)
        start = judge_start(runtime.process_age_seconds(), runtime.package_size_bytes())

        self._environment = environment
        self._device.value = (
            f"{environment.device}, {environment.system}\n"
            f"Aplikacja {environment.app_version}, kompilacja {environment.build}"
        )
        self._copy.disabled = False
        self._cards[1].show(ProbeResult(ProbeStatus.PASSED, "Aplikacja działa"))
        self._cards[10].show(start)
        await self._run(2, partial(self._check_update, environment.build))
        await self._run(3, self._check_sqlite)

    def _add_controls(self) -> None:
        controls: dict[int, list[ft.Control]] = {
            4: [
                button(
                    "Odtwórz dźwięk", partial(self._run, 4, self._play_sample), ft.Icons.PLAY_ARROW
                )
            ],
            5: [button("Nagraj głos", partial(self._run, 5, self._record), ft.Icons.MIC)],
            6: [
                ft.Text(SERVER_HELP, selectable=True),
                self._address,
                button("Połącz", partial(self._run, 6, self._connect), ft.Icons.LINK),
            ],
            7: [button("Szukaj komputera", partial(self._run, 7, self._discover), ft.Icons.SEARCH)],
            8: [
                button(
                    "Załaduj bibliotekę", partial(self._run, 8, self._load_speech), ft.Icons.MEMORY
                )
            ],
            9: [self._umlauts],
        }
        for number, added in controls.items():
            self._cards[number].add_controls(*added)

    def _layout(self) -> ft.Control:
        summary = ft.Column([self._progress, self._device, self._copy], spacing=8)
        content = ft.Column(
            [summary, *(card.view for card in self._cards.values())],
            spacing=16,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        )
        centered = ft.Container(
            content, padding=16, max_width=CONTENT_WIDTH, align=ft.Alignment.TOP_CENTER
        )
        self._list.controls = [centered]
        return ft.SafeArea(self._list, expand=True)

    def _refresh(self) -> None:
        passed, required = count_required(self._results())
        self._progress.value = f"Obowiązkowe próby: {passed} z {required}"
        self._page.update()

    def _results(self) -> dict[int, ProbeResult]:
        return {number: card.result for number, card in self._cards.items()}

    async def _copy_report(self) -> None:
        if self._environment is None:
            return
        report = render_report(self._environment, _now(), self._results())
        await ft.Clipboard().set(report)
        self._page.show_dialog(ft.SnackBar("Raport skopiowany. Wklej go do rozmowy."))

    async def _run(self, number: int, step: Step) -> None:
        """Run one step at a time. An error is a finding of the probe, not a crash."""
        card = self._cards[number]
        if card.busy:
            return
        card.set_busy(True)
        try:
            await step()
        except network.NetworkProbeError as error:
            card.show(ProbeResult(ProbeStatus.FAILED, str(error)))
        except Exception as error:
            details = (f"{type(error).__name__}: {error}",)
            card.show(ProbeResult(ProbeStatus.FAILED, "Próba przerwana błędem", details))
        finally:
            card.set_busy(False)

    async def _check_update(self, build: str) -> None:
        log = LaunchLog(self._data / "probes.db")
        await asyncio.to_thread(log.add, Launch(build, _now()))
        self._cards[2].show(judge_update(build, await asyncio.to_thread(log.all)))

    async def _check_sqlite(self) -> None:
        self._cards[3].show(await asyncio.to_thread(check_sqlite, self._temp / "features.db"))

    async def _play_sample(self) -> None:
        await self._play(SAMPLE_SOUND)
        self._cards[4].show(ProbeResult(ProbeStatus.IN_PROGRESS, "Dźwięk powinien już grać"))
        await self._ask_about_sound(
            4, "Słychać cztery dźwięki, każdy wyższy?", "Słychać dźwięk MP3"
        )

    async def _record(self) -> None:
        card = self._cards[5]
        if not await self._recorder.has_permission():
            card.show(
                ProbeResult(
                    ProbeStatus.FAILED, "Brak zgody na mikrofon. Włącz ją w ustawieniach systemu."
                )
            )
            return
        path = recording.new_recording_path(self._temp)
        configuration = far.AudioRecorderConfiguration(
            encoder=far.AudioEncoder.WAV,
            sample_rate=recording.SAMPLE_RATE,
            channels=recording.CHANNELS,
        )
        if not await self._recorder.start_recording(str(path), configuration):
            card.show(ProbeResult(ProbeStatus.FAILED, "Nagrywanie nie ruszyło"))
            return
        for left in range(RECORDING_SECONDS, 0, -1):
            card.show(ProbeResult(ProbeStatus.IN_PROGRESS, f"Powiedz coś. Zostało: {left} s"))
            await asyncio.sleep(1)
        await self._recorder.stop_recording()

        result = await asyncio.to_thread(recording.judge_recording, path)
        card.show(result)
        if result.status is ProbeStatus.IN_PROGRESS:
            await self._play(str(path))
            play_again = partial(self._play, str(path))
            await self._ask_about_sound(
                5,
                "Słychać Twój głos?",
                "WAV 16 kHz mono, słychać w nim głos",
                button("Odtwórz nagranie", play_again, ft.Icons.PLAY_ARROW, primary=False),
            )

    async def _play(self, source: str) -> None:
        """Play from the beginning; the player itself waits until the file is ready."""
        self._player.src = source
        self._player.update()
        await self._player.play()

    async def _ask_about_sound(
        self, number: int, question: str, confirmed: str, *extra: ft.Control
    ) -> None:
        card = self._cards[number]

        async def heard() -> None:
            card.show(ProbeResult(ProbeStatus.PASSED, confirmed, card.result.details))

        await self._ask(number, question, heard, "Nic nie słychać", *extra)

    async def _ask(
        self, number: int, question: str, on_yes: Step, refusal: str, *extra: ft.Control
    ) -> None:
        """Ask, and scroll to the card: on a phone the question can open below the screen."""
        card = self._cards[number]
        card.ask(question, on_yes, refusal, *extra)
        await self._list.scroll_to(scroll_key=card.anchor, duration=250)

    async def _connect(self) -> None:
        card = self._cards[6]
        address = network.HostAddress.parse(self._address.value or "")
        card.show(ProbeResult(ProbeStatus.IN_PROGRESS, "Łączenie z komputerem"))
        fingerprint = await asyncio.to_thread(network.read_fingerprint, address)

        async def pin() -> None:
            card.show(await asyncio.to_thread(network.check_pinning, address, fingerprint))

        card.show(ProbeResult(ProbeStatus.IN_PROGRESS, "Komputer odpowiedział. Porównaj odcisk."))
        await self._ask(
            6,
            "Na ekranie komputera jest taki sam odcisk?",
            partial(self._run, 6, pin),
            "Odcisk jest inny, więc to nie jest Twój komputer",
            ft.Text(short_fingerprint(fingerprint), size=20, weight=ft.FontWeight.W_600),
        )

    async def _discover(self) -> None:
        card = self._cards[7]
        card.show(ProbeResult(ProbeStatus.IN_PROGRESS, "Szukanie potrwa kilka sekund"))
        discoveries = await asyncio.to_thread(network.discover, self._typed_address())
        address = next((found.address for found in discoveries if found.address), None)
        if address:
            self._address.value = str(address)
        card.show(network.judge_discovery(discoveries))

    def _typed_address(self) -> network.HostAddress | None:
        try:
            return network.HostAddress.parse(self._address.value or "")
        except network.NetworkProbeError:
            return None

    async def _load_speech(self) -> None:
        warning = "Ładowanie. Jeśli aplikacja się zamknie, próba jest niezaliczona."
        self._cards[8].show(ProbeResult(ProbeStatus.IN_PROGRESS, warning))
        self._cards[8].show(await asyncio.to_thread(runtime.load_speech_library))

    async def _check_umlauts(self) -> None:
        self._cards[9].show(judge_umlauts(self._umlauts.value or ""))


def _now() -> datetime:
    """Current time with the time zone of the device."""
    return datetime.now(UTC).astimezone()
