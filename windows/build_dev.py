"""Compile and check unsigned final-version packages on disposable Windows CI."""
import hashlib,json,os,shutil,struct,subprocess,sys,tempfile,urllib.request,zipfile
from pathlib import Path
from uninstall_manifest import generate

ROOT=Path(__file__).resolve().parents[1]
NAME='FotoSfoltimento_3.1.0_Windows_x64'
NSIS_URL='https://downloads.sourceforge.net/project/nsis/NSIS%203/3.11/nsis-3.11.zip'
NSIS_SHA='c7d27f780ddb6cffb4730138cd1591e841f4b7edb155856901cdf5f214394fa1'

def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def manifest(p):
    return {f.relative_to(p).as_posix():digest(f) for f in p.rglob('*') if f.is_file()}
def run(args,cwd=ROOT):
    subprocess.run([str(x) for x in args],cwd=cwd,check=True,timeout=900)
def pe(p):
    b=p.read_bytes()
    off=struct.unpack_from('<I',b,0x3c)[0]
    assert b[:2]==b'MZ' and b[off:off+4]==b'PE\0\0'
    assert '3.1.0'.encode('utf-16le') in b
def main():
    if os.name!='nt':raise SystemExit('Windows required')
    run([sys.executable,'build_windows.py'])
    payload=ROOT/'release'/NAME
    exe=payload/'FotoSfoltimento.exe';pe(exe)
    qa=payload/'gui-test.json';run([exe,'--gui-test',qa]);assert json.loads(qa.read_text(encoding='utf-8'))['passed']
    with tempfile.TemporaryDirectory() as tmp:
        work=Path(tmp).resolve();nsis_zip=work/'nsis.zip'
        with urllib.request.urlopen(NSIS_URL,timeout=180) as r,nsis_zip.open('wb') as f:shutil.copyfileobj(r,f)
        assert digest(nsis_zip)==NSIS_SHA
        with zipfile.ZipFile(nsis_zip) as z:
            for entry in z.infolist():
                assert entry.filename.startswith('nsis-3.11/')
                parts=entry.filename[len('nsis-3.11/'):].rstrip('/').split('/')
                if parts==['']:continue
                assert all(x not in ('','.','..') and '\\' not in x and ':' not in x for x in parts)
                target=work/'nsis'/Path(*parts)
                if entry.is_dir():target.mkdir(parents=True,exist_ok=True)
                else:
                    target.parent.mkdir(parents=True,exist_ok=True)
                    with z.open(entry) as src,target.open('wb') as dst:shutil.copyfileobj(src,dst)
        for notice in (work/'nsis').glob('*'):
            if notice.is_file() and any(x in notice.name.lower() for x in ('license','copying','notice')):shutil.copy2(notice,payload/'third_party_licenses'/('NSIS-'+notice.name))
        setup=ROOT/'release'/(NAME+'_Setup_unsigned.exe')
        generate(payload,ROOT/'windows'/'uninstall_payload.nsh')
        run([work/'nsis'/'makensis.exe','/INPUTCHARSET','UTF8','/DPAYLOAD='+str(payload),'/DOUTPUT='+str(setup),'dev_installer.nsi'],ROOT/'windows')
        pe(setup)
        portable=Path(shutil.make_archive(str(ROOT/'release'/(NAME+'_Portable_unsigned')),'zip',payload))
        expected=manifest(payload)
        with zipfile.ZipFile(portable) as z:
            assert z.testzip() is None
            assert {e.filename for e in z.infolist() if not e.is_dir()}==set(expected)
            for name,h in expected.items():
                with z.open(name) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==h,name
        installed=work/'installed';run([setup,'/S','/D='+str(installed)])
        actual=manifest(installed)
        assert all(actual.get(k)==v for k,v in expected.items())
        assert set(actual)-set(expected)=={'FotoSfoltimento.install-marker','Uninstall.exe'}
        preserve=installed/'user-preserved.txt';preserve.write_text('keep',encoding='utf-8')
        run([installed/'FotoSfoltimento.exe','--self-test',work/'installed-self-test.json'])
        assert json.loads((work/'installed-self-test.json').read_text(encoding='utf-8'))['passed']
        # Reinstall using the stable marker/identity; retain unknown files and user data.
        stable_data=work/'localappdata'/'FotoSfoltimento';stable_data.mkdir(parents=True)
        prefs=stable_data/'preferenze.json';prefs.write_text('{"language":"en","theme":"dark","custom":"keep"}',encoding='utf-8')
        preview=stable_data.with_name('FotoSfoltimento-dev');preview.mkdir();preview_file=preview/'preferenze.json';preview_file.write_text('{"language":"it"}',encoding='utf-8')
        old_env=os.environ.get('LOCALAPPDATA')
        try:
            os.environ['LOCALAPPDATA']=str(stable_data.parent)
            run([setup,'/S','/D='+str(installed)])
            assert preserve.read_text(encoding='utf-8')=='keep'
            assert json.loads(prefs.read_text(encoding='utf-8'))=={'language':'en','theme':'dark','custom':'keep'}
            assert json.loads(preview_file.read_text(encoding='utf-8'))=={'language':'it'}
        finally:
            if old_env is None:os.environ.pop('LOCALAPPDATA',None)
            else:os.environ['LOCALAPPDATA']=old_env
        run([installed/'Uninstall.exe','/S','_?='+str(installed)])
        assert preserve.read_text(encoding='utf-8')=='keep' and not (installed/'FotoSfoltimento.exe').exists()
    report='\n'.join(f'{digest(p)}  {p.name}' for p in (setup,portable))
    print(f'Portable and installed payload: {len(expected)} verified files. Frozen GUI, install/uninstall and preservation passed.\n{report}',flush=True)
    (ROOT/'release'/'SHA256-rc.txt').write_text(report+'\n',encoding='utf-8')
    if os.environ.get('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'],'a',encoding='utf-8') as f:f.write('## Final-version build verified (not published)\n\n```text\n'+report+'\n```\n')
if __name__=='__main__':main()
