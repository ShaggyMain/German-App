"""The real application, built and started the way `flet build` does it.

    uv run flet test windows apps/client

The tester cannot scroll. Typing into a field brings it into view, so every tap follows
a field next to the button.
"""

import asyncio
import time

import flet.testing as ftt
import probe_server

from trasa_core.probe_protocol import short_fingerprint

WAIT_SECONDS = 20.0


async def wait_for_text(app: ftt.FletTestApp, pattern: str) -> None:
    """Wait until a text matching the pattern is on the screen."""
    deadline = time.monotonic() + WAIT_SECONDS
    while (await app.tester.find_by_text_containing(pattern)).count == 0:
        assert time.monotonic() < deadline, f"Nie ma tekstu: {pattern}"
        await app.tester.pump()
        await asyncio.sleep(0.1)


async def test_automatic_probes_run_at_start(flet_app: ftt.FletTestApp) -> None:
    await wait_for_text(flet_app, "^Aplikacja działa$")
    await wait_for_text(flet_app, "^Zapisano start kompilacji|jest nadal zapis z kompilacji")
    await wait_for_text(flet_app, r"^SQLite 3\.\d+\.\d+$")
    await wait_for_text(flet_app, "^Start trwał")
    await wait_for_text(flet_app, "^Obowiązkowe próby: [12] z 5$")


async def test_german_letters(flet_app: ftt.FletTestApp) -> None:
    await wait_for_text(flet_app, "^Aplikacja działa$")
    field = await flet_app.tester.find_by_key("umlauts")

    await flet_app.tester.enter_text(field, "aous")
    await wait_for_text(flet_app, "^Wpisano „aous”, a wzór to „äöüß”$")

    await flet_app.tester.enter_text(field, "äöüß")
    await wait_for_text(flet_app, "^Wpisano äöüß$")


async def test_connection_to_the_probe_server(flet_app: ftt.FletTestApp) -> None:
    tester = flet_app.tester
    await wait_for_text(flet_app, "^Aplikacja działa$")
    with probe_server.running_server("127.0.0.1") as server:
        await tester.enter_text(await tester.find_by_key("address"), f"127.0.0.1:{server.port}")
        await tester.pump_and_settle()
        await tester.tap(await tester.find_by_text("Połącz"))
        await wait_for_text(flet_app, short_fingerprint(server.fingerprint))

        await tester.pump_and_settle()
        await tester.tap(await tester.find_by_text("Tak"))
        await wait_for_text(flet_app, "^Dobry odcisk przeszedł, zły został odrzucony$")
