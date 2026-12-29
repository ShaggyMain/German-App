# Próby techniczne etapu 1

Dziesięć prób sprawdza na prawdziwym telefonie, czy Flet wystarczy, zanim powstanie reszta aplikacji. Pogrubione są obowiązkowe.

## Wyniki

**Stan na 29.12.2026:** aplikacja i narzędzia są gotowe. Prób na telefonie i na Windows jeszcze nie było.

| Próba | Telefon | Windows |
|---|---|---|
| **1. Uruchomienie aplikacji** | czeka | czeka |
| **2. Baza po aktualizacji** | czeka | czeka |
| 3. SQLite | czeka | czeka |
| **4. Odtwarzanie MP3** | czeka | czeka |
| 5. Nagrywanie | czeka | czeka |
| **6. Połączenie z komputerem** | czeka | czeka |
| 7. Wykrywanie komputera | czeka | czeka |
| 8. Biblioteka mowy | czeka | czeka |
| **9. Litery ä ö ü ß** | czeka | czeka |
| 10. Czas startu i rozmiar | czeka | czeka |

### Decyzja o Flet

Czeka na wyniki z telefonu. Jeśli próby 1, 2, 4, 6 i 9 przejdą, Flet zostaje i zaczyna się etap 2.

| Nie przeszła próba | Co dalej |
|---|---|
| 1, 2, 4, 6 lub 9 | Szukamy przyczyny i poprawki. Jeśli jej nie ma, zostaje plan awaryjny z ADR 001: Flutter z Pythonem |
| 5 | Etap 2 może ruszyć. Nagrywanie jest potrzebne dopiero w etapie 9 |
| 7 | Etap 2 może ruszyć. W etapie 5 zostaje ręczne wpisanie adresu |
| 8 | Etap 2 może ruszyć. Przed etapem 9 próbujemy Pythona 3.14 z `sherpa-onnx` 2.0.4 (ADR 009) |
| 10 | Mierzymy, co zajmuje czas przy starcie, i poprawiamy to w etapie 3 |

### Co sprawdzono bez telefonu

Komputer z Linuksem, 29.12.2026:

- **Budowanie APK:** działa tymi samymi krokami co w `build.yml`. Plik ma 85,9 MB, podpis własnym kluczem i `targetSdk` 36. Wszystkie 84 biblioteki natywne mają wyrównanie do 16 KB, którego wymagają nowsze telefony.
- **Aktualizacja (próba 2):** z dwóch kolejnych kompilacji na Linuksa nowsza odczytała zapis starszej.
- **Pozostałe próby:** 1, 3, 4, 6, 7, 8, 9 i 10 przechodzą. Próba 5 daje dobry format, ale z 3 sekund nagrania zapisała 1,1 s. Na telefonie trzeba sprawdzić długość.
- **Test startu:** `flet test` buduje aplikację i sprawdza próby automatyczne, litery niemieckie i połączenie z serwerem prób.
- **Wygląd:** okno 360 × 640 i pełny ekran, motyw jasny i ciemny.

Jeszcze niesprawdzone: telefon, Windows i oba workflow na GitHub.

## Przygotowanie, raz

### 1. Programy na komputerze

W PowerShell:

```powershell
winget install --id Git.Git -e
winget install --id astral-sh.uv -e
winget install --id Google.PlatformTools -e
```

Potem w nowym oknie terminala:

```powershell
git clone https://github.com/ShaggyMain/German-App.git
cd German-App
uv sync
```

`uv sync` pobiera Pythona 3.13 i biblioteki. Wszystkie dalsze polecenia uruchamiaj w folderze `German-App`.

### 2. Klucz podpisu

Android przyjmuje aktualizację tylko wtedy, gdy jest podpisana tym samym kluczem. Dlatego klucz powstaje raz, przed pierwszą instalacją.

```powershell
uv run python tools/create_signing_key.py
```

Polecenie tworzy folder `Trasa-klucz` w Twoim folderze użytkownika. Potem:

1. Na GitHub otwórz **Settings → Secrets and variables → Actions** i przyciskiem **New repository secret** dodaj dwa wpisy z pliku `github-secrets.txt`: `ANDROID_KEYSTORE_PASSWORD` i `ANDROID_KEYSTORE_BASE64`.
2. Skopiuj cały folder na pendrive albo do menedżera haseł. Bez klucza aktualizacja wymaga odinstalowania aplikacji, a to kasuje dane.

