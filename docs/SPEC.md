# Trasa: specyfikacja aplikacji do nauki niemieckiego (Android i Windows)

Wersja 1.0, 28 grudnia 2026. Nazwa „Trasa” jest robocza. Budżet projektu: 0 PLN.

## 0. Instrukcja startowa dla Claude Code

Ten plik jest pełną specyfikacją projektu. Pracujesz z Michałem: czyta kod w Pythonie i pisze go z pomocą AI. Rozmawiaj po polsku, kod i nazwy w kodzie pisz po angielsku, teksty interfejsu po polsku.

**Zrób teraz tylko to:**

1. Zapisz ten dokument jako `docs/SPEC.md`. Jeśli obok leży `tresc_A1.json`, przenieś go do `content/seed/`.
2. Utwórz `CLAUDE.md` z sekcji 20, `docs/adr/` z decyzjami z sekcji 2 (jeden krótki plik na decyzję) i `docs/PROGRESS.md` z listą etapów z sekcji 16.
3. Zadaj Michałowi pytania z sekcji 21.
4. Pokaż plan etapu 1: pliki, polecenia, testy. **Poczekaj na zgodę, zanim napiszesz kod aplikacji.**

**Zasady przez cały projekt:**

- Pracuj nad jednym etapem naraz. Etap kończy się, gdy spełnia wszystkie kryteria ukończenia, testy przechodzą, a Michał potwierdził działanie na swoim telefonie i komputerze.
- Przed każdą zmianą podaj listę plików do utworzenia lub zmiany. Po zmianie wyjaśnij w kilku zdaniach, za co odpowiadają najważniejsze elementy.
- Pisz kompletny kod: z konfiguracją, zależnościami, migracją i testami. Nie twórz atrap. Funkcji, która nie działa, nie pokazuj w interfejsie.
- Nie przebudowuj działających modułów bez powodu. Odstępstwo od tej specyfikacji zapisz jako nowy ADR i zapytaj przed jego wprowadzeniem.
- Biblioteki zmieniają się szybciej niż ten plik. Zanim użyjesz API Flet, sherpa-onnx, FastAPI albo Ollamy, sprawdź aktualną dokumentację. Flet ma własny serwer MCP z opisem API dla danej wersji.
- Nie dodawaj usług płatnych, próbnych ani wymagających karty płatniczej.

## 1. Koncepcja

Trasa prowadzi Polaka od zera do B2 (opcjonalnie C1) z naciskiem na podróże, codzienne rozmowy i pracę w finansach. Działa offline na telefonie i komputerze. Oba urządzenia mają pełną kopię danych i wyrównują je przez domową sieć Wi-Fi.

Cztery zasady, które rozstrzygają spory projektowe:

1. **Reguły przed AI.** Poprawność odpowiedzi ocenia kod oparty na tabelach odmian. AI podpowiada i rozmawia, ale nie decyduje o postępach.
2. **Fakty, a nie stany.** Zapisujemy każdą odpowiedź. Poziom, powtórki i statystyki są z nich wyliczane, więc można je zawsze odbudować.
3. **Generowanie zamiast przepisywania.** Ćwiczenia powstają z szablonów, słownika i ziarna losowego, tak jak w VectorMind. To samo ziarno daje to samo ćwiczenie, więc każdy błąd da się odtworzyć.
4. **Mierzymy produkcję.** Wpisanie lub powiedzenie zdania jest ważniejsze niż wybór z listy.

**Stan wyjściowy.** Michał ma już stronę „Trasa do B2” z 16 lekcjami A1 (338 haseł, 176 ćwiczeń). Tamta strona działa w Claude, więc nie spełnia wymogu pracy offline bez konta. Jej treść jest w `tresc_A1.json` i staje się pierwszą treścią aplikacji.

## 2. Najważniejsze decyzje

| ADR | Decyzja | Powód |
|---|---|---|
| 001 | **Python 3.13 i Flet 1.2** jako jeden kod na Androida i Windows | Jeden język, wspólna logika, stabilne wydanie 1.x od września 2026 |
| 002 | Dwie bazy SQLite: `content.db` (treść, tylko odczyt) i `user.db` (dane użytkownika) | Aktualizacja lekcji nie dotyka postępów |
| 003 | Synchronizacja przez dziennik zmian, bez chmury. Komputer jest hubem w sieci lokalnej, zapasowo plik | 0 PLN bezterminowo, brak limitów, dane zostają w domu |
| 004 | FSRS (biblioteka `fsrs`) dla słów, własny model typu Elo dla zagadnień | FSRS jest gotowy i sprawdzony, Elo jest proste, testowalne i da się je wyjaśnić na rozmowie |
| 005 | Nagrania generowane raz, na komputerze, i dołączane jako pliki MP3 | Telefon nie potrzebuje silnika mowy, wymowa jest zawsze taka sama |
| 006 | AI (Ollama) i LanguageTool działają tylko na komputerze, jako dodatek | Telefon pozostaje lekki, aplikacja działa bez AI |
| 007 | Repozytorium publiczne: kod na licencji MIT, treść na CC BY-SA 4.0 | Portfolio, darmowe GitHub Actions, zgodność z licencjami źródeł |
| 008 | Synchronizacja w etapie 5, a nie 8 | Dopisana na końcu wymusiłaby przebudowę bazy; fundament (dziennik zmian) powstaje już w etapie 2 |

## 3. Problemy w wymaganiach i ich rozwiązania

| Problem | Rozwiązanie |
|---|---|
| Treść A1–C1 we wszystkich modułach to więcej pracy niż sam kod | Generatory ćwiczeń, otwarte dane i publikacja poziomami: wersja 1.0 obejmuje A1–A2, potem B1 i B2. C1 jest opcjonalne |
| Rozmowa z dowolnymi odpowiedziami bez AI | Na telefonie scenariusze rozpoznające intencje w wolnym tekście. Pełna swoboda tylko z Ollamą na komputerze |
| Rozpoznawanie mowy nie mierzy wymowy | Aplikacja pokazuje „zrozumiałość”, a nie ocenę akcentu (sekcja 12) |
| GitHub Actions do synchronizacji | Nie nadaje się: uruchamia zadania z opóźnieniem, wymaga tokenu w aplikacji i trzymałby prywatne dane w historii repozytorium. Zostaje do testów i budowania |
| Synchronizacja „od razu” | W sieci domowej trwa sekundy, ale tylko gdy aplikacja na komputerze jest włączona. Poza domem telefon pracuje offline |
| Przycisk aktualizacji, który uruchamia workflow (jak w VectorMind) | Wymagałby tokenu GitHub w aplikacji, a publiczny plik APK można rozpakować. Tu aplikacja sprawdza publiczne GitHub Releases bez tokenu |
| Instalacja pliku APK spoza sklepu | Od stycznia 2027 Google rozszerza na świat weryfikację deweloperów. Instalacja przez ADB działa bez rejestracji (sekcja 14.4) |
| 3–4 h nauki tygodniowo i cel B2 | To za mało na B2 w 2 lata (potrzeba ok. 6 h). Aplikacja pokazuje prognozę wprost i nie obiecuje terminu |
| Budowanie aplikacji zabiera czas nauce | Do ukończenia etapu 4 nauka toczy się na obecnej stronie, a jej postęp można zaimportować |

## 4. Koszty

Aplikacja nie ma żadnego płatnego składnika. Jedyny wydatek, jaki może się pojawić, dotyczy narzędzia pracy: Claude Code wymaga planu, który Michał już ma. Projekt da się rozwijać również bez niego.

| Element | Technologia | Koszt | Ograniczenia |
|---|---|---:|---|
| Programowanie | VS Code, Python, uv, Git | 0 PLN | Brak |
| Aplikacja Windows | Flet 1.2 (Apache 2.0) | 0 PLN | Lokalne budowanie wymaga narzędzi C++ z Visual Studio Community; można budować wyłącznie w Actions |
| Aplikacja Android | Flet 1.2 | 0 PLN | Plik APK; zasady instalacji w sekcji 14.4 |
| Baza danych | SQLite | 0 PLN | Jeden zapisujący naraz, co tu wystarcza |
| Hub synchronizacji | FastAPI i uvicorn na własnym komputerze | 0 PLN | Działa, gdy komputer jest włączony i w tej samej sieci |
| Automatyzacja | GitHub Actions, repozytorium publiczne | 0 PLN | Standardowe maszyny są darmowe dla repozytoriów publicznych. Prywatne: równowartość 12 USD miesięcznie i 500 MB plików, potem blokada, jeśli nie ma podpiętej karty |
| Dystrybucja | GitHub Releases, ADB | 0 PLN | Windows SmartScreen ostrzeże, bo plik nie ma płatnego podpisu |
| Synteza mowy | Piper z głosami Thorsten i Kerstin (CC0) | 0 PLN | Głos żeński ma niższą jakość; Piper jest na GPL, więc używamy go tylko jako narzędzia do budowania |
| Rozpoznawanie mowy | sherpa-onnx (Apache 2.0) z otwartym modelem | 0 PLN | Model na komputer ok. 0,7 GB |
| Korekta tekstów | LanguageTool uruchomiony lokalnie (LGPL 2.1) | 0 PLN | Wymaga Javy; nie wykrywa wszystkich błędów |
| AI | Ollama z Qwen 3.5 4B albo Gemma 4 12B (Apache 2.0) | 0 PLN | Pobranie 3–8 GB; jakość trzeba zmierzyć |

Darmowe limity GitHub mogą się zmienić. Projekt przetrwa ich utratę, bo wszystko da się zbudować i zainstalować lokalnie jednym poleceniem.

## 5. Wybór technologii

**Python wystarczy na obie platformy, jeśli interfejs zbuduje Flet.** Wersja 1.0 wyszła we wrześniu 2026, a indeks gotowych bibliotek na Androida zawiera m.in. numpy, onnxruntime i sherpa-onnx.

| Kryterium | **Flet 1.2** | Kivy 2.3 | BeeWare (Toga 0.6) | Flutter + Python | React Native + Electron |
|---|---|---|---|---|---|
| Jeden kod na Androida i Windows | tak | tak | tak | interfejs tak, logika w Dart | dwa projekty |
| Udział Pythona | cały kod | cały kod | cały kod | tylko hub i treść | tylko hub i treść |
| Wygląd i responsywność | bardzo dobre (Flutter) | trzeba budować od zera | natywne, mało kontrolek | najlepsze | bardzo dobre |
| Dojrzałość | stabilne 1.x, młode | dojrzałe, rzadkie wydania | wersja beta | bardzo dojrzałe | bardzo dojrzałe |
| Nagrywanie i odtwarzanie dźwięku | oficjalne rozszerzenia | dodatki społeczności | ograniczone | pełne | pełne |
| Budowanie APK | jedno polecenie | Buildozer, najwygodniej na Linuksie | Briefcase | jedno polecenie | Expo lub Gradle |
| Ocena | **wybór** | odpada: koszt interfejsu | odpada: za wcześnie | plan awaryjny | odpada: brak Pythona |

