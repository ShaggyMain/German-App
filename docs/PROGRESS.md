# Postęp prac

Zakres, zadania i pliki każdego etapu opisuje `docs/SPEC.md`, sekcja 16. Tutaj zapisujemy tylko to, co jest zrobione i co ustalono.

**Stan na 29.12.2026:** etap 1 jest prawie skończony. Wszystkie obowiązkowe próby przeszły na telefonie, więc Flet zostaje. Został opis najważniejszego pliku własnymi słowami Michała.

| Etap | Godziny | Kamień milowy | Stan |
|---|---:|---|---|
| 1. Fundamenty i próby techniczne | 10–15 | decyzja o Flet | w toku |
| 2. Baza i rdzeń | 10–15 | | nie rozpoczęty |
| 3. Interfejs | 10–15 | | nie rozpoczęty |
| 4. Słownictwo i powtórki (MVP) | 15–25 | codzienna nauka w aplikacji | nie rozpoczęty |
| 5. Synchronizacja | 15–25 | telefon i komputer razem | nie rozpoczęty |
| 6. Gramatyka | 30–45 | | nie rozpoczęty |
| 7. Dobór ćwiczeń, statystyki i testy | 20–30 | inteligentny plan | nie rozpoczęty |
| 8. Pozostałe moduły | 40–60 | | nie rozpoczęty |
| 9. Mowa, AI i powiadomienia | 25–40 | | nie rozpoczęty |
| 10. Wersja 1.0 | 15–25 | pierwsze pełne wydanie | nie rozpoczęty |

Przy 8–10 h tygodniowo: codzienna nauka w aplikacji (etap 4) po 5–9 tygodniach, telefon i komputer razem (etap 5) po 6–12, inteligentny plan (etap 7) po 11–22, wersja 1.0 po 19–37.

## Kiedy etap jest skończony

Każdy etap wymaga kryteriów z listy poniżej oraz trzech rzeczy wspólnych:

- testy, ruff i mypy przechodzą w CI,
- Michał potwierdził działanie na swoim telefonie i komputerze,
- Michał opisał własnymi słowami, jak działa najważniejszy plik etapu.

### Etap 1. Fundamenty i próby techniczne

- [x] Próby 1, 2, 4, 6 i 9 przechodzą na telefonie
- [x] `docs/spike.md` zawiera wyniki wszystkich dziesięciu prób i decyzję o Flet
- [x] CI działa na Ubuntu i Windows, razem z testem startu aplikacji
- [ ] Michał opisał własnymi słowami, jak działa `apps/client/screens/diagnostics.py`

### Etap 2. Baza i rdzeń

- [ ] Po skasowaniu tabel pochodnych aplikacja odbudowuje je identycznie
- [ ] Przerwany zapis nie zostawia śladu
- [ ] Testy: migracje, transakcje, własność „odtworzenie = zapis na bieżąco”

### Etap 3. Interfejs

- [ ] Wszystko da się obsłużyć kciukiem na telefonie i samą klawiaturą na komputerze
- [ ] Niegotowe moduły są niewidoczne
- [ ] Testy: `flet test` nawigacji, zrzuty ekranu w obu motywach

### Etap 4. Słownictwo i powtórki (MVP)

- [ ] Michał używa aplikacji 7 dni z rzędu zamiast strony i nie traci żadnej odpowiedzi
- [ ] Testy: 100 odpowiedzi wzorcowych, zgodność z biblioteką `fsrs`, import postępu na przykładowym pliku

Do rozstrzygnięcia: czy wielkie ẞ wpisane zamiast ß jest błędem. Tak wyszło w próbie 9 na komputerze.

### Etap 5. Synchronizacja

- [ ] Działa przykład z 20 ćwiczeniami na komputerze i 10 offline na telefonie
- [ ] Przerwanie Wi-Fi w połowie wymiany niczego nie psuje
- [ ] Testy: własności dla 3 urządzeń, zegar przesunięty o ±24 h, przerwane połączenie, zły token i certyfikat, różne wersje schematu

Z próby 7: telefon nie znalazł komputera przez mDNS, chociaż połączenie po wpisaniu adresu działa. Wpisanie adresu musi być równie wygodne jak wykrywanie.

### Etap 6. Gramatyka

