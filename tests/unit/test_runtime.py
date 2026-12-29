"""Measuring the process and the installed package."""

import time
from pathlib import Path

import pytest

from probes import runtime
from trasa_core.diagnostics import ProbeStatus

PACKAGE = "io.github.shaggymain.trasa"


def test_process_age_grows_with_time() -> None:
    started = time.perf_counter()
    before = runtime.process_age_seconds()
    time.sleep(0.2)
    after = runtime.process_age_seconds()
    passed = time.perf_counter() - started

    assert before is not None
    assert after is not None
    assert after - before == pytest.approx(passed, abs=0.1)


def fake_process(folder: Path, *mapped: Path) -> Path:
    """Imitate /proc/self of an Android application."""
    process = folder / "proc"
    process.mkdir()
    (process / "cmdline").write_bytes(PACKAGE.encode() + b"\0" * 20)
    lines = [f"7f00-7f10 r--p 00000000 fd:01 123    {path.as_posix()}\n" for path in mapped]
    (process / "maps").write_text("".join(lines), encoding="utf-8")
    return process


def test_package_size_ignores_other_applications(tmp_path: Path) -> None:
    installed = tmp_path / "app"
    ours = installed / "~~aB1_x==" / f"{PACKAGE}-Zz9-Q==" / "base.apk"
    other = installed / "~~cD2_y==" / "com.google.android.webview-Xy==" / "base.apk"
    for path, size in ((other, 10), (ours, 1234)):
        path.parent.mkdir(parents=True)
        path.write_bytes(b"\0" * size)

    process = fake_process(tmp_path, other, ours)

    assert runtime.package_size_bytes(process, installed) == 1234


def test_package_size_is_unknown_outside_android(tmp_path: Path) -> None:
    assert runtime.package_size_bytes(fake_process(tmp_path), tmp_path / "app") is None
    assert runtime.package_size_bytes(tmp_path / "missing", tmp_path / "app") is None


def test_speech_library_loads_on_this_computer() -> None:
    result = runtime.load_speech_library()

    assert result.status is ProbeStatus.PASSED, result.details
    assert result.summary.startswith("sherpa-onnx ")