**Słabe strony Flet:** starsze poradniki z sieci opisują wersje 0.x i nie działają, start aplikacji na telefonie jest wolniejszy niż w Kotlinie, a powiadomienia zapewnia tylko rozszerzenie społeczności.

**Plan awaryjny.** Rdzeń (`packages/core`) nie zna Flet. Jeśli próby w etapie 1 pokażą, że Flet nie wystarcza na telefonie, wymieniamy wyłącznie `apps/client`. Decyzja zapada po etapie 1, a nie później.

**Wersje na start** (sprawdzone w PyPI 28.12.2026): `flet`, `flet-audio`, `flet-audio-recorder`, `flet-secure-storage`, `flet-permission-handler`, `flet-charts` 1.2.2; `fsrs` 6.3.5; `fastapi` 0.170.1; `uvicorn` 0.58.0; `pydantic` 2.14.4; `zeroconf` 0.154.1; `sherpa-onnx` 2.0.4; `piper-tts` 1.9.3; `hypothesis` 6.179.0. Przypnij je w `uv.lock`.

## 6. Architektura

```mermaid
flowchart LR
  subgraph T["Telefon (Android)"]
    UI1["Interfejs Flet"] --> C1["core: nauka, ocena, dobór"]
    C1 --> DB1[("user.db")]
    C1 --> CT1[("content.db + MP3")]
    DB1 --> S1["klient synchronizacji"]
  end
  subgraph K["Komputer (Windows)"]
    UI2["Interfejs Flet"] --> C2["core: ten sam kod"]
    C2 --> DB2[("user.db")]
    C2 --> CT2[("content.db + MP3")]
    HUB["hub: FastAPI"] --> DB2
    HUB --> LT["LanguageTool"]
    HUB --> OL["Ollama"]
    HUB --> ASR["sherpa-onnx"]
  end
  S1 <-->|"HTTPS w domowym Wi-Fi"| HUB
  subgraph G["GitHub"]
    ACT["Actions: testy i budowanie"] --> REL["Releases: APK, instalator, paczki treści"]
  end
  REL -.->|"aktualizacje"| T
  REL -.->|"aktualizacje"| K
```

**Zasady zależności**

- `core` używa tylko biblioteki standardowej i `fsrs`. Nie zna bazy, sieci ani interfejsu. Czas i losowość dostaje z zewnątrz (`Clock`, `Rng`), więc testy są powtarzalne.
- `storage` implementuje repozytoria zdefiniowane w `core`. SQL istnieje tylko tutaj.
- `client` wywołuje przypadki użycia (`StartSession`, `SubmitAnswer`, `BuildPlan`), a nie SQL.
- `hub` działa w procesie aplikacji na Windows, w osobnym wątku, i korzysta z tych samych repozytoriów.
- Operacje dłuższe niż 50 ms wykonuj poza pętlą zdarzeń Flet, bo blokują interfejs.

```
trasa/
├── CLAUDE.md
├── pyproject.toml            # obszar roboczy uv, ruff, mypy, pytest
├── docs/                     # SPEC.md, PROGRESS.md, adr/, architecture.md
├── packages/
│   ├── core/trasa_core/
│   │   ├── domain/           # encje, typy błędów, zdarzenia
│   │   ├── srs/              # opakowanie FSRS
│   │   ├── mastery/          # model Elo dla zagadnień
│   │   ├── planner/          # priorytety, układanie sesji
│   │   ├── generators/       # ćwiczenia z szablonów
│   │   ├── grading/          # ocena odpowiedzi, typy błędów
│   │   ├── dialog/           # scenariusze rozmów
│   │   ├── placement/        # test początkowy i okresowe
│   │   └── stats/
│   ├── storage/trasa_storage/  # migrations/*.sql, repozytoria, kopie zapasowe
│   └── sync/trasa_sync/        # hlc, protokół, scalanie, klient, format pliku
├── apps/
│   ├── client/               # Flet: main.py, screens/, components/, theme.py, assets/
│   └── hub/                  # FastAPI: api/, pairing.py, ai/, asr.py
├── content/                  # źródła YAML, seed/, ATTRIBUTION.md
├── tools/                    # content_build, tts_build, install_android.ps1
├── tests/                    # unit/, integration/, property/, golden/
└── .github/workflows/        # ci.yml, build.yml, content.yml
```

## 7. Moduły i funkcje

Kolumna „Wersja”: **MVP** po etapie 4, **1.0** po etapie 10, **1.x** później.

### 7.1. Słownictwo (A)

| Funkcja | Wersja |
|---|---|
| Karty niemiecko-polskie i polsko-niemieckie z wpisywaniem odpowiedzi | MVP |
| Osobne powtórki dla rodzajnika, liczby mnogiej i słuchu (pole `facet`) | MVP |
| Przykładowe zdania i wymowa z pliku MP3 | MVP |
| Własne słowa i zestawy, import i eksport CSV | MVP |
| Zadania w kontekście: luka w zdaniu z odmienioną formą, ułożenie zdania ze słowem | 1.0 |
| Kategorie tematyczne, synonimy i antonimy | 1.0 |
| Nagrania dla własnych słów, tworzone przez hub | 1.0 |

Nowe słowo wchodzi jako `pl_de`. Rodzajnik i liczba mnoga dochodzą, gdy stabilność karty przekroczy 7 dni. Słowo jest „opanowane”, gdy ma stabilność co najmniej 21 dni **i** zostało poprawnie użyte w zdaniu.

### 7.2. Gramatyka (B)

Każde zagadnienie to jeden plik YAML. Walidator odrzuca plik bez któregokolwiek z ośmiu elementów: wyjaśnienie po polsku, przykłady z tłumaczeniem, ćwiczenia łatwe, średnie i trudne, luki, tłumaczenia zdań, budowanie własnych zdań, test zagadnienia i powiązane typy błędów.

| Zagadnienie | Poziom | Generator | Typowy błąd Polaka |
|---|---|---|---|
| Szyk zdania, czasownik na 2. miejscu | A1 | `word_order` | „Heute ich gehe…” |
| Rodzaj i rodzajniki, `kein` a `nicht` | A1 | `article` | brak rodzajnika, rodzaj jak po polsku |
| Präsens, czasowniki nieregularne | A1 | `conjugation` | brak zmiany samogłoski (er fahrt) |
| Akkusativ | A1 | `verb_case` | der zamiast den |
| Czasowniki rozdzielnie i nierozdzielnie złożone | A1–A2 | `separable` | przedrostek nieprzeniesiony na koniec, ge- w besuchen |
| Czasowniki modalne, tryb rozkazujący | A1 | `modal`, `imperative` | drugi czasownik nie na końcu |
| Dativ, przyimki z Dativem i Akkusativem | A1–A2 | `prep_case` | mit + Akkusativ |
| Przyimki zmienne (wo? wohin?) | A2 | `two_way_prep` | mylenie miejsca i kierunku |
| Zaimki osobowe i dzierżawcze | A1–A2 | `pronoun`, `possessive` | sein zamiast ihr |
| Perfekt: haben czy sein | A2 | `perfekt` | „ich habe gegangen” |
| Zdania podrzędne: weil, dass, wenn | A2 | `subordinate` | czasownik nie na końcu |
| Stopniowanie przymiotników i przysłówków | A2 | `comparison` | „mehr groß” |
| Czasowniki zwrotne i rekcja (warten auf) | A2–B1 | `verb_prep` | kalka polskiego przyimka |
| Deklinacja przymiotnika | A2–B1 | `adj_ending` | końcówka jak po der przy ein |
| Präteritum, Plusquamperfekt | B1 | `tense` | Perfekt zamiast war i hatte |
| Futur I | B1 | `tense` | mylenie werden i wollen |
| Odmiana rzeczownika: Genitiv, -n w Dativie l. mn., N-Deklination | B1 | `noun_decl` | brak -s, den Kollege zamiast den Kollegen |
| Zdania względne | B1 | `relative` | przypadek z niewłaściwego zdania |
| Konstrukcje bezokolicznikowe: zu, um … zu, damit | B1 | `infinitive` | um … zu przy różnych podmiotach |
| Konjunktiv II | B1–B2 | `konjunktiv2` | würde haben zamiast hätte |
| Strona bierna | B1–B2 | `passive` | mylenie werden i sein |
| Spójniki podwójne | B1–B2 | `connector` | brak drugiej części |
| Konjunktiv I, mowa zależna | B2 | `konjunktiv1` | tryb oznajmujący |
| Styl nominalny, rozbudowana przydawka | B2 | brak, treść stała | zbyt długie zdania podrzędne |

Generator `prep_case` pokazuje zasadę działania. Losuje przyimek z listy (mit, aus, für…), rzeczownik z tabeli odmian i szablon zdania. Zna przypadek, więc zna też jedyną poprawną formę i potrafi nazwać błąd.

### 7.3. Słuchanie (C)

Nagrania słów, zdań i dialogów (dwa głosy) powstają z transkrypcji w plikach YAML. Odtwarzacz ma trzy tempa: 85%, 100% i 115%, bez osobnych plików. Kolejność pracy: słuchanie bez tekstu, pytania, powtórne odsłuchanie wybranego zdania, uzupełnianie luk, na końcu transkrypcja. Tempo rośnie, gdy ostatnie 10 zadań ma skuteczność powyżej 85%.

Głos syntetyczny nie przyzwyczai do prawdziwej mowy. Dlatego od A2 plan dnia kieruje do darmowych nagrań Deutsche Welle (sam odnośnik, bez kopiowania) i pozwala wpisać ten czas.

### 7.4. Mówienie (D)

Nagranie własnego głosu i porównanie z wzorem działa zawsze. Rozpoznanie mowy pokazuje, które słowa zostały zrozumiane. Wypowiedź na zadany temat ma limit czasu, listę słów do użycia i samoocenę według trzech pytań. Szczegóły w sekcji 12.

### 7.5. Rozmowy (E)