- [ ] Każde z 13 zagadnień A1–A2 ma osiem wymaganych elementów
- [ ] 1000 wylosowanych zadań z każdego generatora ma dokładnie jedną poprawną odpowiedź
- [ ] Testy: własności generatorów, 200 odpowiedzi wzorcowych z typami błędów, LanguageTool na próbce zdań

### Etap 7. Dobór ćwiczeń, statystyki i testy

- [ ] Symulacja z sekcji 11.4 mieści się w progach (udział przypadków co najmniej 32%, trafność 72–86%)
- [ ] Test początkowy dla osoby od zera kończy się poniżej 5 minut
- [ ] Testy: symulacja, powtarzalność przy tym samym ziarnie, zapytania SQL na danych wzorcowych

### Etap 8. Pozostałe moduły

- [ ] Każdy scenariusz rozmowy da się przejść wolnym tekstem bez AI i bez internetu
- [ ] Testy: po 20 wypowiedzi na scenariusz, przejście każdej ścieżki grafu, brak LanguageTool

### Etap 9. Mowa, AI i powiadomienia

- [ ] Aplikacja działa tak samo po odinstalowaniu Ollamy i Javy
- [ ] Wyniki modeli są zapisane w dokumentacji
- [ ] Testy: brak usługi, przekroczony czas, błędny JSON, cisza i szum w nagraniu

Do rozstrzygnięcia: specyfikacja zakłada pakiet społeczności `flet-android-notifications`, a Flet 1.2.2 ma już oficjalne rozszerzenie `flet-notifications` dla Androida i Windows. Zmiana wymaga ADR i zgody Michała.

### Etap 10. Wersja 1.0

- [ ] Instalacja na czystym komputerze i telefonie według README trwa poniżej 15 minut
- [ ] README zawiera: jedno zdanie o celu, film (60 sekund), zrzuty z telefonu i komputera, diagram architektury, trzy najciekawsze problemy z rozwiązaniami, instalację, wyniki testów, ograniczenia i informację, że projekt powstaje z Claude Code
- [ ] Repozytorium ma ADR-y, wydania z listą zmian i kilka otwartych zadań
- [ ] Testy: pełna regresja, aktualizacja z każdej wcześniejszej wersji, przywrócenie danych

## Ustalenia przed etapem 1

Pytania z `docs/SPEC.md`, sekcja 21.

| Pytanie | Odpowiedź Michała (29.12.2026) |
|---|---|
| 1. Kolejność celów | tak, bez zmian |
| 2. Czas na programowanie | 8–10 h tygodniowo |
| 3. Sprzęt: karta graficzna, telefon, wersja Androida | 8–12 GB pamięci karty, więc model `qwen3.5:4b`; Android 17, Samsung SM-S921B |
| 4. Repozytorium publiczne od początku? | tak, bez sekcji 19 specyfikacji; widoczność zmienia Michał w ustawieniach GitHub |
| 5. Dostęp do repozytorium VectorMind | tak, tylko odczyt |
| 6. Osoba do przeglądu treści | nie ma; zostają walidator, LanguageTool i przycisk „Zgłoś błąd” |

## Sprawdzone przed etapem 1

- **Wersje bibliotek:** dwie wersje ze specyfikacji nie mają pakietów na Androida dla Pythona 3.13. Zmianę opisuje ADR 009.
- **Własne pakiety w APK:** `packages/*` trafiają do aplikacji przez `[tool.flet.dev_packages]` i muszą używać `hatchling`. `uv_build` nie instaluje się na Androida.
- **Podpis APK:** bez własnego klucza Flet używa klucza testowego danego komputera, a Android odrzuca aktualizację podpisaną innym kluczem. Stały klucz jest potrzebny od pierwszej instalacji.
- **Nazwy techniczne:** `bundle_id` to tożsamość aplikacji na Androidzie, a `company` i `product` wyznaczają folder danych na Windows (`%APPDATA%\<company>\<product>`). Po ich zmianie aplikacja startuje z pustą bazą. „Trasa” to nazwa robocza, więc ostateczną trzeba wybrać przed etapem 4, kiedy pojawią się prawdziwe dane.
- **Zamknięcie okna** kończy proces od razu, bez sprzątania. Odpowiedź musi być w bazie, zanim pojawi się następne ćwiczenie.
- **Sieć lokalna:** domyślny `targetSdk` to 36, czyli tyle, ile zakłada sekcja 10.5 specyfikacji. Ustawiamy go jawnie.
- **Pełne budowanie APK:** działa, także z własnym kluczem podpisu. Wyniki są w `docs/spike.md`.

