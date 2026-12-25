Unicode true
!include "MUI2.nsh"
Name "FotoSfoltimento 3.1.0-dev"
OutFile "${OUTPUT}"
InstallDir "$LOCALAPPDATA\Programs\FotoSfoltimento-dev"
RequestExecutionLevel user
SetCompressor /SOLID zlib
Icon "..\assets\FotoSfoltimento.ico"
UninstallIcon "..\assets\FotoSfoltimento.ico"
VIProductVersion "3.1.0.0"
VIAddVersionKey /LANG=1033 "ProductName" "FotoSfoltimento development preview"
VIAddVersionKey /LANG=1033 "FileVersion" "3.1.0-dev"
VIAddVersionKey /LANG=1033 "FileDescription" "FotoSfoltimento development setup"
VIAddVersionKey /LANG=1033 "LegalCopyright" "Pietro Morena"
!define MUI_LANGDLL_REGISTRY_ROOT HKCU
!define MUI_LANGDLL_REGISTRY_KEY "Software\FotoSfoltimento-dev\Installer"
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
  FindWindow $0 "" "FotoSfoltimento 3.1 • Archivio fotografico"
  StrCmp $0 0 +3
  MessageBox MB_ICONSTOP "Close the development version / Chiudi la versione di sviluppo."
  Abort
  FindWindow $0 "" "FotoSfoltimento 3.1 • Photo archive"
  StrCmp $0 0 +3
  MessageBox MB_ICONSTOP "Close the development version / Chiudi la versione di sviluppo."
  Abort
  IfFileExists "$INSTDIR\*.*" 0 ok
  IfFileExists "$INSTDIR\FotoSfoltimento-dev.install-marker" ok 0
  MessageBox MB_ICONSTOP "Unrecognized folder / Cartella non riconosciuta."
  Abort
  ok:
FunctionEnd
Section
  SetOutPath "$INSTDIR"
  File /r "${PAYLOAD}\*"
  FileOpen $0 "$INSTDIR\FotoSfoltimento-dev.install-marker" w
  FileWrite $0 "FotoSfoltimento-dev"
  FileClose $0
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  CreateDirectory "$SMPROGRAMS\FotoSfoltimento-dev"
  CreateShortCut "$SMPROGRAMS\FotoSfoltimento-dev\FotoSfoltimento-dev.lnk" "$INSTDIR\FotoSfoltimento.exe"
  CreateShortCut "$SMPROGRAMS\FotoSfoltimento-dev\Uninstall.lnk" "$INSTDIR\Uninstall.exe"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\FotoSfoltimento-dev" "DisplayName" "FotoSfoltimento (development preview)"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\FotoSfoltimento-dev" "DisplayVersion" "3.1.0-dev"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\FotoSfoltimento-dev" "UninstallString" '"$INSTDIR\Uninstall.exe"'
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\FotoSfoltimento-dev" "InstallLocation" "$INSTDIR"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\FotoSfoltimento-dev" "DisplayIcon" "$INSTDIR\FotoSfoltimento.exe"
  WriteRegDWORD HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\FotoSfoltimento-dev" "NoModify" 1
  WriteRegDWORD HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\FotoSfoltimento-dev" "NoRepair" 1
SectionEnd
Function un.onInit
  !insertmacro MUI_UNGETLANGUAGE
FunctionEnd
Section "Uninstall"
  FindWindow $0 "" "FotoSfoltimento 3.1 • Archivio fotografico"
  StrCmp $0 0 +3
  MessageBox MB_ICONSTOP "Close the development version / Chiudi la versione di sviluppo."
  Abort
  FindWindow $0 "" "FotoSfoltimento 3.1 • Photo archive"
  StrCmp $0 0 +3
  MessageBox MB_ICONSTOP "Close the development version / Chiudi la versione di sviluppo."
  Abort
  IfFileExists "$INSTDIR\FotoSfoltimento-dev.install-marker" +3 0
  MessageBox MB_ICONSTOP "Unrecognized folder / Cartella non riconosciuta."
  Abort
  Delete "$SMPROGRAMS\FotoSfoltimento-dev\FotoSfoltimento-dev.lnk"
  Delete "$SMPROGRAMS\FotoSfoltimento-dev\Uninstall.lnk"
  RMDir "$SMPROGRAMS\FotoSfoltimento-dev"
  DeleteRegKey HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\FotoSfoltimento-dev"
  DeleteRegKey HKCU "Software\FotoSfoltimento-dev\Installer"
  !include "uninstall_payload.nsh"
  Delete "$INSTDIR\FotoSfoltimento-dev.install-marker"
  Delete "$INSTDIR\Uninstall.exe"
  RMDir "$INSTDIR"
SectionEnd
