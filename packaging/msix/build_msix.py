# Copyright (c) 2026 Pietro Morena. SPDX-License-Identifier: MIT
"""Build a Windows 11 x64 MSIX from a freshly verified portable build."""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from xml.etree import ElementTree as ET
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[2]
F = 'http://schemas.microsoft.com/appx/manifest/foundation/windows10'
U = 'http://schemas.microsoft.com/appx/manifest/uap/windows10'
R = 'http://schemas.microsoft.com/appx/manifest/foundation/windows10/restrictedcapabilities'
U10 = 'http://schemas.microsoft.com/appx/manifest/uap/windows10/10'
for prefix, uri in [('', F), ('uap', U), ('rescap', R), ('uap10', U10)]:
    ET.register_namespace(prefix, uri)

def tag(ns, name):
    return '{' + ns + '}' + name

def manifest(name, publisher, publisher_display, version):
    p = ET.Element(tag(F, 'Package'), {'IgnorableNamespaces': 'uap rescap uap10'})
    def add(parent, key, text=None, ns=F, **attrs):
        el = ET.SubElement(parent, tag(ns, key), attrs)
        el.text = text
        return el
    add(p, 'Identity', Name=name, Publisher=publisher, Version=version, ProcessorArchitecture='x64')
    props = add(p, 'Properties')
    add(props, 'DisplayName', 'FotoSfoltimento')
    add(props, 'PublisherDisplayName', publisher_display)
    add(props, 'Logo', 'Assets\\StoreLogo.png')
    deps = add(p, 'Dependencies')
    add(deps, 'TargetDeviceFamily', Name='Windows.Desktop', MinVersion='10.0.22000.0', MaxVersionTested='10.0.26100.0')
    resources = add(p, 'Resources')
    for lang in ['en-US', 'it-IT']:
        add(resources, 'Resource', Language=lang)
    apps = add(p, 'Applications')
    app = add(apps, 'Application', Id='FotoSfoltimento', Executable='FotoSfoltimento.exe',
              **{tag(U10, 'RuntimeBehavior'): 'win32App', tag(U10, 'TrustLevel'): 'mediumIL'})
    visual = add(app, 'VisualElements', ns=U, DisplayName='FotoSfoltimento', Description='Find and safely quarantine duplicate photos',
                 BackgroundColor='transparent', Square150x150Logo='Assets\\Square150x150Logo.png', Square44x44Logo='Assets\\Square44x44Logo.png')
    add(visual, 'DefaultTile', ns=U, Wide310x150Logo='Assets\\Wide310x150Logo.png')
    caps = add(p, 'Capabilities')
    add(caps, 'Capability', ns=R, Name='runFullTrust')
    return ET.tostring(p, encoding='utf-8', xml_declaration=True)

def graphics(folder):
    folder.mkdir()
    with Image.open(ROOT / 'assets/logo.png') as im:
        im = im.convert('RGBA')
        for filename, size in [('StoreLogo.png',(50,50)),('Square150x150Logo.png',(150,150)),
                               ('Square44x44Logo.png',(44,44)),('Wide310x150Logo.png',(310,150))]:
            canvas = Image.new('RGBA', size, (0,0,0,0))
            art = ImageOps.contain(im, (round(size[0]*.85),round(size[1]*.85)), Image.Resampling.LANCZOS)
            canvas.alpha_composite(art, ((size[0]-art.width)//2,(size[1]-art.height)//2))
            canvas.save(folder / filename)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def sdk():
    import os
    root = Path(os.environ.get('ProgramFiles(x86)', r'C:\Program Files (x86)')) / 'Windows Kits/10/bin'
    tools = sorted(root.glob('*/x64/makeappx.exe'), key=lambda p: tuple(int(x) for x in p.parent.parent.name.split('.')), reverse=True)
    if not tools: raise SystemExit('Windows SDK MakeAppx.exe not found.')
    return tools[0]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True, help='Verified Windows release directory')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--version', default='3.0.0.0')
    parser.add_argument('--identity')
    parser.add_argument('--publisher')
    parser.add_argument('--publisher-display')
    parser.add_argument('--development', action='store_true', help='Provisional identity; not for submission or distribution')
    a = parser.parse_args()
    if a.development:
        if any([a.identity,a.publisher,a.publisher_display]): parser.error('Development identity is fixed.')
        name,publisher,display='PietroMorena.FotoSfoltimento.Dev','CN=FotoSfoltimento-Development','Pietro Morena (development)'
    else:
        if not all([a.identity,a.publisher,a.publisher_display]): parser.error('Enter all three exact values from Partner Center Product identity.')
        name,publisher,display=a.identity,a.publisher,a.publisher_display
        if name.endswith('.Dev') or publisher=='CN=FotoSfoltimento-Development': parser.error('Development identity is not for Store submission.')
    if not re.fullmatch(r'[A-Za-z0-9.-]{3,50}', name): parser.error('Invalid package name')
    if not re.fullmatch(r'\d+\.\d+\.\d+\.0',a.version) or any(int(i)>65535 for i in a.version.split('.')): parser.error('Invalid Store version')
    src=a.source.resolve(); out=a.output.resolve()
    out.parent.mkdir(parents=True,exist_ok=True)
    exe=src/'FotoSfoltimento.exe'
    if not exe.is_file() or sha(exe)!=(src/'SHA256SUMS.txt').read_text(encoding='ascii').split()[0]:
        raise SystemExit('Missing or inconsistent executable digest')
    if not json.loads((src/'self-test.json').read_text())['passed']: raise SystemExit('Self-test failed')
    makeappx=sdk()
    with tempfile.TemporaryDirectory() as tmp:
        stage=Path(tmp)/'stage'; stage.mkdir()
        for filename in ['FotoSfoltimento.exe','LICENSE','THIRD_PARTY_NOTICES.md','Manuale_User_Guide.pdf','README.md','DASHBOARD_3.0.md']:
            shutil.copy2(src/filename, stage/filename)
        shutil.copytree(src/'third_party_licenses',stage/'third_party_licenses')
        (stage/'AppxManifest.xml').write_bytes(manifest(name,publisher,display,a.version))
        graphics(stage/'Assets')
        subprocess.run([str(makeappx),'pack','/d',str(stage),'/p',str(out),'/o'],check=True)
        unpack=Path(tmp)/'unpack'
        subprocess.run([str(makeappx),'unpack','/p',str(out),'/d',str(unpack),'/o'],check=True)
        if sha(unpack/'FotoSfoltimento.exe')!=sha(exe): raise SystemExit('MSIX executable digest mismatch')
        identity=ET.parse(unpack/'AppxManifest.xml').getroot().find(tag(F,'Identity'))
        if identity.attrib != {'Name':name,'Publisher':publisher,'Version':a.version,'ProcessorArchitecture':'x64'}:
            raise SystemExit('Unexpected package identity')
        if not (unpack/'AppxBlockMap.xml').is_file(): raise SystemExit('Missing block map')
    out.with_suffix(out.suffix+'.sha256').write_text(sha(out)+'  '+out.name+'\n',encoding='ascii')
    print(f'Validated MSIX structure and executable hash: {out.name} (development={a.development})')

if __name__ == '__main__':
    main()