| Obszar | Scenariusze |
|---|---|
| Podróże | lotnisko, hotel, restauracja, transport publiczny, bilety, pytanie o drogę, wynajem samochodu, zakupy, reklamacja, nagły wypadek |
| Codzienność | przedstawianie się, rozmowa towarzyska, umawianie spotkania, telefon, zainteresowania, opinia, plany i doświadczenia |
| Praca | przedstawienie się w firmie, rozmowa ze współpracownikiem, spotkanie, e-mail, wyjaśnienie problemu, zadawanie pytań, krótka prezentacja, rozmowa z klientem |

**Bez AI:** scenariusz to graf stanów. Każdy stan ma cel (np. „podaj datę przyjazdu”), oczekiwane intencje z listą lematów i wzorców oraz pułapki (pokój zajęty, inna cena). Użytkownik pisze lub mówi dowolnie. Gdy silnik nie rozpozna intencji, rozmówca dopytuje, a po drugiej nieudanej próbie pojawia się podpowiedź.
**Z Ollamą:** model gra rozmówcę w tym samym scenariuszu i pilnuje tych samych celów. Postęp liczy silnik celów, a nie model.

### 7.6. Niemiecki w finansach (F)

| Blok | Zakres | Od poziomu |
|---|---|---|
| Podstawy | faktury i płatności, koszty i przychody, bankowość | A2 |
| Controlling | budżet, plan i wykonanie, odchylenia, rentowność, Excel i raporty | B1 |
| Rachunkowość | bilans, rachunek zysków i strat, przepływy, podatki, kredyty | B1–B2 |
| Komunikacja | e-maile, omawianie wyników, spotkania, prezentacja | B1–B2 |

Generator `variance_comment` losuje małą tabelę plan–wykonanie i prosi o komentarz, np. „Die Personalkosten sind um 5 % auf 1,2 Mio. € gestiegen”. Kod zna liczby, więc sprawdza kierunek, wartości i konstrukcję *um … auf*. Drugi generator, `invoice_email`, tworzy sprawę (zaległa płatność, błędna kwota) i sprawdza, czy e-mail zawiera numer, kwotę, termin i formy grzecznościowe.

### 7.7. Czytanie i pisanie (G)

Teksty własne na każdym poziomie, z pytaniami i podglądem słowa po dotknięciu. Pisanie oceniają kolejno: reguły aplikacji, LanguageTool na komputerze, a na życzenie Ollama. Tekst napisany na telefonie czeka w kolejce (`status = 'queued'`) i wraca sprawdzony po synchronizacji. Każdy błąd dostaje typ, polskie wyjaśnienie i trafia do doboru ćwiczeń.

## 8. Interfejs

Na telefonie dolny pasek z pięcioma pozycjami, od 840 px szerokości boczne menu i układ dwukolumnowy. Zakres działania: 360–1920 px, tryb jasny i ciemny.

| Ekran | Zawartość |
|---|---|
| Dziś (główny) | następny krok z jednym przyciskiem, plan dnia dla 15, 30 lub 60 min, seria dni, czas tygodnia |
| Moduły | siedem kafli z poziomem opanowania i zaległościami |
| Lekcja | cel, słowa, wyjaśnienie, przykłady, przejście do ćwiczeń |
| Ćwiczenie | jedno zadanie, pole odpowiedzi, klawisze ä ö ü ß, wynik z wyjaśnieniem, „Uznaj moją odpowiedź” |
| Fiszki | słowo, wpisanie, dźwięk, przykład |
| Statystyki | wykresy z sekcji 11.6, mapa słabych zagadnień, historia |
| Plan | dni i minuty, cel poziomu, prognoza |
| Profil | poziom w każdej umiejętności z niepewnością, wyniki testów |
| Synchronizacja | sparowane urządzenia, ostatnia wymiana, liczba zmian do wysłania, eksport i import pliku |
| Ustawienia | cel dzienny, tempo mowy, motyw, AI, kopie zapasowe, dziennik błędów |

```
Telefon                          Komputer
┌──────────────────────┐        ┌────────┬───────────────────────┬──────────────┐
│ Następny krok        │        │ Dziś   │ Następny krok         │ Ten tydzień  │
│ Dativ po „mit”, 8 min│        │ Moduły │ Dativ po „mit”, 8 min │ 1:40 z 3:30  │
│ [ Zaczynam ]         │        │ Stat.  │ [ Zaczynam ]          │ Seria: 6 dni │
├──────────────────────┤        │ Plan   ├───────────────────────┤ Słabe punkty │
│ 12 min  Powtórki (31)│        │ Profil │ Plan dnia             │ Dativ   48%  │
│  8 min  Dativ        │        │ Synchr.│ 12 min Powtórki (31)  │ Szyk    61%  │
│ 10 min  Słuchanie    │        │ Ustaw. │  8 min Dativ          │ Rodzaj  70%  │
├──────────────────────┤        │        │ 10 min Słuchanie      │              │
│ Dziś Moduły Stat …   │        │        │                       │              │
└──────────────────────┘        └────────┴───────────────────────┴──────────────┘
```

**Wygląd:** język niemieckich znaków drogowych, spójny z obecną stroną. Żółty `#FFD100` (tło nagłówka), niebieski `#00559C` (akcja), czerwony `#C00D26`, zielony `#08703A`. Rodzajniki zawsze w tych samych kolorach: der niebieski, die czerwony, das zielony, i zawsze także jako tekst. Pola dotyku co najmniej 48 px, kontrast 4,5:1, pełna obsługa klawiatury na Windows (Enter sprawdza i przechodzi dalej).

## 9. Baza danych

Wymagany SQLite 3.46 lub nowszy (tabele `STRICT`, funkcje JSON, tygodnie ISO w `strftime`). Oba schematy i wszystkie zapytania poniżej zostały uruchomione i sprawdzone w SQLite 3.55. Tryb `WAL`, `foreign_keys = ON`, `busy_timeout = 5000`.

**Podział na dwie bazy.** Identyfikatory treści są stałymi napisami, np. `lex.de.rechnung.n1`. Raz wydanego identyfikatora nie wolno zmienić ani usunąć, można tylko ustawić `retired = 1`. SQLite nie pilnuje kluczy obcych między plikami, więc robi to test integralności przy starcie i w CI.

**Kolejne języki.** `lang` jest w tabelach treści, a odmiana leży w `lexeme_form` jako para znacznik–forma. Nowy język to nowa paczka treści i nowe generatory, bez zmiany schematu.

### 9.1. ERD: treść

```mermaid
erDiagram
  SOURCE ||--o{ SENTENCE : pochodzi
  SOURCE ||--o{ LEXEME : pochodzi
  SOURCE ||--o{ MEDIA : pochodzi
  LEXEME ||--o{ LEXEME_FORM : odmienia
  LEXEME ||--o{ LEXEME_TRANSLATION : tlumaczy
  LEXEME ||--o{ LEXEME_RELATION : laczy
  LEXEME ||--o{ LEXEME_TOPIC : nalezy
  TOPIC ||--o{ LEXEME_TOPIC : grupuje
  SENTENCE ||--o{ SENTENCE_LEXEME : zawiera
  LEXEME ||--o{ SENTENCE_LEXEME : wystepuje
  TOPIC ||--o{ LESSON : obejmuje
  LESSON ||--o{ LESSON_CONCEPT : uczy
  CONCEPT ||--o{ LESSON_CONCEPT : wchodzi
  CONCEPT ||--o{ CONCEPT_PREREQ : wymaga
  CONCEPT ||--o{ EXERCISE_CONCEPT : cwiczy
  EXERCISE ||--o{ EXERCISE_CONCEPT : sprawdza
  MEDIA ||--o{ EXERCISE : odtwarza
  CONCEPT ||--o{ ERROR_TYPE : opisuje
```

### 9.2. ERD: dane użytkownika

```mermaid
erDiagram
  DEVICE ||--o{ CHANGE_LOG : zapisuje
  DEVICE ||--o{ STUDY_SESSION : prowadzi
  STUDY_SESSION ||--o{ ATTEMPT : zawiera
  STUDY_SESSION ||--o{ TEST_RESULT : konczy
  ATTEMPT ||--o{ ATTEMPT_CONCEPT : dotyczy
  ATTEMPT ||--o{ ATTEMPT_ERROR : wykazuje
  ATTEMPT }o..|| CARD_STATE : odbudowuje
  ATTEMPT_CONCEPT }o..|| CONCEPT_STATE : odbudowuje
  STUDY_SESSION }o..|| DAILY_STAT : odbudowuje
  EXTERNAL_STUDY }o..|| DAILY_STAT : odbudowuje
  USER_WORD ||..o{ CARD_STATE : ma
  SETTING {
    text key PK
    text hlc
  }
  WRITING {
    text id PK
    text status
  }
```

Linia przerywana oznacza stan pochodny albo powiązanie bez klucza obcego.

### 9.3. Tabele: `content.db`

