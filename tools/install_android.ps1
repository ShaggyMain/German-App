<#
.SYNOPSIS
Instaluje aplikację Trasa na telefonie podłączonym kablem USB. Dane w aplikacji zostają.

.DESCRIPTION
Bez parametrów pobiera najnowsze wydanie z GitHub, sprawdza sumę SHA-256 i uruchamia
"adb install -r". Z parametrem -Apk instaluje plik z dysku.

.EXAMPLE
powershell -ExecutionPolicy Bypass -File tools\install_android.ps1

.EXAMPLE
powershell -ExecutionPolicy Bypass -File tools\install_android.ps1 -Apk trasa-0.1.0.apk
#>
[CmdletBinding()]
param(
    # Plik APK z dysku zamiast wydania z GitHub.
    [string] $Apk,

    # Wydanie do pobrania, na przykład v0.1.0. Domyślnie najnowsze.
    [string] $Tag,

    # Repozytorium w API GitHub. Testy podstawiają tu własny serwer.
    [string] $Api = 'https://api.github.com/repos/ShaggyMain/German-App'
)

# Windows PowerShell 5.1 reads this file correctly only with the UTF-8 BOM at its beginning.
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'  # the progress bar makes downloads in 5.1 very slow
[Console]::OutputEncoding = [Text.Encoding]::UTF8
[Net.ServicePointManager]::SecurityProtocol =
    [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12

$Package = 'io.github.shaggymain.trasa'

function Stop-WithAdvice([string] $Message) {
    Write-Host $Message -ForegroundColor Red
    exit 1
}

function Find-Adb {
    $command = Get-Command adb -CommandType Application -ErrorAction SilentlyContinue |
        Select-Object -First 1
    if ($command) { return $command.Source }
    foreach ($sdk in $env:ANDROID_HOME, "$env:LOCALAPPDATA\Android\Sdk", "$HOME\Android\sdk") {
        if ($sdk -and (Test-Path "$sdk\platform-tools\adb.exe")) {
            return "$sdk\platform-tools\adb.exe"
        }
    }
    Stop-WithAdvice (
        "Brakuje programu adb. Zainstaluj go poleceniem:`n" +
        "  winget install --id Google.PlatformTools`n" +
        'Potem otwórz nowe okno terminala i uruchom skrypt ponownie.')
}

function Invoke-Adb([string[]] $Arguments) {
    $ErrorActionPreference = 'Continue'  # adb writes ordinary messages to stderr too
    & $script:Adb @Arguments 2>&1 | ForEach-Object { "$_" }
}

function Get-PhoneSerial {
    # A connected device is a line like "R58N12ABCDE<tab>device".
    $devices = @(Invoke-Adb @('devices') | Where-Object { $_ -match "^\S+`t" })
    if ($devices.Count -eq 0) {
        Stop-WithAdvice 'Nie widać telefonu. Podłącz go kablem i włącz debugowanie USB (docs/spike.md).'
    }
    if ($devices.Count -gt 1) {
        Stop-WithAdvice "Podłączonych jest kilka urządzeń. Zostaw tylko telefon.`n$($devices -join "`n")"
    }
    $serial, $state = $devices[0] -split "`t"
    if ($state -eq 'unauthorized') {
        Stop-WithAdvice 'Telefon czeka na zgodę. Odblokuj ekran, zezwól na debugowanie USB i spróbuj ponownie.'
    }
    if ($state -ne 'device') {
        Stop-WithAdvice "Telefon nie odpowiada (stan: $state). Odłącz kabel, podłącz go i spróbuj ponownie."
    }
    return $serial
}

function Get-Sha256([string] $Path) {
    # Get-FileHash is missing when a program started from PowerShell 7 starts Windows PowerShell.
    $stream = [IO.File]::OpenRead($Path)
    try {
        $hash = [Security.Cryptography.SHA256]::Create().ComputeHash($stream)
        return [BitConverter]::ToString($hash) -replace '-'
    } finally {
        $stream.Dispose()
    }
}

function Get-ReleaseApk {
    $address = if ($Tag) { "$Api/releases/tags/$Tag" } else { "$Api/releases/latest" }
    try {
        $release = Invoke-RestMethod -Uri $address -UseBasicParsing
    } catch {
        Stop-WithAdvice (
            "Nie ma wydania do pobrania ($($_.Exception.Message)).`n" +
            'Plik z GitHub Actions zainstalujesz przez parametr -Apk.')
    }
    $file = $release.assets | Where-Object { $_.name -like '*.apk' } | Select-Object -First 1
    $sums = $release.assets | Where-Object { $_.name -eq 'SHA256SUMS.txt' } | Select-Object -First 1
    if (-not $file -or -not $sums) {
        Stop-WithAdvice "Wydanie $($release.tag_name) nie ma pliku APK albo sum SHA-256."
    }

    $folder = Join-Path ([IO.Path]::GetTempPath()) 'trasa-install'
    New-Item -ItemType Directory -Force -Path $folder | Out-Null
    $path = Join-Path $folder ([IO.Path]::GetFileName($file.name))
    Write-Host "Pobieranie $($file.name) z wydania $($release.tag_name)"
    Invoke-WebRequest -Uri $file.browser_download_url -OutFile $path -UseBasicParsing
    Invoke-WebRequest -Uri $sums.browser_download_url -OutFile "$path.sums" -UseBasicParsing

    # Every line is "<sha256>  <file name>".
    $expected = Get-Content "$path.sums" |
        Where-Object { ($_ -split '\s+', 2)[1] -eq $file.name } |
        ForEach-Object { ($_ -split '\s+', 2)[0] }
    if ((Get-Sha256 $path) -ne $expected) {
        Remove-Item $path
        Stop-WithAdvice 'Suma SHA-256 się nie zgadza, więc plik został usunięty. Spróbuj ponownie.'
    }
    Write-Host 'Suma SHA-256 się zgadza.'
    return $path
}

function Get-InstallAdvice([string] $Output) {
    switch -Regex ($Output) {
        'INSTALL_FAILED_UPDATE_INCOMPATIBLE' {
            return 'Na telefonie jest Trasa podpisana innym kluczem, więc Android nie pozwala jej ' +
                'zaktualizować. Odinstalowanie starej wersji usunie też jej dane.'
        }
        'INSTALL_FAILED_VERSION_DOWNGRADE' { return 'Na telefonie jest już nowsza kompilacja.' }
        'INSTALL_FAILED_(USER_RESTRICTED|ABORTED)' {
            return 'Telefon zablokował instalację. Potwierdź ją na ekranie, a jeśli nie ma pytania, ' +
                'włącz „Instaluj przez USB” w opcjach programisty.'
        }
        'INSTALL_FAILED_INSUFFICIENT_STORAGE' { return 'Na telefonie brakuje miejsca.' }
        'INSTALL_FAILED_NO_MATCHING_ABIS' { return 'Ten telefon nie ma 64-bitowego procesora ARM.' }
        default { return $Output }
    }
}

if ($Apk -and -not (Test-Path $Apk -PathType Leaf)) {
    Stop-WithAdvice "Nie ma pliku $Apk."
}
$Adb = Find-Adb
$serial = Get-PhoneSerial
$path = if ($Apk) { (Resolve-Path $Apk).ProviderPath } else { Get-ReleaseApk }

$size = '{0:N1}' -f ((Get-Item $path).Length / 1000000)
Write-Host "Instalacja pliku $(Split-Path $path -Leaf) ($size MB). To może potrwać minutę."
$output = (Invoke-Adb @('-s', $serial, 'install', '-r', $path)) -join "`n"
if ($LASTEXITCODE -ne 0) {
    Stop-WithAdvice "Instalacja się nie udała. $(Get-InstallAdvice $output)"
}

$details = (Invoke-Adb @('-s', $serial, 'shell', 'dumpsys', 'package', $Package)) -join "`n"
$version = [regex]::Match($details, 'versionName=(\S+)').Groups[1].Value
$build = [regex]::Match($details, 'versionCode=(\d+)').Groups[1].Value
Write-Host "Gotowe: Trasa $version, kompilacja $build. Otwórz aplikację na telefonie." -ForegroundColor Green
