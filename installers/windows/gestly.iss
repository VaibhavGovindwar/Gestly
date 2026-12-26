; Inno Setup script for Gestly 1.2.2 — compile after PyInstaller:
;   pyinstaller gestly.spec --noconfirm   (creates dist\Gestly\Gestly.exe)
;   ISCC.exe installers\windows\gestly.iss   (creates dist\Gestly-Setup-1.2.2.exe)
[Setup]
AppId={{8F3A2C41-6B7D-4E9A-A1C2-GESTLY400000}
AppName=Gestly
AppVersion=1.2.2
AppPublisher=Vaibhav
AppComments=Touchless PowerPoint controller - present with two fingers
DefaultDirName={autopf}\Gestly
DefaultGroupName=Gestly
DisableProgramGroupPage=yes
OutputDir=..\..\dist
OutputBaseFilename=Gestly-Setup-1.2.2
SetupIconFile=..\..\assets\gestly.ico
UninstallDisplayIcon={app}\Gestly.exe
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
ArchitecturesInstallIn64BitMode=x64compatible

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional shortcuts:"

[Files]
Source: "..\..\dist\Gestly\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion

[Icons]
Name: "{autoprograms}\Gestly"; Filename: "{app}\Gestly.exe"; IconFilename: "{app}\_internal\assets\gestly.ico"
Name: "{autodesktop}\Gestly"; Filename: "{app}\Gestly.exe"; IconFilename: "{app}\_internal\assets\gestly.ico"; Tasks: desktopicon

[Run]
Filename: "{app}\Gestly.exe"; Description: "Launch Gestly"; Flags: nowait postinstall skipifsilent
