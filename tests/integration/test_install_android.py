"""tools/install_android.ps1 with an imitation of adb and of GitHub Releases.

On Windows it runs in Windows PowerShell 5.1, the version every Windows has.
"""

import hashlib
import json
import os
import shutil
import subprocess
import sys
import threading
from collections.abc import Callable, Iterator
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import ClassVar

import pytest

SCRIPT = Path(__file__).parents[2] / "tools/install_android.ps1"
POWERSHELL = shutil.which("powershell") or shutil.which("pwsh")
PHONE = "List of devices attached\nR58N12ABCDE\tdevice\n"
FAKE_ADB = """
import json, os, sys
with open(os.environ["FAKE_ADB_LOG"], "a", encoding="utf-8") as log:
    log.write(json.dumps(sys.argv[1:]) + "\\n")
if "devices" in sys.argv:
    print(os.environ["FAKE_ADB_DEVICES"])
elif "install" in sys.argv:
    failure = os.environ.get("FAKE_ADB_FAILURE")
    print(f"adb: failed to install: Failure [{failure}]" if failure else "Success", file=sys.stderr)
    sys.exit(1 if failure else 0)
elif "dumpsys" in sys.argv:
    print("    versionCode=12 minSdk=24 targetSdk=36\\n    versionName=0.1.0")
"""

type Installer = Callable[..., subprocess.CompletedProcess[str]]

pytestmark = pytest.mark.skipif(POWERSHELL is None, reason="PowerShell is not installed")


@pytest.fixture
def calls(tmp_path: Path) -> Path:
    """Arguments of every adb call, one JSON list in a line."""
    path = tmp_path / "calls.txt"
    path.touch()
    return path