```sql
-- content.db: treść kursu, tylko do odczytu, budowana przez tools/content
CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT NOT NULL) STRICT;
CREATE TABLE source (
  id TEXT PRIMARY KEY, name TEXT NOT NULL, url TEXT, license TEXT NOT NULL, attribution TEXT NOT NULL) STRICT;
CREATE TABLE concept (                    -- zagadnienie gramatyczne albo umiejętność
  id TEXT PRIMARY KEY,                    -- np. 'gram.case.dative.prep'
  lang TEXT NOT NULL DEFAULT 'de', level TEXT NOT NULL CHECK (level IN ('A1','A2','B1','B2','C1')),
  skill TEXT NOT NULL CHECK (skill IN ('vocab','grammar','listening','speaking','reading','writing')),
  title_pl TEXT NOT NULL, explanation_md TEXT, goal_weight REAL NOT NULL DEFAULT 0.5 CHECK (goal_weight BETWEEN 0 AND 1),
  position INTEGER NOT NULL, retired INTEGER NOT NULL DEFAULT 0) STRICT;
CREATE TABLE concept_prereq (
  concept_id TEXT NOT NULL REFERENCES concept(id), prereq_id TEXT NOT NULL REFERENCES concept(id),
  PRIMARY KEY (concept_id, prereq_id), CHECK (concept_id <> prereq_id)) STRICT, WITHOUT ROWID;
CREATE TABLE topic (id TEXT PRIMARY KEY, title_pl TEXT NOT NULL, domain TEXT NOT NULL
  CHECK (domain IN ('daily','travel','work','finance')), position INTEGER NOT NULL) STRICT;
CREATE TABLE lexeme (                     -- słowo lub wyrażenie
  id TEXT PRIMARY KEY,                    -- np. 'lex.de.rechnung.n1', nigdy nie zmieniane
  lang TEXT NOT NULL DEFAULT 'de', lemma TEXT NOT NULL, lemma_search TEXT NOT NULL,
  pos TEXT NOT NULL, level TEXT NOT NULL, gender TEXT CHECK (gender IN ('m','f','n')),
  plural TEXT, ipa TEXT, freq_rank INTEGER, source_id TEXT REFERENCES source(id),
  retired INTEGER NOT NULL DEFAULT 0) STRICT;
CREATE INDEX ix_lexeme_search ON lexeme(lemma_search);
CREATE INDEX ix_lexeme_level ON lexeme(level, freq_rank);
CREATE TABLE lexeme_form (                -- odmiana: przypadki, osoby, czasy
  lexeme_id TEXT NOT NULL REFERENCES lexeme(id), tag TEXT NOT NULL,  -- np. 'dat.sg', 'praes.3sg', 'part2'
  form TEXT NOT NULL, PRIMARY KEY (lexeme_id, tag, form)) STRICT, WITHOUT ROWID;
CREATE TABLE lexeme_translation (
  lexeme_id TEXT NOT NULL REFERENCES lexeme(id), lang TEXT NOT NULL DEFAULT 'pl', text TEXT NOT NULL,
  position INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (lexeme_id, lang, text)) STRICT, WITHOUT ROWID;
CREATE TABLE lexeme_relation (
  a_id TEXT NOT NULL REFERENCES lexeme(id), b_id TEXT NOT NULL REFERENCES lexeme(id),
  kind TEXT NOT NULL CHECK (kind IN ('synonym','antonym','derived')), PRIMARY KEY (a_id, b_id, kind)) STRICT, WITHOUT ROWID;
CREATE TABLE lexeme_topic (
  lexeme_id TEXT NOT NULL REFERENCES lexeme(id), topic_id TEXT NOT NULL REFERENCES topic(id),
  PRIMARY KEY (lexeme_id, topic_id)) STRICT, WITHOUT ROWID;
CREATE TABLE sentence (
  id TEXT PRIMARY KEY, de TEXT NOT NULL, pl TEXT NOT NULL, level TEXT NOT NULL,
  source_id TEXT NOT NULL REFERENCES source(id)) STRICT;
CREATE TABLE sentence_lexeme (
  sentence_id TEXT NOT NULL REFERENCES sentence(id), lexeme_id TEXT NOT NULL REFERENCES lexeme(id),
  PRIMARY KEY (sentence_id, lexeme_id)) STRICT, WITHOUT ROWID;
CREATE INDEX ix_sentence_lexeme ON sentence_lexeme(lexeme_id);
CREATE TABLE lesson (
  id TEXT PRIMARY KEY, level TEXT NOT NULL, topic_id TEXT REFERENCES topic(id), title_pl TEXT NOT NULL,
  position INTEGER NOT NULL, body_json TEXT NOT NULL CHECK (json_valid(body_json))) STRICT;
CREATE TABLE lesson_concept (
  lesson_id TEXT NOT NULL REFERENCES lesson(id), concept_id TEXT NOT NULL REFERENCES concept(id),
  PRIMARY KEY (lesson_id, concept_id)) STRICT, WITHOUT ROWID;
CREATE TABLE media (
  id TEXT PRIMARY KEY, path TEXT NOT NULL UNIQUE, kind TEXT NOT NULL CHECK (kind IN ('word','sentence','dialog')),
  duration_ms INTEGER NOT NULL, wpm INTEGER, transcript_de TEXT NOT NULL, transcript_pl TEXT,
  sha256 TEXT NOT NULL, source_id TEXT NOT NULL REFERENCES source(id)) STRICT;
CREATE TABLE exercise (                   -- ćwiczenie stałe albo szablon generatora
  id TEXT PRIMARY KEY, kind TEXT NOT NULL,  -- 'gap','translate','order','choice','dictation','listen_qa','read_qa','write','speak','dialog'
  generator TEXT,                         -- np. 'prep_case'; NULL = ćwiczenie stałe
  spec_json TEXT NOT NULL CHECK (json_valid(spec_json)),
  level TEXT NOT NULL, difficulty REAL NOT NULL DEFAULT 0, est_seconds INTEGER NOT NULL DEFAULT 20,
  test_only INTEGER NOT NULL DEFAULT 0, media_id TEXT REFERENCES media(id), retired INTEGER NOT NULL DEFAULT 0) STRICT;
CREATE TABLE exercise_concept (
  exercise_id TEXT NOT NULL REFERENCES exercise(id), concept_id TEXT NOT NULL REFERENCES concept(id),
  weight REAL NOT NULL DEFAULT 1, PRIMARY KEY (exercise_id, concept_id)) STRICT, WITHOUT ROWID;
CREATE INDEX ix_exercise_concept ON exercise_concept(concept_id);
CREATE TABLE error_type (id TEXT PRIMARY KEY, concept_id TEXT REFERENCES concept(id), title_pl TEXT NOT NULL,
  hint_pl TEXT NOT NULL) STRICT;           -- np. 'CASE_DAT_AKK'
```

### 9.4. Tabele: `user.db`

```sql
-- user.db: dane użytkownika. Fakty są niezmienne, stany pochodne da się odbudować.
CREATE TABLE schema_migration (version INTEGER PRIMARY KEY, applied_at TEXT NOT NULL) STRICT;
CREATE TABLE device (
  id TEXT PRIMARY KEY, name TEXT NOT NULL, platform TEXT NOT NULL CHECK (platform IN ('android','windows')),
  is_self INTEGER NOT NULL DEFAULT 0, cert_sha256 TEXT, last_sync_at TEXT, revoked INTEGER NOT NULL DEFAULT 0) STRICT;
CREATE UNIQUE INDEX ux_device_self ON device(is_self) WHERE is_self = 1;
CREATE TABLE change_log (                 -- jedyne, co podróżuje między urządzeniami
  device_id TEXT NOT NULL REFERENCES device(id), seq INTEGER NOT NULL CHECK (seq > 0),
  hlc TEXT NOT NULL, entity TEXT NOT NULL, entity_id TEXT NOT NULL,
  op TEXT NOT NULL CHECK (op IN ('add','put','delete')), schema_v INTEGER NOT NULL,
  body_json TEXT NOT NULL CHECK (json_valid(body_json)),
  PRIMARY KEY (device_id, seq)) STRICT, WITHOUT ROWID;
CREATE INDEX ix_change_entity ON change_log(entity, entity_id, hlc);

-- fakty: tylko dopisywane
CREATE TABLE study_session (
  id TEXT PRIMARY KEY, device_id TEXT NOT NULL REFERENCES device(id), kind TEXT NOT NULL
    CHECK (kind IN ('daily','review','lesson','weak','placement','periodic','free')),
  seed INTEGER NOT NULL, planned_min INTEGER, started_at TEXT NOT NULL, local_day TEXT NOT NULL,
  active_ms INTEGER NOT NULL DEFAULT 0, hlc TEXT NOT NULL) STRICT;
CREATE INDEX ix_session_day ON study_session(local_day);
CREATE TABLE attempt (                    -- jedna odpowiedź
  id TEXT PRIMARY KEY, session_id TEXT NOT NULL REFERENCES study_session(id),
  item_kind TEXT NOT NULL CHECK (item_kind IN ('lexeme','user_word','exercise')),
  item_id TEXT NOT NULL, facet TEXT NOT NULL DEFAULT 'pl_de',  -- 'pl_de','de_pl','article','plural','listen'
  gen_seed INTEGER, skill TEXT NOT NULL, prompt TEXT NOT NULL, expected TEXT NOT NULL, answer TEXT NOT NULL,
  score REAL NOT NULL CHECK (score BETWEEN 0 AND 1), rating INTEGER CHECK (rating BETWEEN 1 AND 4),
  duration_ms INTEGER NOT NULL CHECK (duration_ms >= 0), graded_by TEXT NOT NULL
    CHECK (graded_by IN ('rule','languagetool','llm','self')),
  overridden INTEGER NOT NULL DEFAULT 0, answered_at TEXT NOT NULL, hlc TEXT NOT NULL) STRICT;
CREATE INDEX ix_attempt_item ON attempt(item_kind, item_id, facet, hlc);
CREATE INDEX ix_attempt_session ON attempt(session_id);
CREATE TABLE attempt_concept (
  attempt_id TEXT NOT NULL REFERENCES attempt(id) ON DELETE CASCADE, concept_id TEXT NOT NULL,
  weight REAL NOT NULL DEFAULT 1, PRIMARY KEY (attempt_id, concept_id)) STRICT, WITHOUT ROWID;
CREATE INDEX ix_attempt_concept ON attempt_concept(concept_id);
CREATE TABLE attempt_error (
  attempt_id TEXT NOT NULL REFERENCES attempt(id) ON DELETE CASCADE, error_type TEXT NOT NULL,
  fragment TEXT NOT NULL DEFAULT '', PRIMARY KEY (attempt_id, error_type, fragment)) STRICT, WITHOUT ROWID;
CREATE TABLE test_result (
  id TEXT PRIMARY KEY, session_id TEXT REFERENCES study_session(id), kind TEXT NOT NULL
    CHECK (kind IN ('placement','periodic','external')), taken_at TEXT NOT NULL, level TEXT,
  scores_json TEXT NOT NULL CHECK (json_valid(scores_json)), hlc TEXT NOT NULL) STRICT;
CREATE TABLE external_study (             -- nauka poza aplikacją
  id TEXT PRIMARY KEY, skill TEXT NOT NULL, minutes INTEGER NOT NULL CHECK (minutes BETWEEN 1 AND 600),
  local_day TEXT NOT NULL, note TEXT, hlc TEXT NOT NULL) STRICT;

-- dane edytowalne: wygrywa najnowszy znacznik hlc, usunięcie to deleted = 1
CREATE TABLE user_word (
  id TEXT PRIMARY KEY, de TEXT NOT NULL, pl TEXT NOT NULL, gender TEXT CHECK (gender IN ('m','f','n')),
  plural TEXT, example_de TEXT, example_pl TEXT, tags_json TEXT NOT NULL DEFAULT '[]' CHECK (json_valid(tags_json)),
  created_at TEXT NOT NULL, hlc TEXT NOT NULL, deleted INTEGER NOT NULL DEFAULT 0) STRICT;
CREATE TABLE setting (
  key TEXT PRIMARY KEY, value_json TEXT NOT NULL CHECK (json_valid(value_json)),
  scope TEXT NOT NULL DEFAULT 'shared' CHECK (scope IN ('shared','device')), hlc TEXT NOT NULL) STRICT;
CREATE TABLE writing (
  id TEXT PRIMARY KEY, task_id TEXT, text_de TEXT NOT NULL, status TEXT NOT NULL
    CHECK (status IN ('draft','queued','checked')), feedback_json TEXT CHECK (feedback_json IS NULL OR json_valid(feedback_json)),
  created_at TEXT NOT NULL, hlc TEXT NOT NULL, deleted INTEGER NOT NULL DEFAULT 0) STRICT;

-- stany pochodne: nie synchronizują się, odbudowuje je odtworzenie faktów
CREATE TABLE card_state (
  item_kind TEXT NOT NULL, item_id TEXT NOT NULL, facet TEXT NOT NULL,
  stability REAL NOT NULL, difficulty REAL NOT NULL, state INTEGER NOT NULL, reps INTEGER NOT NULL,
  lapses INTEGER NOT NULL, last_at TEXT NOT NULL, due_at TEXT NOT NULL, suspended INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY (item_kind, item_id, facet)) STRICT, WITHOUT ROWID;
CREATE INDEX ix_card_due ON card_state(due_at) WHERE suspended = 0;
CREATE TABLE concept_state (
  concept_id TEXT PRIMARY KEY, theta REAL NOT NULL DEFAULT 0, n INTEGER NOT NULL DEFAULT 0,
  err_14d REAL NOT NULL DEFAULT 0, last_at TEXT) STRICT;
CREATE TABLE daily_stat (
  local_day TEXT NOT NULL, skill TEXT NOT NULL, active_ms INTEGER NOT NULL DEFAULT 0,
  attempts INTEGER NOT NULL DEFAULT 0, score_sum REAL NOT NULL DEFAULT 0, PRIMARY KEY (local_day, skill)) STRICT, WITHOUT ROWID;
```

