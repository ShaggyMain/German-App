# ADR 008: Synchronizacja w etapie 5, a nie 8

- Status: przyjęta 28.12.2026
- Źródło: `docs/SPEC.md`, sekcje 2 i 16

## Problem

Synchronizacja dopisana na końcu wymusiłaby przebudowę bazy.

## Decyzja

Dziennik zmian i znaczniki HLC powstają już w etapie 2, razem z bazą. Wymianę między urządzeniami budujemy w etapie 5, zaraz po MVP.

## Odrzucone możliwości

- Synchronizacja w etapie 8: moduły powstałe wcześniej trzeba by przerabiać.

## Skutki

- Od etapu 2 każda odpowiedź trafia do `change_log` w tej samej transakcji co reszta zapisu.
- Moduły z etapów 6–9 od początku zapisują dane, które da się wymieniać.
- Gramatyka i dobór ćwiczeń zaczynają się dopiero po etapie 5.
