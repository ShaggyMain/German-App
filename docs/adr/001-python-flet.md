# ADR 001: Python 3.13 i Flet 1.2 na Androida i Windows

- Status: przyjęta 28.12.2026, potwierdzona próbami na telefonie 29.12.2026
- Źródło: `docs/SPEC.md`, sekcje 2, 5 i 16; wyniki prób w `docs/spike.md`

## Problem

Aplikacja ma działać na telefonie z Androidem i na komputerze z Windows. Michał czyta kod w Pythonie, więc logika i interfejs powinny powstać w jednym języku.

## Decyzja

Cały kod piszemy w Pythonie 3.13, a interfejs budujemy we Flet 1.2. Wersje bibliotek przypina `uv.lock`. `packages/core` nie importuje Flet.

## Odrzucone możliwości

- Kivy 2.3: interfejs trzeba budować od zera.
- BeeWare (Toga 0.6): wersja beta, mało kontrolek.
- Flutter z Pythonem: logika w Dart. Zostaje jako plan awaryjny.
- React Native i Electron: dwa projekty, bez Pythona w aplikacji.

## Skutki

- Jedna logika i jeden interfejs na obie platformy.
- Flet 1.x jest młody: poradniki dla wersji 0.x nie działają, a start na telefonie jest wolniejszy niż w Kotlinie.
- Powiadomienia mają w wersji 1.2.2 oficjalne rozszerzenie `flet-notifications`. Specyfikacja zakładała pakiet społeczności, wybór zapada w etapie 9.
- Etap 1 sprawdził tę decyzję na prawdziwym telefonie. Wszystkie pięć obowiązkowych prób przeszło, więc Flet zostaje, a plan awaryjny nie jest potrzebny.
- Interfejs jest tylko w `apps/client`. Gdyby Flet kiedyś przestał wystarczać, `packages/core` i `packages/storage` zostają bez zmian.
