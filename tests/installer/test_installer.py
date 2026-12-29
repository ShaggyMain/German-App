"""The real installer on a real Windows: install, update, remove.

    $env:TRASA_SETUP = "trasa-setup.exe"; uv run pytest tests/installer

GitHub Actions runs this for every build, before anything is published. On a computer
with Trasa installed it refuses to start, because at the end it removes the application.
"""

import os
import subprocess
import time
from collections.abc import Callable
from pathlib import Path

from trasa_storage.diagnostics import LaunchLog

PROGRAM = Path(os.environ["LOCALAPPDATA"], "Programs", "Trasa")
ROAMING = Path(os.environ["APPDATA"])
SHORTCUT = ROAMING / "Microsoft/Windows/Start Menu/Programs/Trasa.lnk"
DATABASE = ROAMING / "ShaggyMain/Trasa/data/probes.db"


def run_silently(program: Path) -> None:
    options = ("/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART")
    subprocess.run([program, *options], check=True, timeout=300)


def wait_until(condition: Callable[[], bool], what: str) -> None:
    deadline = time.monotonic() + 90
    while not condition():
        assert time.monotonic() < deadline, f"Nie udało się: {what}"
        time.sleep(0.5)


def starts() -> int:
    """How many starts the application has written down in the user's data."""
    return len(LaunchLog(DATABASE).all()) if DATABASE.exists() else 0


def test_install_update_and_remove() -> None:
    setup = Path(os.environ["TRASA_SETUP"]).resolve()
    assert not PROGRAM.exists(), "Trasa jest już zainstalowana, a ten test by ją usunął"
    before = starts()

    run_silently(setup)
    assert SHORTCUT.exists()
    application = subprocess.Popen([PROGRAM / "trasa.exe"])
    wait_until(lambda: starts() == before + 1, "pierwszy start aplikacji")

    # The update comes while the application is open, as it does for a real person.
    old_library = PROGRAM / "site-packages" / "library_of_an_older_version.py"
    old_library.touch()
    run_silently(setup)
    wait_until(lambda: application.poll() is not None, "zamknięcie aplikacji przed aktualizacją")
    assert not old_library.exists()

    updated = subprocess.Popen([PROGRAM / "trasa.exe"])
    wait_until(lambda: starts() == before + 2, "start po aktualizacji na tych samych danych")
    updated.kill()
    updated.wait()

    run_silently(PROGRAM / "unins000.exe")
    wait_until(lambda: not PROGRAM.exists(), "usunięcie programu")
    assert not SHORTCUT.exists()
    assert starts() == before + 2, "odinstalowanie nie może usuwać danych"
