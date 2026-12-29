"""Probe 5: check that the recorder wrote the format needed for speech recognition."""

import array
import contextlib
import sys
import time
import wave
from dataclasses import dataclass
from pathlib import Path

from trasa_core.diagnostics import ProbeResult, ProbeStatus, format_decimal

SAMPLE_RATE = 16_000
CHANNELS = 1
SAMPLE_BYTES = 2
MINIMUM_SECONDS = 1.0
# A working microphone in a quiet room stays well above this, a muted one gives zeros.
SILENCE_PEAK = 100


@dataclass(frozen=True, slots=True)
class Recording:
    """Facts read from a WAV file."""

    sample_rate: int
    channels: int
    sample_bytes: int
    seconds: float
    peak: int


def new_recording_path(folder: Path) -> Path:
    """Return a fresh name and delete the voice recordings made before.

    A repeated name could make the player repeat the previous sound. On Windows the player
    may still hold the last file, so that one is deleted on the next call.
    """
    for old in folder.glob("probe-*.wav"):
        with contextlib.suppress(OSError):
            old.unlink()
    return folder / f"probe-{time.time_ns()}.wav"


def read_recording(path: Path) -> Recording:
    """Read the header and the loudest sample; raises `wave.Error` or `EOFError`."""
    with wave.open(str(path), "rb") as source:
        frames = source.readframes(source.getnframes())
        rate, channels, width = source.getframerate(), source.getnchannels(), source.getsampwidth()
    peak = 0
    if width == SAMPLE_BYTES:
        samples = array.array("h", frames)
        if sys.byteorder == "big":
            samples.byteswap()
        peak = max((abs(sample) for sample in samples), default=0)
    return Recording(
        sample_rate=rate,
        channels=channels,
        sample_bytes=width,
        seconds=len(frames) / (rate * channels * width),
        peak=peak,
    )


def judge_recording(path: Path) -> ProbeResult:
    """A right file is not enough to pass: only a person can hear the voice in it."""
    try:
        recording = read_recording(path)
    except FileNotFoundError:
        return ProbeResult(ProbeStatus.FAILED, "Nagranie nie powstało")
    except (wave.Error, EOFError) as error:
        return ProbeResult(ProbeStatus.FAILED, "Plik nie jest poprawnym WAV", (str(error),))

    details = (
        f"{recording.sample_rate} Hz, kanały: {recording.channels}, "
        f"{recording.sample_bytes * 8} bitów",
        f"{format_decimal(recording.seconds)} s",
        f"najgłośniejsza próbka: {recording.peak * 100 // 32768}%",
    )
    if (recording.sample_rate, recording.channels, recording.sample_bytes) != (
        SAMPLE_RATE,
        CHANNELS,
        SAMPLE_BYTES,
    ):
        return ProbeResult(ProbeStatus.FAILED, "Zły format, potrzebne 16 kHz mono", details)
    if recording.seconds < MINIMUM_SECONDS:
        return ProbeResult(ProbeStatus.FAILED, "Nagranie jest za krótkie", details)
    if recording.peak < SILENCE_PEAK:
        return ProbeResult(ProbeStatus.FAILED, "W nagraniu jest cisza", details)
    return ProbeResult(ProbeStatus.IN_PROGRESS, "Format jest dobry", details)
