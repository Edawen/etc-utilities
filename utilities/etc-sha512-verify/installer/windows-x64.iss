; Build the per-user installer for the frozen x64 application.
#ifndef AppVersion
  #error AppVersion must be supplied by tools/build_release.py
#endif
#ifndef AppExe
  #error AppExe must be supplied by tools/build_release.py
#endif

[Setup]
AppId={{C019955F-8090-4627-AF47-80D4549F507E}
AppName=ETC SHA-512 Verify
AppVersion={#AppVersion}
AppPublisher=Edward Teach Computing
DefaultDirName={localappdata}\Programs\ETC SHA-512 Verify
PrivilegesRequired=lowest
ArchitecturesAllowed=x64os
ArchitecturesInstallIn64BitMode=x64os
DisableProgramGroupPage=yes
UninstallDisplayIcon={app}\etc-sha512-verify.exe
LicenseFile=..\LICENSE
SetupIconFile=..\assets\etc-sha512-verify.ico
OutputBaseFilename=ETC-SHA512-Verify-v{#AppVersion}-windows-x64-setup
VersionInfoVersion={#AppVersion}
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Files]
Source: "{#AppExe}"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{userprograms}\ETC SHA-512 Verify"; Filename: "{app}\etc-sha512-verify.exe"; WorkingDir: "{app}"
