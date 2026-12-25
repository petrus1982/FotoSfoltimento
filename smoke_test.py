# Copyright (c) 2026 Pietro Morena. SPDX-License-Identifier: MIT
"""Non-interactive self-test for the source and frozen executable."""
from pathlib import Path
import tempfile, json, shutil, traceback
from PIL import Image, ImageDraw
from motore import scan, dbopen, pair_rows, quarantine, restore, export_report
from i18n import tr,set_language
from platform_support import APP_VERSION

def run_self_test(output):
    result={'version':APP_VERSION,'passed':False}
    try:
        with tempfile.TemporaryDirectory() as d:
            base=Path(d).resolve(); root=base/'photos'; root.mkdir(); db=base/'test.db'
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

def run_gui_test(output):
    """Drive the real Tk dashboard on an isolated synthetic archive."""
    import time
    from unittest.mock import patch
    import FotoSfoltimento as app_module
    result = {"version": APP_VERSION, "passed": False, "checks":[]}
    app = None
    original_base = app_module.BASE
    def wait_done(app):
        limit=time.monotonic()+45
        while app.busy and time.monotonic()<limit:
            app.update();time.sleep(.02)
        app.update()
        assert not app.busy, "Background operation timed out"
    try:
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp).resolve();app_module.BASE=base
            for lang in ("it", "en"):
                root=base/("photos-"+lang);root.mkdir()
                im=Image.new("RGB",(640,360),"ivory");draw=ImageDraw.Draw(im);draw.rectangle((30,30,440,280),fill="navy");draw.ellipse((300,80,600,340),fill="orange")
                im.save(root/"a.png");shutil.copyfile(root/"a.png",root/"b.png")
                app_module.save_preferences({"language":lang,"theme":"light"})
                app=app_module.App();app.update_idletasks();app.update()
                assert app.winfo_exists() and app.language_choice.get()==("Italiano" if lang=="it" else "English")
                assert app.active_page=="home" and app.theme=="light"
                app.apply_theme("dark",True);app.update();assert app.theme=="dark" and app_module.load_preferences()["theme"]=="dark"
                app.apply_theme("light",True);app.update();assert app.theme=="light"
                result["checks"].append(lang+":startup-and-theme")
                guide=app.show_guide();guide.update();
                try:
                    contents=next(w for w in guide.winfo_children()[0].winfo_children() if w.winfo_class()=='Text').get('1.0','end')
                    assert ('PRIMA SCANSIONE' if lang=='it' else 'FIRST SCAN') in contents
                finally:guide.destroy()
                with patch.object(app_module.messagebox,"askyesno",return_value=True),patch.object(app_module.messagebox,"showinfo"),patch.object(app_module.messagebox,"showerror") as errors,patch.object(app_module.messagebox,"showwarning"):
                    app.navigate("scan");app.set_root(root);app.start();wait_done(app)
                    assert app.complete and app.summary["files"].get()=="2", "Scan failed"
                    app.navigate("results");app.update()
                    assert len(app.rows)==1 and app.rows[0]["kind"]=="exact"
                    app.select_all();app.update();assert len(app.selected_rows())==1
                    app.search.set("not-found");app.apply_search();app.update();assert not app.rows
                    app.search.set("");app.apply_search();app.update();assert len(app.rows)==1
                    app.grid_view.set(True);app.toggle_grid();app.update();assert app.page_size==24 and len(app.gallery_checks)==1
                    app.select_all();app.update();assert len(app.selected_rows())==1
                    app.grid_view.set(False);app.toggle_grid();app.update();assert app.page_size==300
                    app.select_all();app.update();app.bulk_selected();wait_done(app)
                    assert sum(p.is_file() for p in (root/"a.png",root/"b.png"))==1
                    app.navigate("quarantine");app.update();assert len(app.rows)==1 and app.rows[0]["details"]=="moved"
                    app.select_all();app.update();app.restore_selected();wait_done(app)
                    assert all(p.is_file() for p in (root/"a.png",root/"b.png"))
                    app.navigate("history");app.update();assert len(app.rows)==1 and app.rows[0]["details"]=="restored"
                    app.navigate("settings");app.update();assert app.active_page=="settings"
                    assert not errors.called, str(errors.call_args)
                    result["checks"].append(lang+":scan-search-grid-move-restore-history")
                    # Exercise the new cross-archive command in the frozen UI.
                    other=base/("other-"+lang);other.mkdir();shutil.copyfile(root/"a.png",other/"copy.png")
                    from motore import scan,cache_path,signature
                    scan(other,cache_path(other,base),lambda:None,lambda *a:None,crops=False)
                    app.set_root(other);app.set_root(root)
                    before={p:signature(p) for p in (root/"a.png",root/"b.png",other/"copy.png")}
                    report=base/("cross-"+lang+".csv")
                    with patch.object(app_module.filedialog,"asksaveasfilename",return_value=str(report)):
                        app.cross_archives();wait_done(app)
                    assert report.is_file() and len(report.read_text(encoding="utf-8-sig").splitlines())==4
                    assert before=={p:signature(p) for p in before}
                    assert not errors.called, str(errors.call_args)
                    result["checks"].append(lang+":cross-archive-exact-report")
                    # Reset archive list for the next language fixture.
                    app.archives=[];app.preferences["archives"]=[];app.preferences.pop("root",None)
                    app_module.save_preferences(app.preferences)
                app.after_cancel(app.poll_timer);app.destroy();app=None
        result["passed"]=True
    except Exception:
        result["error"]=traceback.format_exc()
    finally:
        if app is not None:
            try:app.after_cancel(app.poll_timer)
            except Exception:pass
            app.destroy()
        app_module.BASE=original_base
        Path(output).write_text(json.dumps(result,indent=2),encoding="utf-8")
    return 0 if result["passed"] else 1