## Co wziąć z VectorMind

Wnioski z przeglądu repozytorium `DART-RADAR-SOFTWARE`. VectorMind jest w TypeScripcie i nie ma pliku licencji, więc przepisanie jego kodu do repozytorium na licencji MIT wymaga zgody Michała.

| Etap | Rozwiązanie | Dlaczego |
|---|---|---|
| 1 i 10 | wydanie z tagu: tag musi zgadzać się z wersją, najpierw szkic, potem pliki, na końcu publikacja | nikt nie pobierze niepełnego wydania |
| 4 | import odporny na powtórzenie tego samego pliku | ponowny import nie dubluje odpowiedzi |
| 6 | własny generator liczb z ziarna (`src/shared/rng.ts`) | `random` w Pythonie nie gwarantuje tych samych wyborów w każdej wersji |
| 6 | testy generatorów: powtarzalność i dokładnie jedna poprawna odpowiedź na każdym poziomie trudności | to samo wymaga etap 6 |
| 10 | sprawdzanie aktualizacji w publicznych wydaniach bez tokenu, z ponawianiem | działa bez konta i sekretów |

Nie przenosimy dwóch rzeczy: zapisu sesji bez transakcji oraz usuwania wydań i przesuwania tagów.

## Uwagi do importu `content/seed/tresc_A1.json` (etap 4)

Plik ma 16 lekcji, 338 haseł i 176 ćwiczeń, tak jak podaje specyfikacja. Przy imporcie trzeba uwzględnić:

- We wszystkich 76 zadaniach `choice` poprawna odpowiedź stoi na pierwszym miejscu. Kolejność trzeba mieszać z ziarna.
- Część z 33 zadań `order` ma więcej niż jeden poprawny szyk, np. „Heute habe ich keine Zeit” i „Ich habe heute keine Zeit”. Walidator wymaga jednej odpowiedzi, więc trzeba dodać warianty albo ustalić pierwsze słowo.
- „die Bank” to dwa słowa o różnej liczbie mnogiej (die Banken, die Bänke), czyli dwa identyfikatory.
- Pole `form` znaczy co innego dla rzeczownika (liczba mnoga), czasownika (3. osoba albo Perfekt) i haseł typu „ist gegangen” (bezokolicznik).
- Polecenie „Es ist 8 Uhr rano. Mówisz:” w lekcji a1-01 miesza dwa języki.
- Plik zawiera też `syllabus`: plan tematów i gramatyki dla poziomów A2–C1, bez lekcji.

## Dziennik

- **29.12.2026:** zapisano specyfikację bez sekcji 19, treść A1, `CLAUDE.md`, ADR 001–008 i ten plik. Zebrano odpowiedzi z sekcji 21, przejrzano VectorMind i przyjęto ADR 009.
- **29.12.2026:** Michał zatwierdził plan etapu 1, razem ze stałym kluczem podpisu od pierwszego APK, nazwami `io.github.shaggymain.trasa` (Android) i `%APPDATA%\ShaggyMain\Trasa` (Windows) oraz pakietami `core` i `storage` już w etapie 1.
- **29.12.2026:** napisano ekran dziesięciu prób z raportem do skopiowania, serwer prób, skrypt instalacji na telefonie, narzędzie do klucza podpisu, testy oraz workflow `ci.yml` i `build.yml`. Dodano pliki licencji z ADR 007 i opis w README.
- **29.12.2026:** Michał sprawdził aplikację na telefonie i komputerze. Obowiązkowe próby przeszły na telefonie, więc Flet zostaje (ADR 001). Na prośbę Michała instalacja jest prosto z GitHub Releases, z instalatorem dla Windows (ADR 010), a próby 6 i 7 mówią, skąd wziąć adres i co blokuje wyszukiwanie.
- **29.12.2026:** opublikowano wydanie 0.1.0 z plikiem APK i instalatorem. Poprawiono test, który na Windows czasem zawodził, a próba 6 mówi po polsku, że komputer przerwał połączenie.
