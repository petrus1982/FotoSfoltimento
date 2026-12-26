Unicode true
!include "MUI2.nsh"
Name "FotoSfoltimento 3.1.0"
OutFile "${OUTPUT}"
InstallDir "$LOCALAPPDATA\Programs\FotoSfoltimento"
RequestExecutionLevel user
SetCompressor /SOLID zlib
Icon "..\assets\FotoSfoltimento.ico"
UninstallIcon "..\assets\FotoSfoltimento.ico"
VIProductVersion "3.1.0.0"
VIAddVersionKey /LANG=1033 "ProductName" "FotoSfoltimento"
VIAddVersionKey /LANG=1033 "FileVersion" "3.1.0"
VIAddVersionKey /LANG=1033 "FileDescription" "FotoSfoltimento setup"
VIAddVersionKey /LANG=1033 "LegalCopyright" "Pietro Morena"
!define MUI_LANGDLL_REGISTRY_ROOT HKCU
!define MUI_LANGDLL_REGISTRY_KEY "Software\FotoSfoltimento\Installer"
!define MUI_LANGDLL_REGISTRY_VALUENAME "Language"
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_LICENSE "..\LICENSE"
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"
!insertmacro MUI_LANGUAGE "Italian"
Function .onInit
  !insertmacro MUI_LANGDLL_DISPLAY
  FindWindow $0 "" "FotoSfoltimento 3.0 • Archivio fotografico"
  StrCmp $0 0 +3
  MessageBox MB_ICONSTOP "Close FotoSfoltimento / Chiudi FotoSfoltimento."
  Abort
  FindWindow $0 "" "FotoSfoltimento 3.0 • Photo archive"
  StrCmp $0 0 +3
  MessageBox MB_ICONSTOP "Close FotoSfoltimento / Chiudi FotoSfoltimento."
  Abort
  FindWindow $0 "" "FotoSfoltimento 3.1 • Archivio fotografico"
  StrCmp $0 0 +3
  MessageBox MB_ICONSTOP "Close FotoSfoltimento / Chiudi FotoSfoltimento."
  Abort
  FindWindow $0 "" "FotoSfoltimento 3.1 • Photo archive"
  StrCmp $0 0 +3
  MessageBox MB_ICONSTOP "Close FotoSfoltimento / Chiudi FotoSfoltimento."
  Abort
  IfFileExists "$INSTDIR\*.*" 0 ok
  IfFileExists "$INSTDIR\FotoSfoltimento.install-marker" ok 0
  MessageBox MB_ICONSTOP "Unrecognized folder / Cartella non riconosciuta."
  Abort
  ok:
FunctionEnd
Section
  SetOutPath "$INSTDIR"
  File /r "${PAYLOAD}\*"
  FileOpen $0 "$INSTDIR\FotoSfoltimento.install-marker" w
  FileWrite $0 "FotoSfoltimento"
  FileClose $0
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  CreateDirectory "$SMPROGRAMS\FotoSfoltimento"
  CreateShortCut "$SMPROGRAMS\FotoSfoltimento\FotoSfoltimento.lnk" "$INSTDIR\FotoSfoltimento.exe"
  CreateShortCut "$SMPROGRAMS\FotoSfoltimento\Uninstall.lnk" "$INSTDIR\Uninstall.exe"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\FotoSfoltimento" "DisplayName" "FotoSfoltimento"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\FotoSfoltimento" "DisplayVersion" "3.1.0"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\FotoSfoltimento" "UninstallString" '"$INSTDIR\Uninstall.exe"'
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\FotoSfoltimento" "InstallLocation" "$INSTDIR"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\FotoSfoltimento" "DisplayIcon" "$INSTDIR\FotoSfoltimento.exe"
  WriteRegDWORD HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\FotoSfoltimento" "NoModify" 1
  WriteRegDWORD HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\FotoSfoltimento" "NoRepair" 1
SectionEnd
Function un.onInit
  !insertmacro MUI_UNGETLANGUAGE
FunctionEnd
Section "Uninstall"
  FindWindow $0 "" "FotoSfoltimento 3.1 • Archivio fotografico"
  StrCmp $0 0 +3
  MessageBox MB_ICONSTOP "Close FotoSfoltimento before updating / Chiudi FotoSfoltimento prima di aggiornare."
  Abort
  FindWindow $0 "" "FotoSfoltimento 3.1 • Photo archive"
  StrCmp $0 0 +3
  MessageBox MB_ICONSTOP "Close FotoSfoltimento before updating / Chiudi FotoSfoltimento prima di aggiornare."
  Abort
  IfFileExists "$INSTDIR\FotoSfoltimento.install-marker" +3 0
  MessageBox MB_ICONSTOP "Unrecognized folder / Cartella non riconosciuta."
  Abort
  Delete "$SMPROGRAMS\FotoSfoltimento\FotoSfoltimento.lnk"
  Delete "$SMPROGRAMS\FotoSfoltimento\Uninstall.lnk"
  RMDir "$SMPROGRAMS\FotoSfoltimento"
  DeleteRegKey HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\FotoSfoltimento"
  DeleteRegKey HKCU "Software\FotoSfoltimento\Installer"
  !include "uninstall_payload.nsh"
  Delete "$INSTDIR\FotoSfoltimento.install-marker"
  Delete "$INSTDIR\Uninstall.exe"
  RMDir "$INSTDIR"
SectionEnd
