# ADR 004: FSRS dla słów, własny model typu Elo dla zagadnień

- Status: przyjęta 28.12.2026
- Źródło: `docs/SPEC.md`, sekcje 2 i 11

## Problem

Aplikacja musi wiedzieć, kiedy powtórzyć słowo i które zagadnienie jest słabe. To dwa różne pytania.

## Decyzja

- Słowa: biblioteka `fsrs`, cel zapamiętania 0,90. Jest gotowa i sprawdzona.
- Zagadnienia: własny model typu Elo w `core/mastery`, z umiejętnością `θ` i zapominaniem. Jest prosty, testowalny i łatwy do wyjaśnienia.

Oba stany są pochodne i dają się odtworzyć z tabeli `attempt`.

## Skutki

- Parametry modelu sprawdzono tylko w symulacji na uproszczonym modelu ucznia. Trzeba je zweryfikować na prawdziwych danych.
- Symulacja z sekcji 11.4 staje się testem automatycznym: udział przypadków co najmniej 32%, trafność 72–86%.
- Dopasowanie własnych parametrów FSRS wymaga PyTorch, którego nie dołączamy. Zostaje opcją na komputerze po 1000 powtórek.
