# ADR 006: AI i LanguageTool tylko na komputerze, jako dodatek

- Status: przyjęta 28.12.2026
- Źródło: `docs/SPEC.md`, sekcje 2, 12.1 i 12.4

## Problem

Modele językowe i LanguageTool obciążałyby telefon, a mały model potrafi uczyć błędnych form.

## Decyzja

Ollama i LanguageTool działają tylko na komputerze. Każdy poziom ma wspólny interfejs i wersję pustą (`NullProvider`). Aplikacja sprawdza dostępność przy starcie i ukrywa to, czego nie ma.

## Skutki

- Bez Ollamy, Javy i internetu aplikacja działa dalej: ćwiczenia ocenia kod, rozmowy prowadzą scenariusze z intencjami, a teksty czekają w kolejce.
- Model nie zmienia `θ` ani kart. Znaleziony przez niego błąd liczy się dopiero, gdy potwierdzi go LanguageTool, reguła albo Michał.
- Model poprawia teksty dopiero po teście na 50 zdaniach z błędami i 20 poprawnych: co najmniej 85% właściwych poprawek i najwyżej 2 fałszywe alarmy.