### 3. Telefon

1. Włącz opcje programisty: w informacjach o telefonie stuknij siedem razy numer kompilacji.
2. W opcjach programisty włącz **Debugowanie USB**. Na telefonie Xiaomi włącz też **Instaluj przez USB**, a na Samsungu wyłącz na czas instalacji Auto Blocker.
3. Połącz telefon kablem z komputerem i zezwól na debugowanie.

## Przebieg prób

### 1. Dwie kompilacje

Próba 2 wymaga aktualizacji, więc potrzebne są dwie kompilacje. Na GitHub otwórz **Actions → Build → Run workflow** i uruchom go dwa razy. Przycisk pojawia się, gdy kod jest już w gałęzi `main`. Gotowe pliki są na dole strony każdego uruchomienia, w części **Artifacts**, i znikają po 14 dniach. Ostatnia liczba w nazwie to numer kompilacji.

### 2. Starsza kompilacja na telefonie

Wpisz nazwę pliku z niższym numerem:

```powershell
powershell -ExecutionPolicy Bypass -File tools\install_android.ps1 -Apk $HOME\Downloads\trasa-0.1.0-1.apk
```

Otwórz aplikację. Próba 1 jest zaliczona, gdy widać ekran prób. Próba 2 zapisuje start i czeka na aktualizację.

### 3. Nowsza kompilacja, bez odinstalowania

```powershell
powershell -ExecutionPolicy Bypass -File tools\install_android.ps1 -Apk $HOME\Downloads\trasa-0.1.0-2.apk
```

Zamknij aplikację na liście ostatnich i otwórz ją ponownie. Próba 2 powinna być zaliczona, a próba 10 pokaże czas zimnego startu i rozmiar APK.

### 4. Serwer prób na komputerze

```powershell
uv run python tools/probe_server.py
```

Jeśli Windows zapyta o zaporę, zezwól tylko w sieci prywatnej. Telefon musi być w tej samej sieci Wi-Fi, ale nie w sieci dla gości.

### 5. Próby w aplikacji

| Próba | Co zrobić |
|---|---|
| 4 | **Odtwórz dźwięk**. Powinny zagrać cztery dźwięki, każdy wyższy |
| 5 | **Nagraj głos**, zezwól na mikrofon i mów przez 3 sekundy |
| 7 | **Szukaj komputera**. Adres sam wpisze się w próbie 6 |
| 6 | **Połącz** i porównaj odcisk z ekranem komputera |
| 8 | **Załaduj bibliotekę** |
| 9 | Wpisz `äöüß` na klawiaturze telefonu: przytrzymaj a, o, u i s |

Próby 1, 2, 3 i 10 działają same.

### 6. Raport

**Kopiuj raport** na górze ekranu, a potem wklej go do rozmowy z Claude. Raport zawiera model telefonu i wersje programów, bez nazwy komputera i adresów.

### 7. To samo na Windows

Rozpakuj ZIP starszej kompilacji i uruchom `trasa.exe`, a potem zrób to samo z nowszą. Plik nie ma płatnego podpisu, więc Windows ostrzeże: wybierz **Więcej informacji → Uruchom mimo to**.

Próby bez budowania, prosto z kodu:

```powershell
uv run flet run apps/client
```

Tak uruchomiona aplikacja podaje w raporcie wersję klienta Flet zamiast swojej, więc nie nadaje się do próby 2.

## Gdy coś nie działa

| Objaw | Rozwiązanie |
|---|---|
| Build kończy się błędem „Brakuje klucza podpisu” | Dodaj oba wpisy w GitHub Secrets (Przygotowanie, punkt 2) |
| „Nie widać telefonu” | Użyj kabla do przesyłania danych i sprawdź debugowanie USB |
| „Komputer nie odpowiada” w próbie 6 | W ustawieniach Windows zmień profil domowego Wi-Fi na prywatny i sprawdź, czy telefon jest w tej samej sieci |
| Próba 7 nie widzi komputera, a próba 6 działa | Router lub telefon blokuje mDNS. Wpisz adres ręcznie i zostaw wynik w raporcie |
| Aplikacja zamyka się przy próbie 8 | Próba jest niezaliczona. Otwórz aplikację ponownie, powtórz pozostałe próby i napisz o tym przy raporcie |
