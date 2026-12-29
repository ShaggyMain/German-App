# ADR 010: Instalacja prosto z GitHub Releases

- Status: przyjęta 29.12.2026 na prośbę Michała
- Źródło: odstępstwo od `docs/SPEC.md`, sekcje 14.3, 14.4 i 16 (etap 10); zasady Google sprawdzone 29.12.2026: [zapowiedź na 2027 rok](https://developer.android.com/blog/posts/android-developer-verification-2027), [pytania i odpowiedzi](https://developer.android.com/developer-verification/guides/faq)

## Problem

Specyfikacja zakłada instalację na telefonie kablem przez ADB, a instalator dla Windows dopiero w etapie 10. Próby pokazały, że to za dużo pracy przy każdej wersji: opcje programisty, kabel, PowerShell i rozpakowywanie ZIP. Aplikację trzeba po prostu pobrać i otworzyć.

## Decyzja

- Każde wydanie w GitHub Releases ma trzy pliki o stałych nazwach: `trasa.apk`, `trasa-setup.exe` i `SHA256SUMS.txt`. Dzięki temu linki w README zawsze prowadzą do najnowszej wersji.
- **Telefon:** plik APK pobiera się w przeglądarce i otwiera. ADB ze skryptem `tools/install_android.ps1` zostaje jako zapas.
- **Windows:** instalator Inno Setup powstaje już teraz. Instaluje aplikację dla bieżącego użytkownika w `%LOCALAPPDATA%\Programs\Trasa`, bez uprawnień administratora.
- **Wydanie** powstaje w Actions przyciskiem **Build → Run workflow** z zaznaczonym polem „Opublikuj wydanie do pobrania”. Tag `v*` ze specyfikacji działa tak samo.

## Odrzucone możliwości

- Pliki w samym repozytorium: każda wersja na zawsze powiększa historię, a GitHub nie przyjmuje plików ponad 100 MB.
- ZIP dla Windows: trzeba go rozpakować, nie robi skrótów i nie usuwa plików starej wersji.
- Konto Google z ograniczoną dystrybucją: darmowe, do 50 urządzeń, ale wymaga profilu z nazwiskiem i adresem. Można do niego wrócić, gdy ochrona opisana niżej okaże się uciążliwa.

## Skutki

- Od stycznia 2027 Google stopniowo rozszerza ochronę Androida na kolejne kraje. Daty dla Polski nie podał. Potem instalacja i aktualizacja z pliku będą wymagać jednorazowego włączenia trybu zaawansowanego w telefonie (z ponownym uruchomieniem i czekaniem 24 godziny) albo ADB.
- Windows ostrzega przy pierwszym uruchomieniu instalatora, bo plik nie ma płatnego podpisu.
- `AppId` w `apps/client/installer.iss` jest tak samo stały jak `bundle_id`. Po zmianie Windows pokazałby drugą Trasę obok starej. Pilnuje tego test.
- Aktualizacja sama zamyka uruchomioną Trasę. Aktualizacja i odinstalowanie nie ruszają danych w `%APPDATA%\ShaggyMain\Trasa`. Każde budowanie sprawdza to na Windows (`tests/installer`).
- Inno Setup jest darmowy i jest już na maszynach GitHub Actions, więc koszt nadal wynosi 0 PLN.
