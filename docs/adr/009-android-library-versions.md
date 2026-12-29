# ADR 009: Python 3.13 i wersje bibliotek dostępne na Androida

- Status: przyjęta 29.12.2026 razem z planem etapu 1
- Źródło: odstępstwo od `docs/SPEC.md`, sekcja 5 („Wersje na start”); stan pypi.org i pypi.flet.dev z 29.12.2026

## Problem

Specyfikacja przypina `sherpa-onnx` 2.0.4 i `zeroconf` 0.154.1. Na Androida z Pythonem 3.13 tych wersji nie ma: `sherpa-onnx` 2.0.4 ma pakiet na Androida tylko dla Pythona 3.14, a `zeroconf` 0.154.1 nie ma go wcale.

## Decyzja

Zostajemy przy Pythonie 3.13. Telefon i komputer używają tych samych wersji: `sherpa-onnx` 2.0.1 i `zeroconf` 0.154.0.

## Odrzucone możliwości

- Python 3.14: daje `sherpa-onnx` 2.0.4, ale zmienia wersję Pythona z ADR 001 i `CLAUDE.md`. Zostaje jako zapas, gdyby próba 8 nie przeszła na telefonie.
- Inne wersje na telefonie i na komputerze: ten sam kod mógłby działać różnie.

## Skutki

- `sherpa-onnx` 2.0.1 obsługuje modele z sekcji 12.3 specyfikacji: Parakeet TDT 0.6B v3 i Whisper.
- `requires-python` ma wartość `==3.13.*`. Przy `>=3.13` Flet zapakowałby do aplikacji Pythona 3.14.
- `flet build` czyta zależności z `pyproject.toml`, a nie z `uv.lock`. Dlatego `apps/client/pyproject.toml` podaje dokładne wersje (`==`), a test pilnuje, żeby zgadzały się z `uv.lock`.
- Próbna instalacja całego zestawu dla Androida (arm64) przeszła. Działanie na telefonie sprawdzają próby 7 i 8 etapu 1.
- Przed etapem 9 sprawdzamy, czy nowsze wersje mają już pakiety dla Pythona 3.13.
