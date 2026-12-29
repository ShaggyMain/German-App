# ADR 002: Dwie bazy SQLite, `content.db` i `user.db`

- Status: przyjęta 28.12.2026
- Źródło: `docs/SPEC.md`, sekcje 2 i 9

## Problem

Lekcje będą aktualizowane paczkami, a odpowiedzi użytkownika muszą przetrwać każdą aktualizację.

## Decyzja

- `content.db`: treść kursu, tylko do odczytu, budowana z plików YAML.
- `user.db`: odpowiedzi, ustawienia, własne słowa i dziennik zmian.

Wymagamy SQLite 3.46 lub nowszego, tabel `STRICT`, trybu `WAL` i `foreign_keys = ON`.

## Odrzucone możliwości

- Jedna baza: aktualizacja lekcji zmieniałaby plik z postępami.

## Skutki

- Aktualizacja lekcji nie dotyka postępów.
- Identyfikatory treści są stałe. Nie zmieniamy ich i nie usuwamy, tylko ustawiamy `retired = 1`.
- SQLite nie pilnuje kluczy obcych między plikami, więc robi to test integralności przy starcie i w CI.
