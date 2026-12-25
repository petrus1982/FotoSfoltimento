# Copyright (c) 2026 Pietro Morena. SPDX-License-Identifier: MIT
import unittest,tempfile,shutil,csv
from pathlib import Path
from PIL import Image,ImageDraw
from motore import *

class MotorTest(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.root=Path(self.temp.name).resolve()/'Foto'; self.root.mkdir(); self.db=Path(self.temp.name)/'cache.db'
        self.a=self.root/'originale.png'; self.b=self.root/'duplicato.png'; self.small=self.root/'ridotta.jpg'; self.crop=self.root/'ritaglio.png'
        im=Image.new('RGB',(800,600),'#b2d8ea'); d=ImageDraw.Draw(im); d.rectangle((100,130,570,480),fill='#784a25'); d.ellipse((355,40,690,360),fill='#eeee62'); d.polygon([(0,599),(350,220),(799,599)],fill='#36684a'); im.save(self.a); shutil.copyfile(self.a,self.b); im.resize((400,300)).save(self.small,quality=95); im.crop((80,60,720,540)).save(self.crop)
        (self.root/'rotto.jpg').write_bytes(b'Not a photo');
        Image.new('RGB',(300,300),'red').save(self.root/'altro.png')
    def tearDown(self): self.temp.cleanup()
    def scan(self): return scan(self.root,self.db,lambda:None,lambda *x:None,5,True)
    def test_scan_resume_and_report(self):
        total,cached,bad,w=self.scan(); self.assertEqual((total,cached,bad),(6,0,1)); self.assertEqual(self.scan()[1],6)
        c=dbopen(self.db); exact=pair_rows(c,'exact'); self.assertEqual(len(exact),1); self.assertEqual({exact[0]['a'],exact[0]['b']},{str(self.a),str(self.b)})
        visual=pair_rows(c,'visual'); self.assertTrue(any(str(self.small) in (r['a'],r['b']) for r in visual)); crops=pair_rows(c,'crop'); self.assertTrue(any(str(self.crop) in (r['a'],r['b']) for r in crops)); report=Path(self.temp.name)/'report.csv'; export_report(c,report); self.assertIn('Non leggibile',report.read_text(encoding='utf-8-sig')); c.close()
    def test_move_restore_and_collision(self):
        self.scan(); c=dbopen(self.db); r=pair_rows(c,'exact')[0]; dest=Path(quarantine(self.root,c,r['b'],'exact',r['a'])); self.assertTrue(dest.exists()); self.assertFalse(Path(r['b']).exists()); self.assertTrue(Path(r['a']).exists()); mid=c.execute('SELECT id FROM moves').fetchone()[0]
        Path(r['b']).write_bytes(b'occupied'); self.assertRaises(FileExistsError,restore,self.root,c,mid); self.assertEqual(Path(r['b']).read_bytes(),b'occupied'); Path(r['b']).unlink(); restore(self.root,c,mid); self.assertEqual(signature(r['a']),signature(r['b'])); self.assertFalse(dest.exists()); c.close()
    def test_changed_source_refused(self):
        self.scan(); c=dbopen(self.db); r=pair_rows(c,'exact')[0]; Path(r['b']).write_bytes(b'changed'); self.assertRaises(ValueError,quarantine,self.root,c,r['b'],'exact',r['a']); self.assertTrue(Path(r['b']).exists()); c.close()
    def test_changed_keeper_refused(self):
        self.scan(); c=dbopen(self.db); r=pair_rows(c,'exact')[0]; Path(r['a']).write_bytes(b'changed'); self.assertRaises(ValueError,quarantine,self.root,c,r['b'],'exact',r['a']); self.assertTrue(Path(r['b']).exists()); c.close()
    def test_interruption(self):
        n=0
        def check():
            nonlocal n; n+=1
            if n>15: raise Stop()
        self.assertRaises(Stop,scan,self.root,self.db,check,lambda *x:None); self.assertEqual(self.scan()[0],6)
    def test_visual_move_and_keeper_guard(self):
        self.scan(); c=dbopen(self.db)
        r=pair_rows(c,'visual')[0]
        self.assertTrue(Path(r['a']).exists()); self.assertNotEqual(signature(r['a']),signature(r['b']))
        self.assertRaises(ValueError,quarantine,self.root,c,r['b'],'exact',r['a'])
        dest=Path(quarantine(self.root,c,r['b'],'visual',r['a']))
        self.assertTrue(dest.exists()); self.assertTrue(Path(r['a']).exists())
        mid=c.execute('SELECT id FROM moves').fetchone()[0]; restore(self.root,c,mid)
        Path(r['a']).write_bytes(b'changed')
        self.assertRaises(ValueError,quarantine,self.root,c,r['b'],'visual',r['a'])
        self.assertTrue(Path(r['b']).exists()); c.close()
    def test_quarantine_excluded(self):
        self.scan(); c=dbopen(self.db); r=pair_rows(c,'exact')[0]; quarantine(self.root,c,r['b'],'exact',r['a']); c.close(); self.assertEqual(self.scan()[0],5)

class BulkTest(unittest.TestCase):
    def row(self,a,b,kind='visual',**kw): return dict(a=a,b=b,kind=kind,**kw)
    def test_exact_priority_and_protected_reference(self):
        rows=[self.row('a','b','exact'),self.row('b','c'),self.row('z','a','crop'),self.row('a','d'),self.row('a','b','crop')]
        jobs,skipped=plan_bulk(rows,lambda _:True)
        self.assertEqual(set(j[0] for j in jobs),{'b','d'})
        self.assertEqual(skipped,3)
        self.assertFalse(set(j[0] for j in jobs)&set(j[1] for j in jobs))
    def test_large_selection(self):
        rows=[self.row('keeper',f'candidate{i}','exact') for i in range(30000)]
        jobs,skipped=plan_bulk(rows,lambda _:True)
        self.assertEqual((len(jobs),skipped),(30000,0))
    def test_nonreadable_and_notes(self):
        rows=[self.row('bad','','error',unreadable=1,sha='hash'),self.row('note','','error',unreadable=0,sha='hash'),self.row('inaccessible','','error',unreadable=1,sha='')]
        jobs,skipped=plan_bulk(rows,lambda _:True)
        self.assertEqual(jobs,[('bad',None,'error')]); self.assertEqual(skipped,2)
    def test_missing_reference_and_duplicate_result(self):
        rows=[self.row('missing','b'),self.row('a','b'),self.row('a','b','crop')]
        jobs,skipped=plan_bulk(rows,lambda p:p!='missing')
        self.assertEqual(jobs,[('b','a','visual')]); self.assertEqual(skipped,2)
    @unittest.skipUnless(__import__("sys").platform=="win32", "Windows desktop application module required")
    def test_selection_across_pages(self):
        from FotoSfoltimento import App
        class Tree:
            def __init__(self): self.ids=tuple(map(str,range(300))); self.sel=()
            def get_children(self): return self.ids
            def selection(self): return self.sel
            def selection_set(self,ids): self.sel=tuple(ids)
            def selection_remove(self,ids): self.sel=()
        class Label:
            def set(self,v): self.value=v
        class Fake:
            update_selection_label=App.update_selection_label
            sync_selection=App.sync_selection
            select_all=App.select_all
            select_none=App.select_none
            selected_rows=App.selected_rows
            def clear_preview(self): pass
        f=Fake(); f.tree=Tree(); f.selectioninfo=Label(); f.selected_indices=set(); f.rows=list(range(30000)); f.busy=False
        f.select_all(); self.assertEqual(len(f.selected_rows()),30000)
        f.tree.ids=tuple(map(str,range(300,600))); f.tree.selection_set(f.tree.ids)
        f.tree.selection_set(f.tree.ids[1:]); self.assertEqual(len(f.selected_rows()),29999); self.assertNotIn(300,f.selected_indices)
        f.select_none(); self.assertEqual(f.selected_rows(),[])

if __name__=='__main__': unittest.main(verbosity=2)

