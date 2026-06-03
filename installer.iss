; ============================================
; AETHER Installer - Premium Edition
; ============================================

#define MyAppName "AETHER"
#define MyAppVersion "1.3"
#define MyAppPublisher "Aarit"
#define MyAppLauncher "AETHER.bat"
#define MyAppTagline "Your Personal AI Butler"

[Setup]
AppId={{B9F7E2A4-AETHER-1234-5678-AETHER000001}}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion} - {#MyAppTagline}
AppPublisher={#MyAppPublisher}
AppComments=Local AI assistant with voice, protocols, and personality
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
DisableWelcomePage=no
OutputDir=installer_output
OutputBaseFilename=AETHER_Setup_v{#MyAppVersion}
SetupIconFile=icon.ico
Compression=lzma2/ultra
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
UninstallDisplayIcon={app}\icon.ico
UninstallDisplayName={#MyAppName} {#MyAppVersion}
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
WizardSizePercent=110
ShowLanguageDialog=no

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Messages]
WelcomeLabel1=◆  Welcome to A.E.T.H.E.R
WelcomeLabel2=Your personal AI butler is about to come online.%n%nA refined, witty assistant that lives quietly on your laptop — ready to listen, think, and execute on your command.%n%nClick Next to initialize the setup sequence.
ClickNext=Click Next to proceed with neural core installation.
FinishedHeadingLabel=◆  AETHER is Online
FinishedLabel=Your AI butler has been successfully deployed, sir.%n%nAll shadow protocols are armed and standing by.
ClickFinish=Click Finish to activate AETHER.
SelectDirLabel3=Choose where AETHER's core systems will reside on your machine.
SelectDirBrowseLabel=To continue, click Next. To select a different installation directory, click Browse.
ReadyLabel1=◆  Ready to Initialize
ReadyLabel2a=Setup is ready to deploy AETHER on your computer.
ReadyLabel2b=Click Install to begin the deployment sequence. Click Back to review or change any settings.
SetupAppRunningError=Setup detected that AETHER is currently running.%n%nPlease close all instances of AETHER and click OK to continue, or Cancel to abort.

[Tasks]
Name: "desktopicon"; Description: "Create a &Desktop shortcut for quick access"; GroupDescription: "Optional shortcuts:"; Flags: checkedonce
Name: "startup"; Description: "Launch AETHER automatically when Windows starts"; GroupDescription: "Boot options:"; Flags: unchecked

[Files]
Source: "portable_build\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
; Start Menu shortcuts (always created)
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppLauncher}"; IconFilename: "{app}\icon.ico"; WorkingDir: "{app}"; Comment: "Launch AETHER - Your AI Butler"
Name: "{group}\AETHER (Debug Mode)"; Filename: "{app}\AETHER_debug.bat"; IconFilename: "{app}\icon.ico"; WorkingDir: "{app}"; Comment: "Launch AETHER with debug console"
Name: "{group}\Uninstall {#MyAppName}"; Filename: "{uninstallexe}"; Comment: "Remove AETHER from your system"

; Direct Programs folder entry (for Windows search visibility)
Name: "{userprograms}\{#MyAppName}"; Filename: "{app}\{#MyAppLauncher}"; IconFilename: "{app}\icon.ico"; WorkingDir: "{app}"; Comment: "AETHER - Personal AI Assistant"

; Desktop (optional)
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppLauncher}"; IconFilename: "{app}\icon.ico"; WorkingDir: "{app}"; Tasks: desktopicon; Comment: "Launch AETHER"

[Registry]
; Auto-start on boot (only if user ticks)
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: string; ValueName: "AETHER"; ValueData: """{app}\{#MyAppLauncher}"""; Flags: uninsdeletevalue; Tasks: startup

; Register app for Windows search (HKCU - no admin needed)
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\App Paths\AETHER.bat"; ValueType: string; ValueName: ""; ValueData: "{app}\{#MyAppLauncher}"; Flags: uninsdeletekey
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\App Paths\AETHER.bat"; ValueType: string; ValueName: "Path"; ValueData: "{app}"; Flags: uninsdeletekey

[Run]
Filename: "{app}\{#MyAppLauncher}"; Description: "◆ Launch AETHER now"; Flags: nowait postinstall skipifsilent shellexec

[Code]
var
  WelcomeMessages: array[0..5] of string;
  FunFacts: array[0..6] of string;
  MsgCounter: Integer;

procedure InitializeMessages();
begin
  WelcomeMessages[0] := 'Preparing the neural core...';
  WelcomeMessages[1] := 'Calibrating quantum protocols...';
  WelcomeMessages[2] := 'Synthesizing personality matrix...';
  WelcomeMessages[3] := 'Establishing shadow uplinks...';
  WelcomeMessages[4] := 'Loading witty responses database...';
  WelcomeMessages[5] := 'Brewing tea for sir...';

  FunFacts[0] := 'Did you know? AETHER speaks 100+ languages but replies in English with British flair.';
  FunFacts[1] := 'Fun fact: AETHER will never judge your music taste. Out loud.';
  FunFacts[2] := 'AETHER runs entirely on your laptop. No data leaves your machine.';
  FunFacts[3] := 'Say "hey aether" anytime to summon your butler.';
  FunFacts[4] := 'AETHER can open apps, control your screen, and roast you politely.';
  FunFacts[5] := 'Type /help anytime to see what AETHER can do.';
  FunFacts[6] := 'AETHER was crafted with sleepless nights and infinite chai.';
end;

function GetRotatingMessage(arr: array of string; count: Integer): String;
var
  idx: Integer;
begin
  MsgCounter := MsgCounter + 1;
  idx := MsgCounter mod count;
  Result := arr[idx];
end;

function InitializeSetup(): Boolean;
var
  IntroText: String;
begin
  InitializeMessages();
  MsgCounter := 0;

  IntroText :=
    '          ◆  A . E . T . H . E . R  ◆' + #13#10 +
    '       Advanced Execution Technology' + #13#10 +
    '         for Human-Enhanced Response' + #13#10 + #13#10 +
    '─────────────────────────────────────────' + #13#10 + #13#10 +
    'Welcome, future Operator.' + #13#10 + #13#10 +
    'You are about to deploy AETHER — a refined' + #13#10 +
    'AI butler that lives quietly on your laptop.' + #13#10 + #13#10 +
    'Capabilities:' + #13#10 +
    '   ◆ Voice control with wake word detection' + #13#10 +
    '   ◆ Custom protocols (open apps, websites)' + #13#10 +
    '   ◆ Local AI brain (powered by Ollama)' + #13#10 +
    '   ◆ Screenshots, themes, and automation' + #13#10 +
    '   ◆ Sharp wit and dry sarcasm included' + #13#10 + #13#10 +
    '─────────────────────────────────────────' + #13#10 + #13#10 +
    'IMPORTANT — For AI features, install Ollama:' + #13#10 +
    '   1. Download: https://ollama.com' + #13#10 +
    '   2. Run: ollama pull qwen2.5:3b' + #13#10 + #13#10 +
    'Voice control works out of the box.' + #13#10 + #13#10 +
    'Shall we begin, sir?';

  MsgBox(IntroText, mbInformation, MB_OK);
  Result := True;
end;

procedure CurStepChanged(CurStep: TSetupStep);
var
  Msg: String;
begin
  if CurStep = ssInstall then
  begin
    Msg := GetRotatingMessage(FunFacts, 7);
    Log('[AETHER] ' + Msg);
  end
  else if CurStep = ssPostInstall then
  begin
    Log('[AETHER] Deployment complete. AETHER is now part of this machine.');
  end
  else if CurStep = ssDone then
  begin
    Log('[AETHER] All systems online. Ready to serve.');
  end;
end;

procedure CurPageChanged(CurPageID: Integer);
begin
  case CurPageID of
    wpWelcome:
      Log('[AETHER] Operator engaged welcome sequence.');
    wpSelectDir:
      Log('[AETHER] Selecting deployment location.');
    wpReady:
      Log('[AETHER] All preparations complete. Awaiting authorization.');
    wpInstalling:
      Log('[AETHER] Initiating deployment sequence...');
    wpFinished:
      Log('[AETHER] AETHER is online.');
  end;
end;

function NextButtonClick(CurPageID: Integer): Boolean;
var
  RandomMsg: String;
begin
  Result := True;

  if CurPageID = wpWelcome then
  begin
    RandomMsg := GetRotatingMessage(WelcomeMessages, 6);
    Log('[AETHER] ' + RandomMsg);
  end;

  if CurPageID = wpReady then
  begin
    Log('[AETHER] Initiating shadow protocol deployment...');
  end;
end;

procedure DeinitializeSetup();
begin
  Log('[AETHER] Setup process terminated.');
end;