### 9.5. Przykładowe zapytania

```sql
-- 1. Karty do powtórki dzisiaj, najpilniejsze najpierw
SELECT item_kind, item_id, facet, due_at FROM card_state
WHERE suspended = 0 AND due_at <= :now ORDER BY due_at LIMIT :n;
-- 2. Najsłabsze zagadnienia z ostatnich 30 dni (min. 5 prób)
SELECT ac.concept_id, COUNT(*) AS proby, ROUND(SUM(a.score * ac.weight) / SUM(ac.weight), 2) AS skutecznosc
FROM attempt a JOIN attempt_concept ac ON ac.attempt_id = a.id
WHERE a.answered_at >= :since GROUP BY ac.concept_id HAVING COUNT(*) >= 5
ORDER BY skutecznosc, proby DESC LIMIT 10;
-- 3. Błędy, które się powtarzają: co najmniej w trzech różnych dniach
SELECT e.error_type, COUNT(*) AS ile, COUNT(DISTINCT s.local_day) AS dni
FROM attempt_error e JOIN attempt a ON a.id = e.attempt_id JOIN study_session s ON s.id = a.session_id
WHERE s.local_day >= :day GROUP BY e.error_type HAVING dni >= 3 ORDER BY ile DESC;
-- 4. Tydzień do tygodnia: minuty i skuteczność
SELECT strftime('%G-W%V', local_day) AS tydzien, ROUND(SUM(active_ms) / 60000.0) AS minuty,
       ROUND(SUM(score_sum) / NULLIF(SUM(attempts), 0), 2) AS skutecznosc
FROM daily_stat GROUP BY tydzien ORDER BY tydzien DESC LIMIT 8;
-- 5. Seria dni nauki (gaps and islands)
WITH d AS (SELECT DISTINCT local_day FROM study_session WHERE active_ms >= 300000),
     g AS (SELECT local_day, julianday(local_day) - ROW_NUMBER() OVER (ORDER BY local_day) AS grp FROM d)
SELECT MIN(local_day) AS od, MAX(local_day) AS do_, COUNT(*) AS dni FROM g GROUP BY grp ORDER BY do_ DESC LIMIT 1;
-- 6. Czego brakuje drugiemu urządzeniu (wektor wersji w JSON: {"device": ostatni_seq})
SELECT c.* FROM change_log c LEFT JOIN json_each(:vector) v ON v.key = c.device_id
WHERE c.seq > COALESCE(v.value, 0) ORDER BY c.hlc LIMIT 500;
```

### 9.6. Jak zapisuje się odpowiedź

W jednej transakcji: `attempt` z zagadnieniami i błędami, wpis w `change_log`, nowy `card_state` lub `concept_state` oraz `daily_stat`. Jeśli którykolwiek krok się nie uda, nie zapisuje się nic. Kopia zapasowa powstaje raz dziennie przez `VACUUM INTO`; zostaje 14 ostatnich.

## 10. Synchronizacja

### 10.1. Wybór rozwiązania

| Rozwiązanie | Koszt | Ocena |
|---|---:|---|
| **Hub na własnym komputerze w sieci Wi-Fi** | 0 PLN | **Wybrane.** Bez limitów i kont |
| **Plik z paczką zmian** (USB, dowolny folder) | 0 PLN | **Wybrane jako zapas.** Ten sam format co w sieci |
| Darmowy plan bazy w chmurze | 0 PLN dziś | Odpada: limity i zasady mogą się zmienić, wymaga konta |
| Repozytorium GitHub jako magazyn danych | 0 PLN | Odpada: token w aplikacji, konflikty, prywatne dane w historii |
| GitHub Actions | 0 PLN | Odpada: służy do zadań, a nie do przechowywania danych |
| Syncthing na plikach SQLite | 0 PLN | Odpada: kopiowanie otwartej bazy grozi uszkodzeniem. Może przenosić paczki zmian |

### 10.2. Zasada działania

Między urządzeniami podróżuje tylko `change_log`. Każde urządzenie numeruje swoje zmiany po kolei (`seq` bez luk). Wektor wersji, np. `{"telefon": 812, "komputer": 1540}`, mówi dokładnie, czego brakuje drugiej stronie.

```mermaid
sequenceDiagram
  participant T as Telefon
  participant K as Komputer (hub)
  T->>K: POST /v1/sync {wektor telefonu, zmiany telefonu}
  K->>K: transakcja: zapis nowych zmian, przeliczenie stanów
  K-->>T: {wektor komputera, brakujące zmiany}
  T->>T: transakcja: zapis i przeliczenie stanów
  T->>K: powtórka, aż wektory będą równe
```

### 10.3. Konflikty

| Dane | Reguła |
|---|---|
| Odpowiedzi, sesje, testy | Nigdy się nie wykluczają: suma zbiorów. Klucz `(device_id, seq)` sprawia, że ta sama zmiana wysłana dwa razy nic nie psuje |
| Własne słowa, ustawienia, teksty | Wygrywa nowszy znacznik HLC. Usunięcie to `deleted = 1`, więc słowo nie „wraca” |
| Powtórki i poziomy | Nie są przesyłane. Po scaleniu urządzenie odtwarza odpowiedzi dla zmienionych kart w kolejności HLC |

**HLC** (hybrydowy zegar logiczny) to napis `czas_ms-licznik-urządzenie`, który sortuje się alfabetycznie. Chroni przed źle ustawionym zegarem. Zmianę z datą ponad 24 h w przyszłości hub przyjmuje, ale pokazuje ostrzeżenie o zegarze.

Przykład: 20 ćwiczeń na komputerze i 10 na telefonie offline. Po wymianie oba urządzenia mają 30 odpowiedzi i, po odtworzeniu, identyczne terminy powtórek.

### 10.4. Interfejs API huba

| Metoda | Cel |
|---|---|
| `GET /v1/health` | wersja aplikacji, protokołu i schematu |
| `POST /v1/pair` | wymiana jednorazowego kodu na token urządzenia |
| `POST /v1/sync` | wymiana zmian, do 500 w paczce, gzip |
| `POST /v1/check-text` | sprawdzenie tekstu (LanguageTool, opcjonalnie Ollama) |
| `POST /v1/transcribe` | rozpoznanie nagrania WAV 16 kHz |
| `GET /v1/audio/{sha256}` | nagranie dla własnego słowa |

Różna wersja schematu: nowsza strona przyjmuje starsze zmiany i je konwertuje, starsza odmawia i prosi o aktualizację. Nic nie ginie, bo zmiany czekają w dzienniku.

### 10.5. Bezpieczeństwo

- Hub nasłuchuje tylko, gdy synchronizacja jest włączona, i tylko w sieci prywatnej. Zapora Windows dostaje regułę wyłącznie dla profilu prywatnego.
- HTTPS z własnym certyfikatem. Przy parowaniu telefon pokazuje skrót odcisku certyfikatu, a Michał porównuje go z ekranem komputera. Potem telefon łączy się tylko z tym certyfikatem.
- Kod parowania ma 8 cyfr, działa 5 minut i dopuszcza 5 prób. Token (256 bitów) leży na telefonie w `flet-secure-storage`, na komputerze tylko jego skrót.
- Zagubiony telefon: `revoked = 1` i token przestaje działać.
- Android: budujemy z `targetSdk` 36, dla którego wystarcza uprawnienie `INTERNET`. Po przejściu na 37 trzeba zadeklarować `ACCESS_LOCAL_NETWORK` i poprosić o nie w trakcie działania.

## 11. Inteligentny system nauki

### 11.1. Ocena odpowiedzi

1. Normalizacja: wielkość liter, odstępy, interpunkcja, `ae/oe/ue/ss` jako zamiennik znaków niemieckich.
2. Porównanie ze wszystkimi poprawnymi wariantami.
3. Wyrównanie słowo po słowie i nazwanie różnicy, np. `GENDER`, `CASE_DAT_AKK`, `VERB_POSITION`, `VERB_FORM`, `ADJ_ENDING`, `PLURAL`, `UMLAUT`, `SPELLING`, `MISSING_WORD`, `WORD_ORDER`.
4. Wynik 0–1. Literówka i brak umlautu: 0,7. Zły rodzajnik przy dobrym słowie: 0,5. Błąd dotyczący ćwiczonego zagadnienia: 0.
5. Użytkownik może uznać swoją odpowiedź. Zapis dostaje `overridden = 1` i nie wpływa na ocenę zagadnienia.

### 11.2. Słowa: FSRS

Biblioteka `fsrs`, cel zapamiętania 0,90. Przeliczenie na ocenę: wynik 0 → Again, do 0,7 → Hard, 1 → Good, a Easy tylko po naciśnięciu „Za łatwe”. Własne parametry można dopasować na komputerze po 1000 powtórek. To opcja, bo optymalizator wymaga PyTorch, którego nie dołączamy do aplikacji.

