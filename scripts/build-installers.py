"""Build separate per-user Windows installers from the checked portable folders."""
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NSIS = Path(os.environ['SOIL_VOICE_MAKENSIS'])
OUT = ROOT / 'outputs'
BUILD = OUT / 'installer-build-logo-v1'
BUILD.mkdir(exist_ok=True)

for variant, folder, exe in [
    ('Local', 'SOIL-Voice-Windows-x64-logo-v1', 'SOIL-Voice.exe'),
    ('Cloud', 'SOIL-Voice-Cloud-Windows-x64-logo-v1', 'SOIL-Voice-Cloud.exe'),
]:
    source = OUT / folder
    if not (source / exe).is_file():
        raise SystemExit(f'Missing portable build: {source / exe}')
    files = sorted(p.relative_to(source) for p in source.rglob('*') if p.is_file())
    if any(p.suffix.lower() in {'.dpapi', '.micteacher', '.log'} or p.name.lower().startswith('.env') for p in files):
        raise SystemExit('Sensitive or log file found in portable folder')
    def esc(value):
        return str(value).replace('$', '$$').replace('"', '$\\"')
    remove = [f'  Delete "$INSTDIR\\{esc(p)}"' for p in files]
    dirs = sorted({p.parent for p in files if p.parent != Path('.')}, key=lambda p: len(p.parts), reverse=True)
    remove += [f'  RMDir "$INSTDIR\\{esc(p)}"' for p in dirs]
    out_file = OUT / f'SOIL-Voice-{variant}-Setup-logo-v1.exe'
    script = f'''Unicode True
!include "MUI2.nsh"
Name "SOIL Voice {variant}"
OutFile "{esc(out_file)}"
InstallDir "$LOCALAPPDATA\\Programs\\SOIL Voice\\{variant}"
RequestExecutionLevel user
SetCompressor zlib
Icon "{esc(ROOT / 'app/soil-voice.ico')}"
UninstallIcon "{esc(ROOT / 'app/soil-voice.ico')}"
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "TradChinese"
Section
  SetShellVarContext current
  SetOutPath "$INSTDIR"
  File /r "{esc(source)}\\*"
  WriteUninstaller "$INSTDIR\\Uninstall.exe"
  ReadEnvStr $0 "SOIL_VOICE_INSTALL_TEST"
  StrCmp $0 "1" done
  CreateDirectory "$SMPROGRAMS\\SOIL Voice"
  CreateShortcut "$SMPROGRAMS\\SOIL Voice\\SOIL Voice {variant}.lnk" "$INSTDIR\\{exe}"
  CreateShortcut "$DESKTOP\\SOIL Voice {variant}.lnk" "$INSTDIR\\{exe}"
  WriteRegStr HKCU "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\SOILVoice{variant}" "DisplayName" "SOIL Voice {variant}"
  WriteRegStr HKCU "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\SOILVoice{variant}" "UninstallString" '"$INSTDIR\\Uninstall.exe"'
  WriteRegStr HKCU "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\SOILVoice{variant}" "DisplayIcon" "$INSTDIR\\{exe}"
  WriteRegStr HKCU "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\SOILVoice{variant}" "DisplayVersion" "0.1.0"
  WriteRegDWORD HKCU "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\SOILVoice{variant}" "NoModify" 1
  WriteRegDWORD HKCU "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\SOILVoice{variant}" "NoRepair" 1
  done:
SectionEnd
Section "Uninstall"
  SetShellVarContext current
  ReadEnvStr $0 "SOIL_VOICE_INSTALL_TEST"
  StrCmp $0 "1" skipregistration
  Delete "$SMPROGRAMS\\SOIL Voice\\SOIL Voice {variant}.lnk"
  Delete "$DESKTOP\\SOIL Voice {variant}.lnk"
  RMDir "$SMPROGRAMS\\SOIL Voice"
  DeleteRegKey HKCU "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\SOILVoice{variant}"
  skipregistration:
{chr(10).join(remove)}
  Delete "$INSTDIR\\Uninstall.exe"
  RMDir "$INSTDIR"
SectionEnd
'''
    nsi = BUILD / f'SOIL-Voice-{variant}.nsi'
    nsi.write_text(script, encoding='utf-8-sig')
    subprocess.run([str(NSIS), str(nsi)], check=True)
