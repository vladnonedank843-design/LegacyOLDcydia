[Setup]
AppId={{9D08D0A7-5F1C-4F38-ACB4-1B007F012000}
AppName=iBootForge
AppVersion=1.2
AppPublisher=iBootForge
DefaultDirName={autopf}\\iBootForge
DefaultGroupName=iBootForge
OutputDir=installer
OutputBaseFilename=iBootForge-Setup
Compression=lzma2
SolidCompression=yes
ArchitecturesInstallIn64BitMode=x64compatible
PrivilegesRequired=admin
WizardStyle=modern
UninstallDisplayIcon={app}\\iBootForge.exe

[Languages]
Name: "russian"; MessagesFile: "compiler:Languages\\Russian.isl"

[Tasks]
Name: "desktopicon"; Description: "Создать ярлык на рабочем столе"; Flags: unchecked

[Files]
Source: "dist\\iBootForge\\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion

[Icons]
Name: "{group}\\iBootForge"; Filename: "{app}\\iBootForge.exe"
Name: "{autodesktop}\\iBootForge"; Filename: "{app}\\iBootForge.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\\iBootForge.exe"; Description: "Запустить iBootForge"; Flags: nowait postinstall skipifsilent

[Code]
procedure CurStepChanged(CurStep: TSetupStep);
begin
  if (CurStep = ssPostInstall) then
    MsgBox('Для обнаружения iPhone установите Apple Devices из Microsoft Store ' +
           'или iTunes, если драйвер Apple Mobile Device ещё не установлен. ' +
           'Перед прошивкой создайте резервную копию.',
           mbInformation, MB_OK);
end;
