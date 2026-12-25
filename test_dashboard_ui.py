# Copyright (c) 2026 Pietro Morena. SPDX-License-Identifier: MIT
import unittest
from dashboard_ui import THEMES, fmt_bytes, fmt_int, fmt_duration, filter_rows
from i18n import tr,set_language

class DashboardTest(unittest.TestCase):
    def tearDown(self):set_language('it')
    def test_numeric_localization(self):
        set_language('it')
        self.assertEqual(fmt_int(30000),'30.000')
        self.assertEqual(fmt_bytes(2*1024**3+512*1024**2),'2,5 GB')
        set_language('en')
        self.assertEqual(fmt_int(30000),'30,000')
        self.assertEqual(fmt_bytes(2*1024**3+512*1024**2),'2.5 GB')
        self.assertEqual(fmt_duration(65),'1 min 5 s')
        self.assertEqual(fmt_duration(None),'—')
    def test_theme_keys(self):
        self.assertEqual(set(THEMES['light']),set(THEMES['dark']))
        self.assertNotEqual(THEMES['light']['bg'],THEMES['dark']['bg'])
        for c in THEMES.values():
            self.assertTrue(all(v.startswith('#') and len(v)==7 for v in c.values()))
    def test_filter_non_destructive(self):
        data=[dict(a='Folder/Primo.JPG',b='copy.jpg',kind='exact'),dict(a='Secondo.png',b='other.png',kind='visual')]
        self.assertEqual(len(filter_rows(data,'')),2)
        self.assertEqual(filter_rows(data,'primo'),[data[0]])
        self.assertEqual(filter_rows(data,' OTHER.PNG '),[data[1]])
        self.assertEqual(len(data),2)
    def test_dashboard_translations(self):
        set_language('en')
        for s in ('Panoramica','Scansione','Risultati e confronto','Quarantena','Cronologia','Impostazioni',
                  'Griglia','Chiaro','Scuro','Stato dei file','Foto analizzate','Tempo residuo della fase'):
            self.assertNotEqual(tr(s),s)

class PolishTests(unittest.TestCase):
    def test_theme_text_contrast(self):
        def lum(h):
            rgb=[int(h[i:i+2],16)/255 for i in (1,3,5)]
            return sum(w*(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for w,v in zip((.2126,.7152,.0722),rgb))
        for name,c in THEMES.items():
            for fg,bg in (('text','card'),('muted','bg'),('muted','card'),('accent','nav_active'),('accent','button_text'),('teal','button_text')):
                x,y=sorted((lum(c[fg]),lum(c[bg])))
                self.assertGreaterEqual((y+.05)/(x+.05),4.5,(name,fg,bg))
    def test_bilingual_guide(self):
        from pathlib import Path
        from platform_support import APP_VERSION
        for lang,title in (('IT','PRIMA SCANSIONE'),('EN','FIRST SCAN')):
            text=Path(__file__).with_name(f'GUIDE_DEV_{lang}.txt').read_text(encoding='utf-8')
            self.assertIn(APP_VERSION,text);self.assertIn(title,text);self.assertIn('SHA-256',text)

if __name__=='__main__':unittest.main()