@pytest.fixture
def install(tmp_path: Path, calls: Path) -> Installer:
    tools = tmp_path / "platform-tools"
    tools.mkdir()
    program = tools / "fake_adb.py"
    program.write_text(FAKE_ADB, encoding="utf-8")
    if os.name == "nt":
        # No paths here: cmd.exe would misread Polish letters, for example in a user name.
        (tools / "adb.cmd").write_text('@"%FAKE_ADB_PYTHON%" "%~dp0fake_adb.py" %*\n')
    else:
        (tools / "adb").write_text(f'#!/bin/sh\nexec "{sys.executable}" "{program}" "$@"\n')
        (tools / "adb").chmod(0o755)

    def run(
        *arguments: str, devices: str = PHONE, failure: str = ""
    ) -> subprocess.CompletedProcess[str]:
        assert POWERSHELL is not None
        temporary = {"TMPDIR": str(tmp_path), "TEMP": str(tmp_path), "TMP": str(tmp_path)}
        fake = {
            "FAKE_ADB_LOG": str(calls),
            "FAKE_ADB_DEVICES": devices,
            "FAKE_ADB_FAILURE": failure,
            "FAKE_ADB_PYTHON": sys.executable,
        }
        path = {"PATH": f"{tools}{os.pathsep}{os.environ['PATH']}"}
        return subprocess.run(
            [POWERSHELL, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", SCRIPT, *arguments],
            env={**os.environ, **temporary, **fake, **path},
            capture_output=True,
            encoding="utf-8",
            timeout=60,
        )

    return run


@pytest.fixture
def release(tmp_path: Path) -> Iterator[tuple[str, Path]]:
    """A server that answers like GitHub; returns its address and its folder."""

    class QuietHandler(SimpleHTTPRequestHandler):
        extensions_map: ClassVar[dict[str, str]] = {"": "application/json"}

        def log_message(self, *_: object) -> None:
            pass

    folder = tmp_path / "github"
    (folder / "releases").mkdir(parents=True)
    handler = partial(QuietHandler, directory=str(folder))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        address = f"http://127.0.0.1:{server.server_port}"
        apk = b"imitation of an APK" * 1000
        (folder / "trasa-0.1.0.apk").write_bytes(apk)
        (folder / "SHA256SUMS.txt").write_text(
            f"{'0' * 64}  trasa-0.1.0-windows.zip\n"
            f"{hashlib.sha256(apk).hexdigest()}  trasa-0.1.0.apk\n",
            encoding="utf-8",
        )
        names = ("SHA256SUMS.txt", "trasa-0.1.0-windows.zip", "trasa-0.1.0.apk")
        assets = [{"name": name, "browser_download_url": f"{address}/{name}"} for name in names]
        (folder / "releases/latest").write_text(
            json.dumps({"tag_name": "v0.1.0", "assets": assets}), encoding="utf-8"
        )
        threading.Thread(target=server.serve_forever, daemon=True).start()
        yield address, folder
        server.shutdown()


@pytest.fixture
def apk(tmp_path: Path) -> Path:
    path = tmp_path / "folder ze spacją" / "trasa.apk"
    path.parent.mkdir()
    path.write_bytes(b"\0" * 1_250_000)
    return path


def adb_calls(calls: Path) -> list[list[str]]:
    return [json.loads(line) for line in calls.read_text(encoding="utf-8").splitlines()]


def test_the_script_keeps_its_byte_order_mark() -> None:
    """Without it Windows PowerShell 5.1 breaks the Polish texts."""
    assert SCRIPT.read_bytes().startswith(b"\xef\xbb\xbf")


def test_a_local_file_is_installed_as_an_update(install: Installer, calls: Path, apk: Path) -> None:
    result = install("-Apk", str(apk))

    assert result.returncode == 0, result.stdout + result.stderr
    assert ["-s", "R58N12ABCDE", "install", "-r", str(apk)] in adb_calls(calls)
    assert "MB). To może potrwać minutę." in result.stdout
    assert "Gotowe: Trasa 0.1.0, kompilacja 12." in result.stdout


def test_the_latest_release_is_checked_and_installed(
    install: Installer, calls: Path, release: tuple[str, Path]
) -> None:
    result = install("-Api", release[0])

    assert result.returncode == 0, result.stdout + result.stderr
    assert "Suma SHA-256 się zgadza." in result.stdout
    installed = Path(adb_calls(calls)[1][-1])
    assert installed.name == "trasa-0.1.0.apk"
    assert installed.read_bytes() == (release[1] / "trasa-0.1.0.apk").read_bytes()


def test_a_damaged_download_is_never_installed(
    install: Installer, calls: Path, release: tuple[str, Path]
) -> None:
    (release[1] / "trasa-0.1.0.apk").write_bytes(b"damaged")

    result = install("-Api", release[0])

    assert result.returncode == 1
    assert "Suma SHA-256 się nie zgadza" in result.stdout
    assert adb_calls(calls) == [["devices"]]


def test_a_missing_release_points_to_the_file_option(
    install: Installer, release: tuple[str, Path]
) -> None:
    result = install("-Api", release[0], "-Tag", "v9.9.9")

    assert result.returncode == 1
    assert "-Apk" in result.stdout


@pytest.mark.parametrize(
    ("devices", "advice"),
    [
        ("List of devices attached\n", "włącz debugowanie USB"),
        ("List of devices attached\nR58N12ABCDE\tunauthorized\n", "zezwól na debugowanie USB"),
        ("List of devices attached\nR58N12ABCDE\toffline\n", "stan: offline"),
        (PHONE + "emulator-5554\tdevice\n", "kilka urządzeń"),
    ],
)
def test_a_phone_that_is_not_ready(
    install: Installer, calls: Path, apk: Path, devices: str, advice: str
) -> None:
    result = install("-Apk", str(apk), devices=devices)

    assert result.returncode == 1
    assert advice in result.stdout
    assert adb_calls(calls) == [["devices"]]


@pytest.mark.parametrize(
    ("failure", "advice"),
    [
        ("INSTALL_FAILED_UPDATE_INCOMPATIBLE: signatures do not match", "innym kluczem"),
        ("INSTALL_FAILED_VERSION_DOWNGRADE", "nowsza kompilacja"),
        ("INSTALL_FAILED_USER_RESTRICTED: Install canceled by user", "Instaluj przez USB"),
        ("INSTALL_FAILED_SOMETHING_NEW", "INSTALL_FAILED_SOMETHING_NEW"),
    ],
)
def test_a_refused_installation_is_explained(
    install: Installer, apk: Path, failure: str, advice: str
) -> None:
    result = install("-Apk", str(apk), failure=failure)

    assert result.returncode == 1
    assert advice in result.stdout


def test_a_missing_file_is_named(install: Installer, calls: Path) -> None:
    result = install("-Apk", "nie-ma.apk")

    assert result.returncode == 1
    assert "Nie ma pliku nie-ma.apk." in result.stdout
    assert adb_calls(calls) == []
