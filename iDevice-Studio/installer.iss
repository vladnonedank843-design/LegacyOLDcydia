#define AppName "iDevice Studio"
#define AppVer "1.0.0"

[Setup]
AppId={{B7C3A1E2-5D44-4F0B-9A71-3C2E8D6F1A90}
AppName={#AppName}
AppVersion={#AppVer}
AppPublisher=iDevice Studio
DefaultDirName={autopf}\{#AppName}
DefaultGroupName={#AppName}
OutputDir=installer_output
OutputBaseFilename=iDevice-Studio-Setup
SetupIconFile=assets\iDeviceStudio.ico
UninstallDisplayIcon={app}\iDevice Studio.exe
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64compatible
InfoBeforeFile=installer_notice.txt
DisableProgramGroupPage=yes

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Messages]
WelcomeLabel2=This will install [name/ver] on your computer.%n%nImportant: for full functionality, iDevice Studio requires iTunes and Apple Device drivers to be installed on this PC.%n%nIt is recommended that you close all other applications before continuing.

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional shortcuts:"

[Files]
Source: "dist\iDevice Studio\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion createallsubdirs

[Icons]
Name: "{group}\iDevice Studio"; Filename: "{app}\iDevice Studio.exe"
Name: "{autodesktop}\iDevice Studio"; Filename: "{app}\iDevice Studio.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\iDevice Studio.exe"; Description: "Launch iDevice Studio"; Flags: nowait postinstall skipifsilent