### 11.3. Zagadnienia: model typu Elo

`σ(x) = 1/(1 + e^(−x))`, `θ` to umiejętność w zagadnieniu, `b` to trudność ćwiczenia, `y` to wynik 0–1, `n` to liczba prób.

```
θ_teraz = θ − 0,25 · ln(1 + dni_od_ostatniej_próby / 14)
p       = σ(θ_teraz − b)                     # przewidywana szansa
K       = max(0,20; 0,8 / (1 + 0,05·n))      # nowe zagadnienie uczy się szybciej
θ       = θ_teraz + K · (y − p)
```

Poprawna odpowiedź wolniejsza niż 2,5 mediany dla danego typu zadania liczy się jako `y = 0,9`. Ćwiczenie dotyczące kilku zagadnień rozdziela wynik według wag z `exercise_concept`, a nazwany błąd przypisuje całą stratę właściwemu zagadnieniu.

### 11.4. Dobór ćwiczeń

```
priorytet = 0,40 · (1 − σ(θ_teraz))
          + 0,25 · odsetek_błędów_z_14_dni      # przy mniej niż 3 próbach: 0,5
          + 0,20 · waga_celu                    # np. finanse wyżej
          + 0,15 · min(dni_od_ostatniej_próby / 21; 1)
          − 0,30 · udział_w_3_ostatnich_sesjach

losowanie z wagą  exp(priorytet / 0,12)
trudność ćwiczenia  b ≈ θ_teraz − 1,10 ± 0,4    # cel: ok. 80% poprawnych
```

**Ograniczenia:** najpierw spełnione wymagania wstępne, najwyżej 40% sesji na jedno zagadnienie i dwa takie same zadania pod rząd. Nowy materiał zatrzymuje się, gdy zaległości przekraczają 150 kart albo ostatni sprawdzian pamięci jest poniżej 75%.

**Skład sesji:** 40% powtórki, 25% słabe zagadnienia, 20% nowy materiał, 15% umiejętność, która zostaje w tyle. Ziarno sesji jest zapisane w `study_session.seed`.

**Sprawdzenie wzorów.** W symulacji 200 uczniów mocnych w podróżach i słabych w Dativie oraz Akkusativie oba przypadki dostały średnio 43% ćwiczeń (przy równym podziale byłoby 20%), słownictwo podróżnicze 6%, a trafność wyniosła 79%. To uproszczony model ucznia, więc parametry trzeba sprawdzić na prawdziwych danych. Ten przypadek ma się stać testem automatycznym: udział przypadków ≥ 32%, trafność 72–86%.

### 11.5. Testy poziomu

**Początkowy** (ok. 15 minut, 25–35 zadań). Pierwsze pytanie: „Czy uczyłeś się już niemieckiego?”. Odpowiedź „nie” proponuje start od zera po 5 zadaniach. Zadania dobierane są adaptacyjnie w czterech częściach: słownictwo, gramatyka, czytanie, słuchanie. Część kończy się, gdy błąd oszacowania spadnie poniżej ustalonego progu albo po 9 zadaniach. Pisanie i mówienie są dobrowolne i nie obniżają wyniku. Test ustawia `θ` i pozwala pominąć lekcje, ale niczego nie oznacza jako opanowane.

**Okresowy** (co 4 tygodnie, ok. 20 minut). Korzysta z ćwiczeń `test_only = 1`, które nigdy nie pojawiają się w treningu, więc mierzy umiejętność, a nie pamięć zadania. Obejmuje wszystkie umiejętności.

**Sprawdzian pamięci** (co tydzień, 20 losowych słów, niezależnie od terminu powtórki) porównuje wynik z prognozą FSRS.

**Uczciwość pomiaru.** Aplikacja podaje „szacowany poziom w aplikacji” z przedziałem niepewności. Poziom CEFR potwierdza dopiero próbny egzamin Goethe, którego wynik wpisuje się ręcznie (`kind = 'external'`).

### 11.6. Statystyki

| Wskaźnik | Definicja |
|---|---|
| Czas nauki | suma `active_ms` i `external_study`; przerwa dłuższa niż 60 s się nie liczy |
| Skuteczność | średni wynik, osobno dla każdej umiejętności |
| Słowa poznane, zapamiętane | karty z co najmniej jedną próbą; suma prawdopodobieństw z FSRS |
| Poziom gramatyki | `σ(θ_teraz)` dla każdego zagadnienia |
| Słuchanie, czytanie, mówienie | trend wyników z 30 dni i ostatni test okresowy |
| Najczęstsze błędy | `attempt_error` z 30 dni, z przyciskiem „Ćwicz to” |
| Seria | dni z co najmniej 5 minutami |
| Tydzień do tygodnia | minuty, skuteczność, nowe słowa |

## 12. Mowa i AI bez kosztów

### 12.1. Poziomy działania

| Poziom | Gdzie | Co daje | Bez niego |
|---|---|---|---|
| 0. Reguły | telefon i komputer | ocena ćwiczeń, dialogi z intencjami, plan | aplikacja nie działa |
| 1. LanguageTool | komputer | błędy w wolnych tekstach | tekst czeka w kolejce, samoocena według listy |
| 2. sherpa-onnx | komputer, po pomiarach telefon | tekst z mowy | nagranie i samoocena |
| 3. Ollama | komputer | swobodna rozmowa, dodatkowe wyjaśnienia | dialogi z intencjami |

Każdy poziom ma wspólny interfejs i wersję pustą (`NullProvider`). Aplikacja sprawdza dostępność przy starcie i ukrywa to, czego nie ma.

### 12.2. Ocena mówienia

| Poziom | Metoda | Co wolno napisać użytkownikowi |
|---|---|---|
| Zrozumiałość | rozpoznany tekst porównany z oczekiwanym, słowo po słowie | „Rozpoznano 8 z 9 słów” |
| Trudne pary | słowa różniące się jednym dźwiękiem (Kirche–Kirsche, schon–schön) | „Rozpoznano: schon. Spróbuj dłuższego, zaokrąglonego ö” |
| Rytm i tempo | długość i pauzy względem wzoru | „Mówisz ok. 30% wolniej niż wzór” |
| Dźwięki (eksperyment, 1.x) | dopasowanie do modelu fonemów, miara GOP | „Warto powtórzyć: ch w ich”, bez oceny punktowej |

**Ograniczenia, które widzi użytkownik:** model rozpoznający poprawia niewyraźną mowę na podstawie kontekstu, więc może „zrozumieć” zły dźwięk. Myli się też przy szumie i cichym mikrofonie. Automatyczne wykrywanie błędów wymowy nadal jest w badaniach uznawane za zawodne. Dlatego nie pokazujemy procentu „poprawności wymowy”, a wynik mówienia nie blokuje postępu.

### 12.3. Modele

- **Rozpoznawanie, komputer:** Parakeet TDT 0.6B v3 w wersji int8 (25 języków, w tym niemiecki). Licencję sprawdź na stronie modelu przed pobraniem.
- **Rozpoznawanie, telefon:** w etapie 9 zmierz Whisper base i small w sherpa-onnx. Warunek włączenia: zdanie 5-sekundowe rozpoznane w najwyżej 4 s. W przeciwnym razie nagranie trafia do huba.
- **Synteza:** Piper, tylko w `tools/tts_build`. Format MP3 mono 40 kb/s. Szacunek dla A1–B2 (5000 słów i 5000 zdań): ok. 120 MB, dlatego nagrania są w paczkach na poziom.
- **LLM:** `qwen3.5:4b` (3,3 GB) przy karcie z 8 GB, `gemma4:12b` (ok. 8 GB) przy 16 GB. Aplikacja wybiera model według wolnej pamięci i pozwala go zmienić.

### 12.4. Zasady dla modelu językowego

- Odpowiedź musi pasować do schematu JSON. Po dwóch nieudanych próbach aplikacja wraca do reguł.
- Model nie zmienia `θ` ani kart. Znaleziony przez niego błąd liczy się dopiero, gdy potwierdzi go LanguageTool, reguła albo Michał.
- Wygenerowane ćwiczenie trafia do użytku tylko wtedy, gdy słowa są w `lexeme`, odmiana zgadza się z `lexeme_form`, a LanguageTool nie zgłasza błędów.
- Przed włączeniem funkcji: test na 50 zdaniach z błędami i 20 poprawnych. Próg: co najmniej 85% właściwych poprawek i najwyżej 2 fałszywe alarmy. Model poniżej progu nie jest dostępny do korekty, najwyżej do rozmowy.

## 13. Treść i licencje

| Źródło | Użycie | Licencja | Obowiązek |
|---|---|---|---|
| Lekcje własne (`tresc_A1.json` i nowe) | podstawa kursu | CC BY-SA 4.0 (nasza) | brak |
| `german-nouns` (ok. 100 tys. rzeczowników z Wikisłownika) | rodzaj, liczba mnoga, przypadki | CC BY-SA 4.0 | podać źródło, udostępnić treść na tej samej licencji |
| Tatoeba | zdania z tłumaczeniami | CC BY 2.0 FR, część CC0 | podać źródło i autora; zdania zawierają błędy, więc każde przechodzi przegląd |
| Leipzig Corpora | częstość słów | CC BY 4.0 | podać źródło |
| Głosy Piper: Thorsten, Kerstin | nagrania | CC0 | brak |
| Deutsche Welle, Goethe-Institut | tylko odnośniki | zastrzeżone | niczego nie kopiować, także list słów Goethe |

Dane na licencji BY-SA leżą w paczkach treści, osobno od kodu MIT. `content/ATTRIBUTION.md` i ekran „O aplikacji” generują się z tabeli `source`.

**Linia produkcyjna:** YAML → walidator → `content.db` → nagrania → paczka w Releases. Walidator sprawdza rodzaj i liczbę mnogą z `german-nouns`, czy każde ćwiczenie ma dokładnie jedną poprawną odpowiedź, czy przykład zawiera dane słowo, stałość identyfikatorów i komplet licencji. Treść pisaną przez Claude Code oznaczaj `review: pending`. Do użytku trafia po przejściu walidatora, LanguageTool i przeglądzie Michała lub osoby znającej niemiecki.

**Zakres paczek** (cel, nie obietnica): A1 650 słów, A2 kolejne 650, B1 1100, B2 1600, finanse 500, do tego zagadnienia z tabeli 7.2 na danym poziomie.

## 14. Jakość i automatyzacja

### 14.1. Testy

