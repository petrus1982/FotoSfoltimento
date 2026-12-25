# Copyright (c) 2026 Pietro Morena. SPDX-License-Identifier: MIT
"""Build the standalone executable on a genuine Windows x64 Python host."""
import os,sys,struct,subprocess,hashlib,shutil,json
from pathlib import Path
from importlib.metadata import distribution
from platform_support import APP_VERSION
ROOT=Path(__file__).resolve().parent

def collect_notices(dest):
    dest.mkdir(parents=True,exist_ok=True)
    for name in ('Pillow','pyinstaller','pyinstaller-hooks-contrib','altgraph','packaging','pefile','pywin32-ctypes','reportlab','charset-normalizer'):
        try: d=distribution(name)
        except Exception: continue
        for f in d.files or ():
            path=d.locate_file(f)
            if path.is_file() and any(x in path.name.lower() for x in ('license','copying','notice','copyright')) and '.dist-info' in str(path):
                target=dest/name/Path(str(f)).name; target.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(path,target)
    prefix=Path(sys.base_prefix)
    for path in [prefix/'LICENSE.txt',prefix/'LICENSE',*prefix.glob('tcl/*/license.terms'),*prefix.glob('tcl/*/license.txt')]:
        if path.is_file():
            target=dest/'Python'/path.relative_to(prefix); target.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(path,target)

def main():
    if os.name!='nt' or struct.calcsize('P')!=8:
        raise SystemExit('Windows x64 and 64-bit Python are required. PyInstaller does not cross-compile.')
    os.chdir(ROOT)
    subprocess.run([sys.executable,'-m','unittest','discover','-v'],check=True)
    subprocess.run([sys.executable,'-m','PyInstaller','--noconfirm','--clean','--onefile','--windowed',
        '--name','FotoSfoltimento','--icon','assets/FotoSfoltimento.ico','--version-file','windows_version.txt',
        '--add-data','assets/logo.png:assets','--add-data','GUIDE_DEV_IT.txt:.','--add-data','GUIDE_DEV_EN.txt:.','FotoSfoltimento.py'],check=True)
    exe=ROOT/'dist'/'FotoSfoltimento.exe'
    with exe.open('rb') as f:
        assert f.read(2)==b'MZ'; f.seek(0x3c); pe=int.from_bytes(f.read(4),'little'); f.seek(pe); assert f.read(4)==b'PE\x00\x00'
    test=ROOT/'dist'/'self-test.json'
    if test.exists(): test.unlink()
    subprocess.run([str(exe),'--self-test',str(test)],check=True,timeout=180)
    assert json.loads(test.read_text(encoding='utf-8'))['passed']
    release=ROOT/'release'/f'FotoSfoltimento_{APP_VERSION}_Windows_x64'
    if release.exists(): shutil.rmtree(release)
    release.mkdir(parents=True)
    for source in [exe,test,ROOT/'LICENSE',ROOT/'THIRD_PARTY_NOTICES.md',ROOT/'README.md',ROOT/'DASHBOARD_3.0.md',ROOT/'DEVELOPMENT_310.md',ROOT/'RC_NOTES.md',ROOT/'GUIDE_DEV_IT.txt',ROOT/'GUIDE_DEV_EN.txt']:
        shutil.copy2(source,release/source.name)
    from windows.manual_rc import generate
    generate(ROOT,release/'Manuale_User_Guide.pdf')
    collect_notices(release/'third_party_licenses')
    (release/'SHA256SUMS.txt').write_text(hashlib.sha256(exe.read_bytes()).hexdigest()+'  FotoSfoltimento.exe\n',encoding='ascii')
    (release/'build-dependencies.txt').write_text(subprocess.check_output([sys.executable,'-m','pip','freeze'],text=True),encoding='utf-8')
    shutil.make_archive(str(release),'zip',release)
    print(f'Build verified: {release}.zip')
if __name__=='__main__': main()

