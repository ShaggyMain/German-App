"""Checking recordings: only a real 16 kHz mono WAV with sound may go further."""

import array
import math
import wave
from pathlib import Path

import pytest

from probes.recording import judge_recording, new_recording_path, read_recording
from trasa_core.diagnostics import ProbeStatus


def write_wav(
    path: Path, *, seconds: float = 3, rate: int = 16_000, channels: int = 1, volume: int = 8_000
) -> Path:
    samples = (
        round(volume * math.sin(2 * math.pi * 440 * frame / rate))
        for frame in range(round(seconds * rate))
        for _ in range(channels)
    )
    with wave.open(str(path), "wb") as target:
        target.setnchannels(channels)
        target.setsampwidth(2)
        target.setframerate(rate)
        target.writeframes(array.array("h", samples).tobytes())
    return path


def test_a_good_recording_waits_for_a_person(tmp_path: Path) -> None:
    result = judge_recording(write_wav(tmp_path / "voice.wav"))

    assert result.status is ProbeStatus.IN_PROGRESS
    assert result.details == (
        "16000 Hz, kanały: 1, 16 bitów",
        "3,0 s",
        "najgłośniejsza próbka: 24%",
    )


def test_facts_are_read_from_the_file(tmp_path: Path) -> None:
    recording = read_recording(write_wav(tmp_path / "voice.wav", seconds=1.5, volume=500))

    assert (recording.sample_rate, recording.channels, recording.sample_bytes) == (16_000, 1, 2)
    assert recording.seconds == pytest.approx(1.5)
    assert recording.peak == pytest.approx(500, abs=1)


@pytest.mark.parametrize(
    ("settings", "summary"),
    [
        ({"rate": 44_100}, "Zły format"),
        ({"channels": 2}, "Zły format"),
        ({"seconds": 0.5}, "za krótkie"),
        ({"seconds": 0}, "za krótkie"),
        ({"volume": 0}, "cisza"),
    ],
)
def test_bad_recordings_fail(tmp_path: Path, settings: dict[str, int], summary: str) -> None:
    result = judge_recording(write_wav(tmp_path / "voice.wav", **settings))

    assert result.status is ProbeStatus.FAILED
    assert summary in result.summary


def test_a_missing_file_fails(tmp_path: Path) -> None:
    assert judge_recording(tmp_path / "missing.wav").summary == "Nagranie nie powstało"


@pytest.mark.parametrize("content", [b"", b"RIFF", b"this is not a sound file"])
def test_a_damaged_file_fails(tmp_path: Path, content: bytes) -> None:
    damaged = tmp_path / "damaged.wav"
    damaged.write_bytes(content)

    assert judge_recording(damaged).summary == "Plik nie jest poprawnym WAV"


def test_the_previous_recording_is_deleted(tmp_path: Path) -> None:
    first = write_wav(new_recording_path(tmp_path))

    second = new_recording_path(tmp_path)

    assert second != first
    assert not first.exists()
