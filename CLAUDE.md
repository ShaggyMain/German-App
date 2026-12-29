# Trasa: aplikacja do nauki niemieckiego

Python 3.13, Flet 1.x, SQLite. Android i Windows z jednego kodu. Budżet 0 PLN.
Pełna specyfikacja: `docs/SPEC.md`. Czytaj tylko sekcje potrzebne do bieżącego etapu.
Stan prac: `docs/PROGRESS.md`. Decyzje: `docs/adr/`.

## Współpraca
- Rozmowa i teksty interfejsu po polsku, kod i nazwy po angielsku.
- Jeden etap naraz. Najpierw plan i lista plików, potem zgoda, potem kod.
- Kompletny kod z testami i migracją. Żadnych atrap i ukrytych TODO.
- Odstępstwo od specyfikacji: nowy ADR i pytanie do Michała.
- Commit i push tylko na prośbę.

## Granice
- `packages/core`: tylko biblioteka standardowa i `fsrs`. Bez SQL, sieci, Flet, `datetime.now()` i globalnego `random`.
- SQL tylko w `packages/storage`. Interfejs wywołuje przypadki użycia.
- Zapis odpowiedzi, dziennika zmian i stanów w jednej transakcji.
- Tabel `attempt` i `change_log` nigdy nie aktualizuj ani nie czyść.
- Identyfikatorów treści nie zmieniaj i nie usuwaj; ustaw `retired`.
- AI nie zmienia postępów. Aplikacja musi działać bez huba, Ollamy, Javy i internetu.
- Żadnych tokenów, kluczy ani `user.db` w repozytorium.
- Żadnych usług płatnych, próbnych lub z kartą płatniczą.

## Polecenia
- `uv sync`; `uv run pytest`; `uv run ruff check .`; `uv run mypy packages`
- `uv run flet run apps/client`
- `uv run flet build apk` / `windows` (uzupełnij dokładne opcje po etapie 1)

## Zanim uznasz zadanie za skończone
Testy, ruff i mypy przechodzą, zmiana działa na Windows, a dla ekranów także przy 360 px.
Zmiana schematu ma migrację i test z poprzedniej wersji. `docs/PROGRESS.md` jest aktualny.
