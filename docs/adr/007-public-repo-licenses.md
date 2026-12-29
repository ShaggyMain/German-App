# ADR 007: Publiczne repozytorium, kod MIT, treść CC BY-SA 4.0

- Status: przyjęta 28.12.2026; 29.12.2026 Michał ustalił, że repozytorium jest publiczne od początku
- Źródło: `docs/SPEC.md`, sekcje 2, 4, 13 i 14.3

## Problem

Projekt ma być częścią portfolio i budować się za darmo, a część źródeł treści wymaga udostępnienia jej na tej samej licencji.

## Decyzja

Repozytorium jest publiczne. Kod ma licencję MIT, a treść (`content/` i paczki lekcji) CC BY-SA 4.0.

## Odrzucone możliwości

- Repozytorium prywatne na stałe: miesięczny limit Actions i brak portfolio.

## Skutki

- Standardowe maszyny GitHub Actions są darmowe dla repozytoriów publicznych.
- Dane na licencji BY-SA leżą osobno od kodu MIT, a `content/ATTRIBUTION.md` powstaje z tabeli `source`.
- W repozytorium nie ma tokenów, kluczy ani `user.db`. Klucz podpisu APK jest w GitHub Secrets i w kopii offline.
- Publiczna staje się także cała historia zmian, więc prywatnych notatek nie zapisujemy w repozytorium ani razu. Dlatego `docs/SPEC.md` nie ma sekcji 19, a pełny dokument zostaje u Michała.
- Widoczność repozytorium zmienia właściciel w ustawieniach GitHub.
