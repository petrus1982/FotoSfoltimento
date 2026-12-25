"""Synthetic regression suite; no personal photograph or network used."""
import hashlib,json,os,tempfile,time,unittest,sys
from pathlib import Path
from unittest.mock import patch
from PIL import Image,ImageDraw,ImageFilter
from photo_tools import measure_quality,comparison_image,similarity_groups,advanced_filter,normalize_roots,export_pdf,recommendation_key
from motore import dbopen,scan,cache_path,pair_rows,quarantine,restore,plan_bulk,signature,VERSION
from dashboard_ui import THEMES,filter_rows
from i18n import set_language,tr
from update_check import check_release

def fixture(folder):
    folder.mkdir();a=folder/'a.png';b=folder/'b.png';dark=folder/'dark.png';bright=folder/'bright.png'
    im=Image.new('RGB',(180,120),'lightblue');draw=ImageDraw.Draw(im);draw.ellipse((25,20,115,100),fill='red');draw.rectangle((150,5,170,75),fill='green');im.save(a);b.write_bytes(a.read_bytes());Image.new('RGB',(180,120),'black').save(dark);Image.new('RGB',(180,120),'white').save(bright)
    return a,b,dark,bright

class DashboardTests(unittest.TestCase):
    def setUp(self):self.temp=tempfile.TemporaryDirectory();self.base=Path(self.temp.name).resolve();self.root=self.base/'photos';self.paths=fixture(self.root);self.db=cache_path(self.root,self.base);self.hashes={p:signature(p) for p in self.paths}
    def tearDown(self):
        for p,h in self.hashes.items():self.assertEqual(signature(p),h)
        self.temp.cleanup()
    def scan(self):return scan(self.root,self.db,lambda:None,lambda *a:None,crops=False)
    def test_exposure(self):
        self.assertIn('dark',measure_quality(Image.new('RGB',(100,100),'black'))['flags']);self.assertIn('bright',measure_quality(Image.new('RGB',(100,100),'white'))['flags'])
    def test_comparison(self):
        a=Image.new('RGB',(80,80),'red');b=Image.new('RGB',(80,80),'blue');out=comparison_image(a,b,.5,1,(80,80));self.assertEqual(out.getpixel((5,40)),(255,0,0));self.assertEqual(out.getpixel((75,40)),(0,0,255));self.assertEqual(comparison_image(a,b,0,1,(80,80)).getpixel((5,40)),(0,0,255));self.assertEqual(comparison_image(a,b,1,1,(80,80)).getpixel((75,40)),(255,0,0))
    def test_groups_and_filter(self):
        rows=[dict(a='a.jpg',b='b.jpg',kind='visual'),dict(a='b.jpg',b='c.png',kind='crop'),dict(a='x.png',b='y.png',kind='exact')]
        self.assertEqual(similarity_groups(rows),[['a.jpg','b.jpg','c.png'],['x.png','y.png']]);self.assertEqual(advanced_filter(rows,'type:visual ext:jpg'),rows[:1]);self.assertEqual(filter_rows(rows,'x.png'),rows[2:])
    def test_scan_cache_quality_and_quarantine(self):
        self.assertEqual(self.scan()[0],4);self.assertEqual(self.scan()[1],4)
        c=dbopen(self.db)
        try:
            q={Path(r['path']).name:json.loads(r['metrics']) for r in c.execute('SELECT * FROM quality_metrics')};self.assertIn('dark',q['dark.png']['flags']);self.assertIn('bright',q['bright.png']['flags'])
            rows=[dict(r) for r in pair_rows(c,'exact')];self.assertEqual(len(rows),1);jobs,_=plan_bulk(rows);self.assertEqual(len(jobs),1);src,keep,kind=jobs[0]
            dest=quarantine(self.root,c,src,kind,keep);self.assertFalse(Path(src).exists());self.assertEqual(signature(dest),self.hashes[Path(src)])
            mid=c.execute('SELECT id FROM moves').fetchone()[0];restore(self.root,c,mid);self.assertTrue(Path(src).is_file());self.assertEqual(plan_bulk([dict(a=str(self.paths[2]),b='',kind='quality')])[0],[])
        finally:c.close()
    def test_exact_hash_decode_reuse(self):
        from motore import describe
        with patch('motore.describe',wraps=describe) as decode:
            self.assertEqual(self.scan()[0],4)
            self.assertEqual(decode.call_count,3)
            decode.reset_mock()
            self.assertEqual(scan(self.root,self.db,lambda:None,lambda *a:None,crops=False,force=True)[1],0)
            self.assertEqual(decode.call_count,3)
        c=dbopen(self.db)
        try:self.assertEqual(len(list(pair_rows(c,'exact'))),1)
        finally:c.close()
    def test_old_cache_migration(self):
        self.scan();c=dbopen(self.db);c.execute('UPDATE files SET version=1');c.execute('DELETE FROM quality_metrics');c.commit();c.close();self.assertEqual(self.scan()[1],0)
        c=dbopen(self.db);self.assertEqual(c.execute('SELECT count(*) FROM quality_metrics').fetchone()[0],4);c.close()
    def test_pdf_report_no_overwrite(self):
        self.scan();c=dbopen(self.db);p=self.base/'report.pdf'
        try:export_pdf(c,p);self.assertTrue(p.read_bytes().startswith(b'%PDF-'));original=p.read_bytes();self.assertRaises(FileExistsError,export_pdf,c,p);self.assertEqual(original,p.read_bytes())
        finally:c.close()
    def test_multiple_archives(self):
        other=self.base/'other';fixture(other);roots=normalize_roots([self.root,other,self.root]);self.assertEqual(len(roots),2)
        nested=self.root/'nested';nested.mkdir();self.assertRaises(ValueError,normalize_roots,[self.root,nested]);self.assertEqual(scan(other,cache_path(other,self.base),lambda:None,lambda *a:None,crops=False)[0],4)
    def test_recommendation_is_advisory(self):
        a=dict(path='a',w=90,h=90,size=30);b=dict(path='b',w=90,h=90,size=40);self.assertGreater(recommendation_key(a,{'b':{'flags':['dark']}}),recommendation_key(b,{'b':{'flags':['dark']}}))
    def test_bilingual(self):
        set_language('en');self.assertEqual(tr('Confronto scorrevole…'),'Wipe comparison…');self.assertEqual(tr('Possibile sfocatura'),'Possible blur');self.assertEqual(tr('Trascina cartelle o fotografie qui'),'Drop folders or photos here');set_language('it');self.assertEqual(set(THEMES),{'light','dark'})
    def test_update_mock(self):
        class R:
            def __enter__(self):return self
            def __exit__(self,*args):pass
            def geturl(self):return 'https://api.github.com/repos/petrus1982/FotoSfoltimento/releases/latest'
            def read(self,n):return b'{"tag_name":"v3.0.0","draft":false,"prerelease":false}'
        self.assertFalse(check_release('FotoSfoltimento','3.1.0-dev',lambda *a,**k:R())['newer'])

