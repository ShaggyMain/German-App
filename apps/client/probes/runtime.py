"""Probes 8 and 10: the speech library, the start time and the package size."""

import ctypes
import os
import re
import sys
import time
from pathlib import Path

from trasa_core.diagnostics import ProbeResult, ProbeStatus, format_decimal


def load_speech_library() -> ProbeResult:
    """Probe 8: load the native library; it is large, so it is never loaded at start."""
    started = time.perf_counter()
    try:
        import sherpa_onnx
    except (ImportError, OSError) as error:
        details = (f"{type(error).__name__}: {error}",)
        return ProbeResult(ProbeStatus.FAILED, "Biblioteka się nie ładuje", details)
    seconds = format_decimal(time.perf_counter() - started)
    return ProbeResult(
        ProbeStatus.PASSED, f"sherpa-onnx {sherpa_onnx.__version__}", (f"ładowanie: {seconds} s",)
    )


if sys.platform == "win32":

    def _process_age() -> float:
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel32.GetCurrentProcess.restype = ctypes.c_void_p
        kernel32.GetProcessTimes.argtypes = [
            ctypes.c_void_p,
            *[ctypes.POINTER(ctypes.c_uint64)] * 4,
        ]
        created, exited, in_kernel, in_user, now = (ctypes.c_uint64() for _ in range(5))
        times = (ctypes.byref(value) for value in (created, exited, in_kernel, in_user))
        if not kernel32.GetProcessTimes(kernel32.GetCurrentProcess(), *times):
            raise ctypes.WinError(ctypes.get_last_error())
        kernel32.GetSystemTimeAsFileTime(ctypes.byref(now))
        return (now.value - created.value) / 10_000_000  # Windows counts in units of 100 ns

else:

    def _process_age() -> float:
        # The name in parentheses may contain spaces, so count fields after it. Field 22 is
        # the start time in clock ticks since the system started.
        fields = Path("/proc/self/stat").read_text(encoding="utf-8").rpartition(")")[2].split()
        started = int(fields[19]) / os.sysconf("SC_CLK_TCK")
        return time.clock_gettime(time.CLOCK_BOOTTIME) - started


def process_age_seconds() -> float | None:
    """Seconds since the system started this process, or None when it cannot be read.

    In a built application Python runs inside the application process, so this includes
    everything that happened before the first line of Python.
    """
    try:
        return _process_age()
    except (OSError, ValueError, IndexError):
        return None


def package_size_bytes(
    process: Path = Path("/proc/self"), installed: Path = Path("/data/app")
) -> int | None:
    """Size of the installed APK, or None outside Android.

    Android maps the APK into the memory of the process, so its path is in the memory map.
    The map can also name APK files of other packages, for example the system web view.
    """
    try:
        package = (process / "cmdline").read_text(encoding="utf-8").split("\0")[0]
        folder = re.escape(installed.as_posix())
        pattern = rf"{folder}/(?:\S+/)?{re.escape(package)}-[^/\s]*/base\.apk"
        found = re.search(pattern, (process / "maps").read_text(encoding="utf-8"))
        return Path(found[0]).stat().st_size if found else None
    except OSError:
        return None