| Rodzaj | Co sprawdza |
|---|---|
| Jednostkowe | ocena odpowiedzi, generatory, FSRS, Elo, plan. Pokrycie `core` ≥ 90% |
| Własności (Hypothesis) | dowolna kolejność wymiany między 3 urządzeniami daje ten sam stan; powtórna wymiana nic nie zmienia; żadna odpowiedź nie ginie |
| Wzorcowe | 300 odpowiedzi z oczekiwanym wynikiem i typem błędu |
| Integracyjne | migracja z każdej wydanej wersji, transakcje, hub z prawdziwym klientem HTTPS |
| Interfejs | `flet test` dla ścieżek: lekcja, powtórka, parowanie |
| Wydajność | start poniżej 4 s na telefonie, sesja z 5000 kart poniżej 300 ms, odtworzenie 50 tys. odpowiedzi poniżej 5 s na komputerze |

### 14.2. Standardy

`ruff`, `mypy --strict` dla `packages/`, dane wejściowe huba sprawdza pydantic, w `core` klasy `dataclass` z walidacją. Błędy domenowe mają własne typy i polski komunikat z propozycją, co zrobić. Dziennik: `logging` w JSON, 5 plików po 1 MB, bez tokenów i treści tekstów. Konfiguracja: jeden typowany obiekt z domyślnych wartości, pliku i zmiennych środowiskowych. Migracje: numerowane pliki SQL w transakcji, z kopią zapasową przed pierwszą.

### 14.3. GitHub Actions

| Plik | Kiedy | Co robi |
|---|---|---|
| `ci.yml` | każdy push i PR | ruff, mypy, pytest na Ubuntu i Windows |
| `content.yml` | zmiana w `content/` | walidacja i próbne zbudowanie `content.db` |
| `build.yml` | tag `v*` | APK (Ubuntu), instalator Inno Setup (Windows), sumy SHA-256, wydanie w Releases |

Klucz podpisu APK jest w GitHub Secrets **i** w kopii offline. Jego utrata uniemożliwia aktualizację bez odinstalowania aplikacji. Actions nigdy nie widzi `user.db`.

### 14.4. Instalacja na Androidzie

Weryfikacja deweloperów wchodzi w świecie stopniowo od stycznia 2027. Trzy darmowe drogi:

1. **ADB przez USB (domyślna).** Skrypt `tools/install_android.ps1` pobiera APK, sprawdza sumę i uruchamia `adb install -r`. Nie wymaga rejestracji.
2. **Tryb zaawansowany w telefonie.** Jednorazowe włączenie z 24-godzinnym oczekiwaniem, potem zwykła instalacja pliku.
3. **Konto z ograniczoną dystrybucją** dla hobbystów: bez opłaty i dokumentu tożsamości, do 50 urządzeń. Wymaga profilu płatności Google z nazwiskiem i adresem, więc nie jest domyślną drogą.

## 15. Plan nauki

Przykładowy tydzień na 3 h 30 min. Aplikacja układa go sama i przesuwa opuszczone sesje, zamiast je kumulować.

| Dzień | Czas | Zawartość |
|---|---:|---|
| Poniedziałek | 25 min | powtórki 10, gramatyka 15 |
| Wtorek | 25 min | powtórki 10, słuchanie 15 |
| Środa | 25 min | powtórki 10, rozmowa 15 |
| Czwartek | 25 min | powtórki 10, słabe punkty 15 |
| Piątek | 20 min | powtórki 10, mówienie na głos 10 |
| Sobota | 50 min | nowa lekcja 30, czytanie 10, pisanie 10 |
| Niedziela | 40 min | sprawdzian pamięci 5, finanse lub podróże 20, podsumowanie 15 |

Podział na umiejętności: słownictwo 30%, gramatyka 20%, słuchanie 17%, mówienie i rozmowy 15%, czytanie i pisanie 18%. Podsumowanie tygodnia pokazuje trzy rzeczy: co się poprawiło, co osłabło i jedną zmianę planu.

Przy tym tempie, licząc 150 h na poziom, A1 wypada jesienią 2027, A2 latem 2028, B1 w połowie 2029, a B2 wiosną 2030. Przy 6 h tygodniowo B2 jest realne pod koniec 2028.

## 16. Etapy implementacji

Godziny to szacunek czasu Michała na prowadzenie Claude Code, czytanie kodu i testy. Nie obejmują tworzenia treści.

### Etap 1. Fundamenty i próby techniczne (10–15 h)

- **Cel:** potwierdzić na prawdziwym telefonie, że wybrany stos działa, zanim powstanie reszta.
- **Zakres:** repozytorium, CI, pusta aplikacja z ekranem diagnostycznym.
- **Zadania:** obszar roboczy uv, ruff, mypy, pytest; `flet build apk` i `windows` lokalnie oraz w Actions; ekran z dziesięcioma próbami: (1) uruchomienie APK, (2) zapis do bazy, który przetrwa aktualizację, (3) wersja SQLite i FTS5, (4) odtworzenie MP3, (5) nagranie WAV 16 kHz, (6) połączenie HTTPS z komputerem i sprawdzenie odcisku certyfikatu, (7) wykrycie komputera przez mDNS, (8) import `sherpa_onnx`, (9) wpisywanie ä ö ü ß, (10) czas startu i rozmiar APK.
- **Pliki:** `pyproject.toml`, `apps/client/main.py`, `apps/client/screens/diagnostics.py`, `.github/workflows/ci.yml`, `build.yml`, `tools/install_android.ps1`, `docs/spike.md`.
- **Biblioteki:** flet, flet-audio, flet-audio-recorder, uv, ruff, mypy, pytest.
- **Zależności:** brak.
- **Ukończone, gdy:** próby 1, 2, 4, 6 i 9 przechodzą na telefonie, a `docs/spike.md` zawiera wyniki wszystkich dziesięciu i decyzję o Flet.
- **Testy:** CI na obu systemach, test startu aplikacji.

### Etap 2. Baza i rdzeń (10–15 h)

- **Cel:** trwały zapis faktów i odbudowa stanów.
- **Zakres:** oba schematy, migracje, repozytoria, dziennik zmian, HLC, kopie zapasowe.
- **Zadania:** migrator SQL; repozytoria; `SubmitAnswer` w jednej transakcji; odtwarzanie stanów z odpowiedzi; budowanie `content.db` z YAML.
- **Pliki:** `packages/storage/migrations/0001_init.sql`, `repositories.py`, `backup.py`, `packages/core/domain/*`, `packages/sync/hlc.py`, `tools/content_build/`.
- **Biblioteki:** sqlite3, fsrs, hypothesis.
- **Zależności:** etap 1.
- **Ukończone, gdy:** po skasowaniu tabel pochodnych aplikacja odbudowuje je identycznie, a przerwany zapis nie zostawia śladu.
- **Testy:** migracje, transakcje, własność „odtworzenie = zapis na bieżąco”.

### Etap 3. Interfejs (10–15 h)

- **Cel:** szkielet, po którym wygodnie się poruszać na obu urządzeniach.
- **Zakres:** nawigacja, motyw, ekrany Dziś, Moduły, Profil, Ustawienia z prawdziwymi danymi.
- **Zadania:** układ od 360 do 1920 px, komponenty (karta, pasek, pole odpowiedzi, klawisze niemieckie), skróty klawiaturowe, stany puste i błędów.
- **Pliki:** `apps/client/theme.py`, `router.py`, `components/*`, `screens/today.py`, `modules.py`, `profile.py`, `settings.py`.
- **Biblioteki:** flet, flet-charts.
- **Zależności:** etap 2.
- **Ukończone, gdy:** wszystko da się obsłużyć kciukiem na telefonie i samą klawiaturą na komputerze, a niegotowe moduły są niewidoczne.
- **Testy:** `flet test` nawigacji, zrzuty ekranu w obu motywach.

### Etap 4. Słownictwo i powtórki: MVP (15–25 h)

- **Cel:** od tego momentu uczysz się w aplikacji codziennie.
- **Zakres:** lekcje A1, karty w obie strony, rodzajniki, liczba mnoga, FSRS, nagrania, własne słowa, CSV, sprawdzian pamięci.
- **Zadania:** import `tresc_A1.json`; import postępu ze strony (przycisk „Kopiuj wszystkie dane” daje JSON, w którym `cards[lekcja].c[hasło]` ma pola `s`, `d`, `l`, `n`, `x`: stabilność, trudność, data, próby, pomyłki); ocena odpowiedzi; nagrania z Pipera.
- **Pliki:** `core/srs/*`, `core/grading/lexeme.py`, `screens/lesson.py`, `flashcards.py`, `words.py`, `tools/tts_build/`, `content/a1/*`.
- **Biblioteki:** fsrs, flet-audio, piper-tts (tylko narzędzie).
- **Zależności:** etapy 2 i 3.
- **Ukończone, gdy:** Michał używa aplikacji 7 dni z rzędu zamiast strony i nie traci żadnej odpowiedzi.
- **Testy:** 100 odpowiedzi wzorcowych, zgodność z biblioteką `fsrs`, import postępu na przykładowym pliku.

### Etap 5. Synchronizacja (15–25 h)

- **Cel:** ten sam postęp na telefonie i komputerze.
- **Zakres:** hub, parowanie, wymiana zmian, plik z paczką, ekran synchronizacji.
- **Zadania:** protokół z sekcji 10, scalanie i odtwarzanie, przypięcie certyfikatu, mDNS z ręcznym adresem jako zapasem, reguła zapory.
- **Pliki:** `packages/sync/*`, `apps/hub/api/sync.py`, `pairing.py`, `tls.py`, `screens/sync.py`.
- **Biblioteki:** fastapi, uvicorn, pydantic, zeroconf, cryptography.
- **Zależności:** etapy 2 i 4.
- **Ukończone, gdy:** działa przykład z 20 ćwiczeniami na komputerze i 10 offline na telefonie, a przerwanie Wi-Fi w połowie wymiany niczego nie psuje.
- **Testy:** własności dla 3 urządzeń, zegar przesunięty o ±24 h, przerwane połączenie, zły token i certyfikat, różne wersje schematu.

### Etap 6. Gramatyka (30–45 h)

