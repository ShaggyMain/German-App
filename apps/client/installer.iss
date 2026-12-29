; Installer for Windows. Compile it after the application is built:
;
;     uv run flet build windows apps/client
;     iscc apps/client/installer.iss
;
; The result is apps/client/build/installer/trasa-setup.exe. It installs Trasa for the
; current user, without administrator rights. The user's data lives in
; %APPDATA%\ShaggyMain\Trasa\data: an update and an uninstall leave it alone.
; Based on the script from the Flet documentation, publish/windows.

#define AppExe "trasa.exe"
#define BuildDir "build\windows"
#define AppExePath AddBackslash(SourcePath) + BuildDir + "\" + AppExe
#if !FileExists(AppExePath)
  #error Build the application first: uv run flet build windows apps/client
#endif

; The name, the company and the version (as "0.1.0+4") come from pyproject.toml.
#define AppName GetStringFileInfo(AppExePath, "ProductName")
#define FullVersion GetStringFileInfo(AppExePath, "ProductVersion")
#define Repository "https://github.com/ShaggyMain/German-App"

[Setup]
; Windows recognises an installed Trasa by this name. Never change it.
AppId=io.github.shaggymain.trasa
AppName={#AppName}
AppVersion={#Copy(FullVersion, 1, Pos("+", FullVersion + "+") - 1)}
AppPublisher={#GetStringFileInfo(AppExePath, "CompanyName")}
AppPublisherURL={#Repository}
AppUpdatesURL={#Repository}/releases/latest
VersionInfoVersion={#GetVersionNumbersString(AppExePath)}
UninstallDisplayName={#AppName}
UninstallDisplayIcon={app}\{#AppExe}
; %LOCALAPPDATA%\Programs\Trasa
DefaultDirName={autopf}\{#AppName}
PrivilegesRequired=lowest
DisableDirPage=yes
DisableProgramGroupPage=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
; An update closes Trasa when it is open, even if it does not answer. It may do so at any
; moment, because the application writes every answer to the database at once.
CloseApplications=force
WizardStyle=modern dynamic
SetupIconFile=build\flutter\windows\runner\resources\app_icon.ico
SolidCompression=yes
OutputDir=build\installer
OutputBaseFilename=trasa-setup

[Languages]
Name: pl; MessagesFile: "compiler:Languages\Polish.isl"

[Tasks]
Name: desktopicon; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[InstallDelete]
; An update replaces files but does not remove the ones that the new version no longer has.
; An old Python library would still be importable, so the generated folders are emptied first.
Type: filesandordirs; Name: "{app}\app"; Check: IsUpdate
Type: filesandordirs; Name: "{app}\data"; Check: IsUpdate
Type: filesandordirs; Name: "{app}\DLLs"; Check: IsUpdate
Type: filesandordirs; Name: "{app}\Lib"; Check: IsUpdate
Type: filesandordirs; Name: "{app}\site-packages"; Check: IsUpdate
Type: files; Name: "{app}\*.dll"; Check: IsUpdate

[Files]
Source: "{#BuildDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\{#AppName}"; Filename: "{app}\{#AppExe}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExe}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#AppExe}"; Description: "{cm:LaunchProgram,{#AppName}}"; Flags: nowait postinstall skipifsilent

[Code]
{ Files are deleted only in a folder where this installer has already put Trasa. }
function IsUpdate: Boolean;
begin
  Result := CompareText(RemoveBackslash(WizardForm.PrevAppDir), RemoveBackslash(WizardDirValue)) = 0;
end;
