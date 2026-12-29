# ADR 005: Nagrania MP3 generowane raz, na komputerze

- Status: przyjęta 28.12.2026
- Źródło: `docs/SPEC.md`, sekcje 2, 4, 7.3 i 12.3

## Problem

Słowa i zdania potrzebują wymowy, także na telefonie bez internetu.

## Decyzja

Nagrania tworzy Piper (głosy Thorsten i Kerstin, CC0) w `tools/tts_build`. Aplikacja dostaje gotowe pliki MP3 mono 40 kb/s, w paczkach na poziom.

## Odrzucone możliwości

- Silnik mowy na telefonie: dodatkowy składnik aplikacji, a wymowa nie byłaby zawsze taka sama.

## Skutki

- Szacunek dla A1–B2: ok. 120 MB nagrań.
- Piper jest na licencji GPL, więc służy tylko jako narzędzie do budowania i nie trafia do aplikacji.
- Głos żeński ma niższą jakość.
- Głos syntetyczny nie przyzwyczai do prawdziwej mowy, dlatego od A2 plan dnia kieruje też do nagrań Deutsche Welle.
- Do rozstrzygnięcia przed wersją 1.0: sekcja 7.1 przewiduje, że nagrania dla własnych słów tworzy hub, a sekcja 12.3 dopuszcza Pipera tylko w `tools/tts_build`. Ta funkcja będzie wymagała osobnego ADR.
