; Inno Setup script for K.Noor Downloader. Built by build.ps1, which passes
; /DAppVersion, /DSourceDir (assembled app folder) and /DOutDir.
#ifndef AppVersion
  #define AppVersion "1.0.0"
#endif
#ifndef SourceDir
  #define SourceDir "..\build\dist\KNoorDownloader"
#endif
#ifndef OutDir
  #define OutDir "..\release"
#endif

[Setup]
AppId={{6F1B2C4E-8A57-4D1E-9C3B-5A2E7D90F1A4}
AppName=K.Noor Downloader
AppVersion={#AppVersion}
AppPublisher=K.Noor Tools
AppPublisherURL=https://knoortools.com
DefaultDirName={autopf}\K.Noor Downloader
DefaultGroupName=K.Noor Downloader
DisableProgramGroupPage=yes
; Per-user install (no admin): goes to %LOCALAPPDATA%\Programs, which stays
; writable so the "Update engine" button can update yt-dlp in place.
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
OutputDir={#OutDir}
OutputBaseFilename=KNoorDownloader-{#AppVersion}-setup
SetupIconFile={#SourceDir}\assets\icon.ico
UninstallDisplayIcon={app}\KNoorDownloader.exe
LicenseFile={#SourceDir}\LICENSE
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "arabic"; MessagesFile: "compiler:Languages\Arabic.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
Source: "{#SourceDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\K.Noor Downloader"; Filename: "{app}\KNoorDownloader.exe"
Name: "{autodesktop}\K.Noor Downloader"; Filename: "{app}\KNoorDownloader.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\KNoorDownloader.exe"; Description: "{cm:LaunchProgram,K.Noor Downloader}"; Flags: nowait postinstall skipifsilent
