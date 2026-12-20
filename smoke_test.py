# Copyright (c) 2026 Pietro Morena. SPDX-License-Identifier: MIT
"""Non-interactive self-test for the source and frozen Windows executable."""
from pathlib import Path
import tempfile, json, shutil, traceback
from PIL import Image, ImageDraw
from motore import scan, dbopen, pair_rows, quarantine, restore, export_report
from i18n import tr,set_language

def run_self_test(output):
    result={'version':'2.0.0','passed':False}
    try:
        with tempfile.TemporaryDirectory() as d:
            base=Path(d); root=base/'photos'; root.mkdir(); db=base/'test.db'
            im=Image.new('RGB',(480,360),'white'); draw=ImageDraw.Draw(im)
            draw.rectangle((30,70,250,280),fill='navy'); draw.ellipse((230,70,420,310),fill='orange')
            im.save(root/'a.png'); shutil.copyfile(root/'a.png',root/'b.png')
            im.resize((240,180)).save(root/'c.jpg')
            total,_,bad,_=scan(root,db,lambda:None,lambda *x:None)
            assert total==3 and bad==0
            c=dbopen(db)
            try:
                pair=pair_rows(c,'exact')[0]
                dest=Path(quarantine(root,c,pair['b'],'exact',pair['a']))
                assert dest.exists() and Path(pair['a']).exists()
                restore(root,c,c.execute('SELECT id FROM moves').fetchone()[0])
                assert Path(pair['b']).exists()
                set_language('en'); export_report(c,base/'r.csv')
                assert 'Suggested / original photo' in (base/'r.csv').read_text(encoding='utf-8-sig')
                assert tr('Seleziona tutti (tutte le pagine)')=='Select all (all pages)'
                set_language('it'); assert tr('Pausa')=='Pausa'
            finally: c.close()
        result['passed']=True
    except Exception: result['error']=traceback.format_exc()
    Path(output).write_text(json.dumps(result,indent=2),encoding='utf-8')
    return 0 if result['passed'] else 1
