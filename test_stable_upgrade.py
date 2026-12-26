"""Synthetic old schema and stable user data, never personal photos."""
import hashlib,json,os,sqlite3,tempfile,unittest
from pathlib import Path
from contextlib import closing
from unittest.mock import patch
from motore import dbopen, cache_path, restore, walk, QUAR, QUAR_DIRS
from platform_support import data_directory

class StableUpgradeTest(unittest.TestCase):
    def test_old_schema_and_quarantine(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d).resolve()/"photos";root.mkdir()
            base=data_directory("win32",{"LOCALAPPDATA":d});base.mkdir()
            prefs=base/"preferenze.json";prefs.write_text('{"language":"en","theme":"dark","custom":"keep"}',encoding="utf-8")
            preview=Path(d)/"FotoSfoltimento-dev";preview.mkdir()
            preview_prefs=preview/"preferenze.json";preview_prefs.write_text('{"language":"it"}',encoding="utf-8")
            old=cache_path(root,base); original=root/"original.jpg"
            saved=root/"FotoSfoltimento_Quarantena"/"oldmove"/"foto"/original.name
            saved.parent.mkdir(parents=True);saved.write_bytes(b"synthetic old photo")
            dev=root/"FotoSfoltimento_Quarantena_dev"/"preview.jpg";dev.parent.mkdir();dev.write_bytes(b"preview-only")
            digest=hashlib.sha256(saved.read_bytes()).hexdigest()
            with closing(sqlite3.connect(old)) as c:
                c.executescript("""CREATE TABLE files(path TEXT PRIMARY KEY, size INTEGER, mtime INTEGER, sha TEXT, w INTEGER, h INTEGER, fmt TEXT, features TEXT, note TEXT, seen INTEGER, version INTEGER);
                CREATE TABLE pairs(a TEXT,b TEXT,kind TEXT,d INTEGER,details TEXT,PRIMARY KEY(a,b,kind));
                CREATE TABLE moves(id TEXT PRIMARY KEY,source TEXT,dest TEXT,sha TEXT,status TEXT,at TEXT,reason TEXT);
                CREATE TABLE meta(k TEXT PRIMARY KEY,v TEXT);""")
                c.execute("INSERT INTO moves VALUES(?,?,?,?,?,?,?)",("oldmove",str(original),str(saved),digest,"moved","2026-12-24","exact"))
                c.execute("INSERT INTO meta VALUES('legacy','keep')")
                c.commit()
            self.assertEqual(QUAR,"FotoSfoltimento_Quarantena")
            self.assertEqual(list(walk(root,lambda e:None)),[])
            c=dbopen(old)
            try:
                self.assertEqual(c.execute("SELECT v FROM meta WHERE k='legacy'").fetchone()[0],"keep")
                self.assertEqual(c.execute("SELECT status FROM moves").fetchone()[0],"moved")
                restore(root,c,"oldmove")
                self.assertEqual(hashlib.sha256(original.read_bytes()).hexdigest(),digest)
                self.assertEqual(c.execute("SELECT status FROM moves").fetchone()[0],"restored")
                self.assertEqual(c.execute("SELECT COUNT(*) FROM quality_metrics").fetchone()[0],0)
            finally:c.close()
            self.assertEqual(dev.read_bytes(),b"preview-only")
            self.assertEqual(json.loads(prefs.read_text(encoding="utf-8"))["custom"],"keep")
            self.assertEqual(json.loads(preview_prefs.read_text(encoding="utf-8"))["language"],"it")
    @unittest.skipUnless(os.name=="nt","Windows preference boundary")
    def test_stable_preference_file(self):
        with tempfile.TemporaryDirectory() as d:
            import FotoSfoltimento as app
            base=data_directory("win32",{"LOCALAPPDATA":d});base.mkdir()
            p=base/"preferenze.json";p.write_text('{"language":"en","theme":"dark","custom":"keep"}',encoding="utf-8")
            with patch.object(app,"BASE",base):
                data=app.load_preferences()
                self.assertEqual((data["language"],data["theme"]),("en","dark"))
                data["ui_scale"]=125;app.save_preferences(data)
                self.assertEqual(app.load_preferences()["custom"],"keep")
