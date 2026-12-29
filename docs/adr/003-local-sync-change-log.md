# ADR 003: Synchronizacja przez dziennik zmian, bez chmury

- Status: przyjęta 28.12.2026
- Źródło: `docs/SPEC.md`, sekcje 2 i 10

## Problem

Telefon i komputer mają mieć ten sam postęp i działać offline, bez opłat, limitów i wysyłania danych poza dom.

## Decyzja

Między urządzeniami podróżuje tylko tabela `change_log`. Komputer jest hubem (FastAPI) w domowej sieci Wi-Fi. Drogą zapasową jest plik z paczką zmian w tym samym formacie. Wektor wersji mówi, czego brakuje drugiej stronie.

- Odpowiedzi, sesje i testy: suma zbiorów, klucz `(device_id, seq)`.
- Własne słowa, ustawienia i teksty: wygrywa nowszy znacznik HLC.
- Powtórki i poziomy: nie są przesyłane, każde urządzenie odtwarza je z odpowiedzi.

## Odrzucone możliwości

- Darmowa baza w chmurze: limity i zasady mogą się zmienić, wymaga konta.
- Repozytorium GitHub jako magazyn: token w aplikacji, konflikty, prywatne dane w historii.
- GitHub Actions: służy do zadań, a nie do przechowywania danych.
- Syncthing na plikach SQLite: kopiowanie otwartej bazy grozi jej uszkodzeniem.

## Skutki

- Wymiana trwa sekundy, ale tylko gdy aplikacja na komputerze jest włączona i oba urządzenia są w tej samej sieci.
- Potrzebne są: parowanie kodem, HTTPS z przypiętym certyfikatem i reguła zapory dla profilu prywatnego.
- Ta sama zmiana wysłana dwa razy niczego nie psuje, więc przerwaną wymianę można po prostu powtórzyć.
