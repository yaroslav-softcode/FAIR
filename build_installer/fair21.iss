; Установщик FAIR 2.4 — обновляет установленную 2.1/2.2/2.3/2.4 на месте (тот же AppId),
; свой ярлык и своя папка данных.
; Собирается командой:
;   "%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe" build_installer\fair21.iss
; Перед этим: pyinstaller build_installer\fair21.spec --noconfirm --distpath dist_installer

#define AppName "Free AI Reader 2.4"
#define AppShortName "FAIR 2.4"
#define AppVersion "2.4"
#define AppPublisher "Yaroslav Khmelev"
#define AppExe "FAIR 2.4.exe"

[Setup]
; ❗ ТОТ ЖЕ AppId, что у 2.1/2.2: установщик идёт как обновление и ставит поверх
AppId={{A6F1C2D3-7B4E-4C81-9E52-3D8B1A7C6F20}
AppName={#AppName}
AppVersion={#AppVersion}
AppVerName={#AppName} {#AppVersion}
AppPublisher={#AppPublisher}
AppSupportURL=https://github.com/yaroslav-softcode/FAIR
DefaultDirName={autopf}\Free AI Reader
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
OutputDir=..\dist_installer
OutputBaseFilename=FAIR-Setup-{#AppVersion}
SetupIconFile=..\app.ico
UninstallDisplayIcon={app}\{#AppExe}
UninstallDisplayName={#AppName}
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog commandline
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
LicenseFile=..\LICENSE
InfoAfterFile=..\THIRD-PARTY.md
MinVersion=10.0

[Languages]
Name: "russian"; MessagesFile: "compiler:Languages\Russian.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: checkedonce

[InstallDelete]
; чистим exe и ярлыки прошлых 2.x (и текущей — до копирования), чтобы не остались
; две копии в одной папке (чужой _internal ломает голоса) и битые ярлыки
Type: files; Name: "{app}\FAIR 2.1.exe"
Type: files; Name: "{app}\FAIR 2.2.exe"
Type: files; Name: "{app}\FAIR 2.3.exe"
Type: files; Name: "{app}\FAIR 2.3.1.exe"
Type: files; Name: "{app}\FAIR 2.4.exe"
Type: files; Name: "{autodesktop}\FAIR 2.1.lnk"
Type: files; Name: "{autodesktop}\FAIR 2.2.lnk"
Type: files; Name: "{autodesktop}\FAIR 2.3.lnk"
Type: files; Name: "{autodesktop}\FAIR 2.3.1.lnk"
Type: files; Name: "{autodesktop}\FAIR 2.4.lnk"
Type: files; Name: "{group}\Free AI Reader 2.1.lnk"
Type: files; Name: "{group}\Free AI Reader 2.2.lnk"
Type: files; Name: "{group}\Free AI Reader 2.3.lnk"
Type: files; Name: "{group}\Free AI Reader 2.4.lnk"

[Files]
Source: "..\dist_installer\FAIR21\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\LICENSE"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\THIRD-PARTY.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\MCP.md"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\{#AppName}"; Filename: "{app}\{#AppExe}"
Name: "{group}\Удалить {#AppName}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#AppShortName}"; Filename: "{app}\{#AppExe}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#AppExe}"; Description: "{cm:LaunchProgram,{#AppName}}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
Type: files; Name: "{app}\*.log"

[Code]
{ Проверка свободного места: установщик ~0,5 ГБ, но первый запуск докачивает
  модели (2,5–7 ГБ) и, при желании, движки (5–15 ГБ). Без места установка
  обрывается на середине — от этого и появлялись битые среды движков. }
function InitializeSetup(): Boolean;
var
  FreeMB, TotalMB: Cardinal;
begin
  Result := True;
  if GetSpaceOnDisk(ExpandConstant('{localappdata}'), True, FreeMB, TotalMB) then
  begin
    if FreeMB < 3072 then
    begin
      if MsgBox('На диске мало свободного места: ' + IntToStr(FreeMB) + ' МБ.' + #13#10 +
                'Для установки и первого запуска рекомендуется не менее 3 ГБ.' + #13#10#13#10 +
                'Продолжить установку?', mbConfirmation, MB_YESNO or MB_DEFBUTTON2) = IDNO then
        Result := False;
    end;
  end;
end;

{ Своя папка данных: настройки и библиотека 2.x. Модели лежат в общей папке 1.11
  (%LOCALAPPDATA%\FAIR) — их удаление не предлагаем: ими пользуются обе версии. }
function DataDir(): String;
begin
  Result := ExpandConstant('{localappdata}\FAIR21');
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  Answer: Integer;
begin
  if CurUninstallStep = usPostUninstall then
  begin
    if DirExists(DataDir()) then
    begin
      Answer := MsgBox('Удалить настройки и библиотеку версии 2.4?' + #13#10 +
                       DataDir() + #13#10#13#10 +
                       'Модели и голоса лежат в общей папке FAIR — они останутся.', mbConfirmation,
                       MB_YESNO or MB_DEFBUTTON2);
      if Answer = IDYES then
        DelTree(DataDir(), True, True, True);
    end;
  end;
end;
