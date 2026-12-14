#define MyAppName "iDevice Studio"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "iDevice Studio"
#define MyAppExeName "iDevice Studio.exe"

[Setup]
AppId={{A8C92F15-50D7-4E5A-9F4A-1DE71CE57001}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\iDevice Studio
DefaultGroupName={#MyAppName}
OutputDir=.
OutputBaseFilename=iDevice-Studio-Setup
SetupIconFile=..\assets\iDeviceStudio.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
ArchitecturesInstallIn64BitMode=x64
WizardStyle=modern
DisableProgramGroupPage=yes
PrivilegesRequired=admin

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Messages]
WelcomeLabel2=This wizard will install [name/ver] on your computer.%n%nFor full functionality, iDevice Studio requires iTunes or Apple Devices and the Apple device drivers. These Apple components are not included in this installer.

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional icons:"

[Files]
Source: "..\dist\iDevice Studio\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\iDevice Studio"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\iDevice Studio"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Launch iDevice Studio"; Flags: postinstall nowait skipifsilent
