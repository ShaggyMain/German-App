# Próby techniczne etapu 1

Dziesięć prób sprawdza na prawdziwym telefonie, czy Flet wystarczy, zanim powstanie reszta aplikacji. Pogrubione są obowiązkowe.

## Wyniki

**Flet zostaje (29.12.2026).** Na telefonie przeszły wszystkie obowiązkowe próby, więc ADR 001 jest potwierdzony i może zacząć się etap 2.

| Próba | Telefon | Windows |
|---|---|---|
| **1. Uruchomienie aplikacji** | zaliczona | zaliczona |
| **2. Baza po aktualizacji** | zaliczona | czeka na nowszą kompilację |
| 3. SQLite | zaliczona, wersja 3.53.4 | zaliczona, wersja 3.50.4 |
| **4. Odtwarzanie MP3** | zaliczona | zaliczona |
| 5. Nagrywanie | zaliczona, 3,0 s | zaliczona, 2,9 s |
| **6. Połączenie z komputerem** | zaliczona, TLS 1.3 | zaliczona, TLS 1.3 |
| 7. Wykrywanie komputera | niezaliczona, brak odpowiedzi | zaliczona, 0,1 s |
| 8. Biblioteka mowy | zaliczona, 0,1 s | zaliczona, 0,0 s |
| **9. Litery ä ö ü ß** | zaliczona | niezaliczona, wpisano ẞ zamiast ß |
| 10. Czas startu i rozmiar | zaliczona, 1,1 s i 85,9 MB | zaliczona, 1,3 s |

Telefon: Samsung SM-S921B, Android 17, kompilacja 2, a w próbie 2 aktualizacja do kompilacji 3. Komputer: Windows 11 26H2, kompilacja 3. Na obu Python 3.13.18 i Flet 1.2.2.

### Co z tego wynika

- **Próba 7, ważne w etapie 5:** telefon połączył się z komputerem po wpisaniu adresu, ale sam go nie znalazł. Taki sam obraz daje w symulacji sieci router albo zapora Windows, które gubią pytania mDNS. Teraz próba szuka trzema sposobami, a gdy żaden nie działa, mówi, co blokuje pytania. Synchronizacja nie może polegać na wykrywaniu, więc wpisanie adresu musi być równie wygodne.
- **Próba 9, ważne w etapie 4:** na komputerze wpisano wielkie ẞ zamiast ß. Trzeba ustalić, czy ocena odpowiedzi ma to traktować jak błąd.

### Co sprawdza GitHub

- **Każda zmiana (`ci.yml`):** testy na Ubuntu i Windows oraz start prawdziwej aplikacji na Windows razem z próbami automatycznymi, literami niemieckimi i połączeniem z serwerem prób.
- **Każde budowanie (`build.yml`):** podpis APK oraz instalator na Windows: instalacja, aktualizacja przy otwartej aplikacji, usunięcie i zachowanie danych.

## Jak powtórzyć próby