- **Cel:** pełny moduł gramatyki A1–A2 z nieskończoną liczbą ćwiczeń.
- **Zakres:** 13 pierwszych zagadnień z tabeli 7.2, generatory, typy błędów, test zagadnienia.
- **Zadania:** tabele odmian z `german-nouns`, własna tabela 150 najważniejszych czasowników; generatory; wyrównanie odpowiedzi i nazwanie błędu; wyjaśnienia po polsku.
- **Pliki:** `core/generators/*`, `core/grading/align.py`, `error_types.py`, `content/grammar/*.yaml`, `screens/grammar.py`, `exercise.py`.
- **Biblioteki:** german-nouns (tylko przy budowaniu treści), hypothesis.
- **Zależności:** etap 4.
- **Ukończone, gdy:** każde zagadnienie ma osiem wymaganych elementów, a 1000 wylosowanych zadań z każdego generatora ma dokładnie jedną poprawną odpowiedź.
- **Testy:** własności generatorów, 200 odpowiedzi wzorcowych z typami błędów, LanguageTool na próbce wygenerowanych zdań.

### Etap 7. Dobór ćwiczeń, statystyki i testy (20–30 h)

- **Cel:** aplikacja sama wie, co dalej.
- **Zakres:** model Elo, plan dnia i tygodnia, trening z ostatnich wyników, test początkowy i okresowy, panel statystyk, podsumowanie tygodnia.
- **Zadania:** wzory z sekcji 11, pula `test_only`, wykresy, wyjaśnienie „dlaczego to ćwiczenie”.
- **Pliki:** `core/mastery/*`, `planner/*`, `placement/*`, `stats/*`, `screens/stats.py`, `plan.py`, `placement.py`.
- **Biblioteki:** flet-charts.
- **Zależności:** etap 6.
- **Ukończone, gdy:** symulacja z sekcji 11.4 mieści się w progach, a test początkowy dla osoby od zera kończy się poniżej 5 minut.
- **Testy:** symulacja jako test, powtarzalność przy tym samym ziarnie, zapytania SQL na danych wzorcowych.

### Etap 8. Pozostałe moduły (40–60 h)

- **Cel:** wszystkie umiejętności w codziennym planie.
- **Zakres:** słuchanie, czytanie, pisanie, 25 scenariuszy rozmów, finanse. Każdy moduł wydawany osobno.
- **Zadania:** odtwarzacz z tempem i powtarzaniem zdania; silnik dialogów; generatory `variance_comment` i `invoice_email`; kolejka tekstów do sprawdzenia; LanguageTool na komputerze.
- **Pliki:** `core/dialog/*`, `core/generators/finance.py`, `screens/listening.py`, `reading.py`, `writing.py`, `dialog.py`, `hub/ai/languagetool.py`, `content/dialogs/*`, `content/finance/*`.
- **Biblioteki:** LanguageTool (osobny proces), httpx.
- **Zależności:** etapy 5 i 7.
- **Ukończone, gdy:** każdy scenariusz da się przejść wolnym tekstem bez AI i bez internetu.
- **Testy:** po 20 wypowiedzi na scenariusz, przejście każdej ścieżki grafu, brak LanguageTool.

### Etap 9. Mowa, AI i powiadomienia (25–40 h)

- **Cel:** mówienie i swobodna rozmowa jako dodatek.
- **Zakres:** rozpoznawanie mowy, zrozumiałość, trudne pary, Ollama, przypomnienia.
- **Zadania:** pomiary na telefonie; `/v1/transcribe`; test jakości modeli z sekcji 12.4; powiadomienia przez `flet-android-notifications` (pakiet społeczności, sprawdzić zgodność z Flet 1.x).
- **Pliki:** `hub/asr.py`, `hub/ai/ollama.py`, `core/grading/speech.py`, `screens/speaking.py`, `tests/golden/llm_eval.jsonl`.
- **Biblioteki:** sherpa-onnx, flet-audio-recorder, Ollama.
- **Zależności:** etap 8.
- **Ukończone, gdy:** aplikacja działa tak samo po odinstalowaniu Ollamy i Javy, a wyniki modeli są zapisane w dokumentacji.
- **Testy:** brak usługi, przekroczony czas, błędny JSON, cisza i szum w nagraniu.

### Etap 10. Wersja 1.0 (15–25 h)

- **Cel:** wydanie, które można pokazać rekruterowi.
- **Zakres:** optymalizacja, instalator, dokumentacja, materiały na GitHub.
- **Zadania:** pomiary z sekcji 14.1, sprawdzanie aktualizacji, przegląd bezpieczeństwa huba, przywracanie z kopii, README, film.
- **Pliki:** `README.md`, `docs/architecture.md`, `docs/privacy.md`, `installer.iss`, `CHANGELOG.md`.
- **Biblioteki:** Inno Setup.
- **Zależności:** wszystkie.
- **Ukończone, gdy:** instalacja na czystym komputerze i telefonie według README trwa poniżej 15 minut.
- **Testy:** pełna regresja, aktualizacja z każdej wcześniejszej wersji, przywrócenie danych.

### Harmonogram

| Kamień milowy | Etapy | Godziny | Przy 5 h tygodniowo |
|---|---|---:|---|
| Codzienna nauka w aplikacji | 1–4 | 45–70 | po 9–14 tygodniach |
| Telefon i komputer razem | 5 | 60–95 | po 12–19 tygodniach |
| Gramatyka i inteligentny plan | 6–7 | 110–170 | po 22–34 tygodniach |
| Wersja 1.0 | 8–10 | 190–295 | po 38–59 tygodniach |

Godziny są narastające. Liczba 5 h tygodniowo to założenie, bo Michał nie podał swojej.

**Po wersji 1.0:** treść B1, potem B2, dopasowanie parametrów FSRS, eksperyment z oceną dźwięków, C1, ewentualnie drugi język.

## 17. Ryzyka

| Ryzyko | Skutek | Działanie |
|---|---|---|
| Projekt zjada czas nauki | brak postępu w niemieckim | nauka ma pierwszeństwo: w tygodniu bez 3 h nauki nie programujemy |
| Tworzenie treści trwa dłużej niż kod | puste moduły | generatory, publikacja poziomami, moduł pojawia się dopiero z treścią |
| Błędy w treści tworzonej przez AI | nauka złych form | walidator, LanguageTool, przegląd, przycisk „Zgłoś błąd” zapisujący identyfikator i ziarno |
| Flet zmieni API lub straci opiekę | koszt przepisania | przypięte wersje, interfejs oddzielony od rdzenia, plan awaryjny z Flutterem |
| Zmiana zasad instalacji na Androidzie | trudniejsze aktualizacje | ADB jako droga domyślna, konto z ograniczoną dystrybucją jako zapas |
| Utrata danych | utrata motywacji | fakty tylko dopisywane, kopie dzienne, drugie urządzenie jako kopia, test przywracania |
| Zapora lub router blokuje połączenie | brak synchronizacji | ekran diagnostyczny, ręczny adres, plik z paczką |
| Mały model uczy błędnie | złe nawyki | próg jakości, oznaczenie „podpowiedź AI”, brak wpływu na postęp |
| Zbyt duży zakres | niedokończony projekt | każdy etap kończy się działającą wersją; po etapie 4 można przerwać i nadal korzystać |

## 18. Dodatkowe funkcje

| Funkcja | Wartość | Trudność | Koszt | Decyzja |
|---|---|---|---:|---|
| Tryb offline | bardzo duża | mała, bo wynika z architektury | 0 PLN | MVP |
| Własne zestawy, import i eksport | duża | mała | 0 PLN | MVP |
| Testy poziomujące | duża | średnia | 0 PLN | etap 7 |
| Wyszukiwarka słów i gramatyki | duża | mała | 0 PLN | etap 6 |
| Przypomnienia | średnia | średnia, pakiet społeczności | 0 PLN | etap 9 |
| AI do dialogów i wyjaśnień | średnia | duża | 0 PLN | etap 9, dodatek |
| Zewnętrzne źródła audio | duża od A2 | mała (odnośnik i wpis czasu) | 0 PLN | etap 8 |
| Własne lekcje | średnia | średnia | 0 PLN | 1.x, ten sam format YAML |
| Cele i osiągnięcia | mała | mała | 0 PLN | tylko cele tygodniowe i seria, bez punktów |

## 19. (sekcja pominięta)

Prywatne notatki, których nie publikujemy. Wymagania dotyczące README są w `docs/PROGRESS.md`, etap 10.

## 20. Treść pliku CLAUDE.md

Trzymaj ten plik poniżej 200 linii. Nie importuj w nim całej specyfikacji przez `@`, bo ładowałaby się w każdej sesji.

```markdown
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
```

## 21. Do ustalenia przed etapem 1

1. **Kolejność celów.** Przyjęto: najpierw działająca nauka (etapy 1–4), wszystko w Pythonie, najlepsza możliwa mowa na telefonie dopiero w etapie 9. Czy to właściwa kolejność?
2. **Czas na programowanie.** Ile godzin tygodniowo? Harmonogram zakłada 5.
3. **Sprzęt.** Ile pamięci ma karta graficzna, jaki to telefon i jaka wersja Androida?
4. **Repozytorium.** Czy może być publiczne od początku? Jeśli nie, trzeba pilnować limitu Actions.
5. **VectorMind.** Czy Claude Code może zajrzeć do tego repozytorium, żeby przejąć sprawdzone rozwiązania?
6. **Przegląd treści.** Czy jest ktoś znający niemiecki, kto obejrzy lekcje? Jeśli nie, zostają walidator i LanguageTool.

## 22. Źródła (stan na 28.12.2026)

- Flet 1.0: https://flet.dev/blog/flet-1-0/, biblioteki na Androida: https://pypi.flet.dev/
- GitHub Actions, limity: https://docs.github.com/en/billing/concepts/product-billing/github-actions
- Android, weryfikacja: https://developer.android.com/developer-verification/guides/limited-distribution oraz https://www.heise.de/en/news/Starting-January-2027-Google-expands-Android-developer-verification-worldwide-11534186.html
- Android 17, sieć lokalna: https://developer.android.com/privacy-and-security/local-network-permission
- FSRS: https://github.com/open-spaced-repetition/py-fsrs
- sherpa-onnx: https://github.com/k2-fsa/sherpa-onnx
- Piper: https://github.com/OHF-Voice/piper1-gpl, głosy Thorsten: https://www.thorsten-voice.de
- LanguageTool, własny serwer: https://dev.languagetool.org/http-server
- Rzeczowniki: https://github.com/gambolputty/german-nouns, zdania: https://tatoeba.org/downloads
- Ocena wymowy, ograniczenia: https://arxiv.org/abs/2507.16838
- Claude Code, CLAUDE.md: https://code.claude.com/docs/en/memory
- Skala godzin Goethe-Institut: https://www.goethe.de/ins/ba/de/m/spr/prf/ogf.html