@unittest.skipUnless(sys.platform=='win32','Windows desktop required')
class DashboardWindowsGUI(unittest.TestCase):
    def test_dashboard_window(self):
        with tempfile.TemporaryDirectory() as d,patch.dict(os.environ,{'LOCALAPPDATA':d}):
            from FotoSfoltimento import App
            with patch('FotoSfoltimento.BASE',Path(d)):
                root=Path(d).resolve()/'photos';fixture(root);db=cache_path(root,Path(d));scan(root,db,lambda:None,lambda *a:None,crops=False)
                app=App()
                try:
                    app.update();app.set_root(root);self.assertEqual(app.db,db);app.navigate('results');app.update();self.assertEqual(app.summary['exact'].get(),'1');app.apply_theme('dark');self.assertEqual(app.appearance,'dark');app.apply_theme('light');self.assertEqual(app.appearance,'light')
                    iid=app.tree.get_children()[0];app.tree.selection_set(iid);app.tree.focus(iid);app.selected();app.update();self.assertTrue(all(x is not None for x in app.preview_images));self.assertEqual(str(app.preview),str(app.panes.panes()[0]));app.select_all();self.assertGreater(len(app.selected_indices),0);app.select_none();self.assertFalse(app.selected_indices)
                finally:app.destroy()
    def test_scaled_english_window(self):
        with tempfile.TemporaryDirectory() as d,patch.dict(os.environ,{'LOCALAPPDATA':d}):
            from FotoSfoltimento import App
            with patch('FotoSfoltimento.BASE',Path(d)):
                (Path(d)/'preferenze.json').write_text(json.dumps({'ui_scale':150,'theme':'dark','language':'en'}),encoding='utf-8')
                app=App()
                try:
                    app.update();self.assertEqual(app.ui_scale,150);self.assertEqual(app.appearance,'dark')
                    self.assertTrue(app.file_drop.active);self.assertEqual(app.drop_hint.cget('text'),'Drop folders or photos here')
                    self.assertTrue(app.bind('<F6>'));self.assertTrue(app.bind('<Control-l>'))
                    app.navigate('settings');app.update();self.assertTrue(app.scale_box.winfo_ismapped())
                finally:app.destroy();set_language('it')
if __name__=='__main__':unittest.main()
