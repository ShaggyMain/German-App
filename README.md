# German-App

**Trasa** (nazwa robocza) to aplikacja do nauki niemieckiego dla osób mówiących po polsku. Działa na Androidzie i Windows z jednego kodu w Pythonie, bez konta, opłat i internetu.

Projekt jest na etapie 1 z 10: trwają próby techniczne na telefonie. Nie ma jeszcze lekcji ani wydania do pobrania.

- [Stan prac](docs/PROGRESS.md)
- [Próby techniczne](docs/spike.md): instrukcja i wyniki
- [Specyfikacja](docs/SPEC.md) i [decyzje](docs/adr/)

## Uruchomienie

Potrzebny jest [uv](https://docs.astral.sh/uv/). Pythona 3.13 i biblioteki pobierze sam.

```
uv sync
uv run flet run apps/client
```

Sprawdzenie zmian:

```
uv run ruff check .
uv run mypy
uv run pytest
uv run flet test windows apps/client
```

Ostatnie polecenie buduje prawdziwą aplikację i wymaga Visual Studio z narzędziami C++. GitHub Actions uruchamia je przy każdej zmianie.

## Co gdzie jest

| Folder | Zawartość |
|---|---|
| `apps/client` | aplikacja: ekrany i dostęp do urządzenia |
| `packages/core` | zasady i obliczenia, bez interfejsu, sieci i bazy |
| `packages/storage` | baza SQLite, jedyne miejsce z SQL |
| `content` | treść lekcji |
| `tools` | narzędzia na komputer |

## Licencje

Kod ma licencję [MIT](LICENSE), a treść w folderze `content` licencję [CC BY-SA 4.0](content/LICENSE).