Na nowym telefonie albo po zmianie wersji Fleta. Aplikację zainstaluj według [README](../README.md#instalacja).

### 1. Serwer prób na komputerze

Próby 6 i 7 potrzebują programu działającego na komputerze. Za pierwszym razem w PowerShell:

```powershell
winget install --id Git.Git -e
winget install --id astral-sh.uv -e
```

Potem w nowym oknie PowerShell. Pierwsze polecenie jest ważne, bo w folderze systemowym Windows nie pozwoli zapisać plików:

```powershell
cd $HOME
git clone https://github.com/ShaggyMain/German-App.git
cd German-App
uv sync
```

Za każdym razem w folderze `German-App`:

```powershell
uv run python tools/probe_server.py
```

Program pokaże adres i odcisk. Jeśli Windows zapyta o zaporę, zezwól tylko w sieci prywatnej. Telefon musi być w tej samej sieci Wi-Fi, ale nie w sieci dla gości.

### 2. Próby w aplikacji

| Próba | Co zrobić |
|---|---|
| 1, 3 i 10 | Działają same przy starcie |
| 2 | Zainstaluj nowszą wersję bez usuwania starej i otwórz aplikację |
| 4 | **Odtwórz dźwięk**. Powinny zagrać cztery dźwięki, każdy wyższy |
| 5 | **Nagraj głos**, zezwól na mikrofon i mów przez 3 sekundy |
| 6 | Wpisz adres z ekranu komputera, wybierz **Połącz** i porównaj odcisk |
| 7 | **Szukaj komputera**, najlepiej po próbie 6 |
| 8 | **Załaduj bibliotekę** |
| 9 | Wpisz `äöüß`. Na klawiaturze telefonu przytrzymaj a, o, u i s |

### 3. Raport

**Kopiuj raport** na górze ekranu, a potem wklej go do rozmowy z Claude. Raport zawiera model telefonu i wersje programów, bez nazwy komputera i adresów.

## Klucz podpisu

Android przyjmuje aktualizację tylko wtedy, gdy jest podpisana tym samym kluczem. Dlatego klucz powstaje raz, zanim pierwszy raz uruchomisz **Build** na GitHub. W folderze `German-App`, pobranym tak jak w punkcie „Serwer prób na komputerze”:

```powershell
uv run python tools/create_signing_key.py
```

Polecenie tworzy folder `Trasa-klucz` w Twoim folderze użytkownika. Ponowne uruchomienie nie zmienia istniejącego klucza.

1. Na GitHub otwórz **Settings → Secrets and variables → Actions** i przyciskiem **New repository secret** dodaj dwa wpisy. Każde polecenie kopiuje jedną wartość do schowka.

   `ANDROID_KEYSTORE_PASSWORD`:

   ```powershell
   (Get-Content $HOME\Trasa-klucz\github-secrets.txt)[1] | Set-Clipboard
   ```

   `ANDROID_KEYSTORE_BASE64`:

   ```powershell
   (Get-Content $HOME\Trasa-klucz\github-secrets.txt)[4] | Set-Clipboard
   ```

2. Skopiuj cały folder na pendrive albo do menedżera haseł. Bez klucza aktualizacja wymaga odinstalowania aplikacji, a to kasuje dane.

## Instalacja kablem

Zapas na wypadek, gdyby telefon nie pozwolił otworzyć pobranego pliku (ADR 010).

1. Na komputerze zainstaluj ADB i otwórz nowe okno PowerShell:

   ```powershell
   winget install --id Google.PlatformTools -e
   ```

2. W informacjach o telefonie stuknij siedem razy numer kompilacji. W opcjach programisty, które się pojawią, włącz **Debugowanie USB**. Na telefonie Xiaomi włącz też **Instaluj przez USB**, a na Samsungu wyłącz na czas instalacji Auto Blocker.
3. Połącz telefon kablem z komputerem i zezwól na debugowanie.
4. W folderze `German-App` uruchom skrypt. Pobierze najnowsze wydanie, sprawdzi sumę SHA-256 i zainstaluje aplikację. Dane zostają:

   ```powershell
   powershell -ExecutionPolicy Bypass -File tools\install_android.ps1
   ```

## Gdy coś nie działa

| Objaw | Rozwiązanie |
|---|---|
| Build kończy się błędem „Brakuje klucza podpisu” | Dodaj oba wpisy w GitHub Secrets (Klucz podpisu, punkt 1) i uruchom Build jeszcze raz |
| `git clone` kończy się błędem „Permission denied” | Wpisz `cd $HOME` i spróbuj ponownie |
| PowerShell nie zna polecenia `uv`, `git` albo `adb` | Zainstaluj program poleceniem `winget` z tej strony i otwórz nowe okno |
| „Komputer nie odpowiada” w próbie 6 | W ustawieniach Windows zmień profil domowego Wi-Fi na prywatny i sprawdź, czy telefon jest w tej samej sieci |
| Próba 7 nie widzi komputera, a próba 6 działa | Wynik mówi, co blokuje pytania. Połączenie działa po wpisaniu adresu |
| „Nie widać telefonu” przy instalacji kablem | Użyj kabla do przesyłania danych i sprawdź debugowanie USB |
| Aplikacja zamyka się przy próbie 8 | Próba jest niezaliczona. Otwórz aplikację ponownie, powtórz pozostałe próby i napisz o tym przy raporcie |
