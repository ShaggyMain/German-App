# German-App

**Trasa** (nazwa robocza) to aplikacja do nauki niemieckiego dla osób mówiących po polsku. Działa na Androidzie i Windows z jednego kodu w Pythonie, bez konta, opłat i internetu.

**Projekt jest na etapie 1 z 10.** Wersja 0.1.0 ma tylko ekran prób technicznych. Lekcji jeszcze nie ma.

- [Stan prac](docs/PROGRESS.md)
- [Próby techniczne](docs/spike.md): wyniki z telefonu i komputera
- [Specyfikacja](docs/SPEC.md) i [decyzje](docs/adr/)

## Instalacja

Linki zawsze prowadzą do najnowszej wersji. Wszystkie wersje są w [Releases](https://github.com/ShaggyMain/German-App/releases).

### Telefon: [pobierz trasa.apk](https://github.com/ShaggyMain/German-App/releases/latest/download/trasa.apk)

Potrzebny jest Android 7 lub nowszy i 64-bitowy procesor ARM, czyli prawie każdy telefon z ostatnich lat.

1. Otwórz ten link na telefonie. Jeśli przeglądarka ostrzeże przed plikiem, potwierdź pobranie.
2. Otwórz pobrany plik. Za pierwszym razem Android zapyta, czy przeglądarka może instalować aplikacje: zezwól i wróć do instalacji.
3. Jeśli Samsung blokuje instalację, wyłącz na ten czas **Auto Blocker** w ustawieniach zabezpieczeń.

Od 2027 roku Google stopniowo zaostrza zasady instalowania aplikacji spoza sklepu. Gdy telefon nie pozwoli otworzyć pliku, użyj [instalacji kablem](docs/spike.md#instalacja-kablem). Powody i inne drogi opisuje [ADR 010](docs/adr/010-install-from-github-releases.md).

### Komputer: [pobierz trasa-setup.exe](https://github.com/ShaggyMain/German-App/releases/latest/download/trasa-setup.exe)

Potrzebny jest 64-bitowy Windows 10 lub 11. Uprawnienia administratora nie są potrzebne.

1. Pobierz plik. Jeśli przeglądarka go zatrzyma, wybierz przy nim **Zachowaj**.
2. Uruchom go. Windows ostrzeże, bo plik nie ma płatnego podpisu: wybierz **Więcej informacji → Uruchom mimo to**.

### Aktualizacja i dane

Nowszą wersję zainstaluj tak samo, bez usuwania starej. Dane zostają.

- **Telefon:** usunięcie aplikacji kasuje jej dane.
- **Komputer:** usunięcie aplikacji zostawia dane w folderze `%APPDATA%\ShaggyMain\Trasa`.

## Uruchomienie z kodu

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

## Nowe wydanie

1. Podnieś numer wersji we wszystkich plikach `pyproject.toml`, uruchom `uv lock` i połącz zmianę z gałęzią `main`.
2. Na GitHub otwórz **Actions → Build → Run workflow**, zaznacz **Opublikuj wydanie do pobrania** i uruchom.

Po około 10 minutach pliki są w Releases, a linki z tej strony prowadzą do nowej wersji. Bez zaznaczonego pola powstają tylko pliki próbne na stronie uruchomienia.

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
