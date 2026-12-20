# Copyright (c) 2026 Pietro Morena. SPDX-License-Identifier: MIT
import unittest,tempfile
from pathlib import Path
from i18n import tr,set_language
from smoke_test import run_self_test

class LocalizationTest(unittest.TestCase):
    def tearDown(self): set_language('it')
    def test_menu(self):
        set_language('en')
        self.assertEqual(tr('Tutti i confronti'),'All comparisons')
        self.assertEqual(tr('Sposta selezionati in quarantena…'),'Quarantine selected…')
        set_language('it'); self.assertEqual(tr('Tutti i confronti'),'Tutti i confronti')
    def test_dynamic(self):
        set_language('en')
        for it,en in [
            ('30.000 selezionati','30.000 selected'),
            ('1–300 di 30000','1–300 of 30000'),
            ('Ritaglio centrale 80%; dHash 2/64; confronto da verificare','Centered crop 80%; dHash 2/64; review required'),
            ('2 file spostati in quarantena. 1 non spostati.','2 files moved to quarantine. 1 not moved.'),
            ('3 copie identiche trovate','3 exact copies found'),
            ('Ripristinare 30 file selezionati nel percorso originale?','Restore 30 selected files to their original paths?'),
            ('10 da archivio · 2 non leggibili','10 cached · 2 unreadable'),
        ]: self.assertEqual(tr(it),en)
    def test_smoke(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(run_self_test(Path(d)/'result.json'),0)
if __name__=='__main__': unittest.main()
