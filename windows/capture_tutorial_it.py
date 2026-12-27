"""Automated, genuine UI captures of the tagged Windows app; synthetic data only."""
import ctypes, hashlib, json, os, sys, tempfile, time, threading
from pathlib import Path
from PIL import Image, ImageDraw, ImageGrab
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from windows.capture_rc import capture
from tkinter import messagebox
out=Path(sys.argv[1]).resolve();out.mkdir(parents=True,exist_ok=True)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def frame(app,name):capture(app,out/(name+".png"))
def pump(app, predicate, timeout=30):
    end=time.monotonic()+timeout
    while not predicate():
        app.update();time.sleep(.03)
        if time.monotonic()>end:raise RuntimeError("UI timeout")
    app.update()
def main():
    with tempfile.TemporaryDirectory(prefix="FS-tutorial-",dir=os.environ.get("RUNNER_TEMP")) as tmp:
        base=Path(tmp);os.environ["LOCALAPPDATA"]=str(base)
        import FotoSfoltimento as fs
        from platform_support import APP_VERSION
        assert str(APP_VERSION)=="3.1.0",APP_VERSION
        photos=base/"Demo";photos.mkdir()
        for i in range(3):
            im=Image.new("RGB",(960,640),[(112,178,215),(235,179,128),(155,199,177)][i]);d=ImageDraw.Draw(im)
            d.ellipse((680-i*200,64,800-i*200,184),fill=(255,220,130))
            d.polygon([(0,420),(210,150+i*90),(420,440),(650,170),(960,440),(960,640),(0,640)],fill=(62,110+i*18,120))
            d.polygon([(0,540),(260,350),(500,540),(750,400),(960,530),(960,640),(0,640)],fill=(33,90,75))
            d.rectangle((0,580,960,640),fill=(21,70,65))
            p=photos/f"Foto_{i+1}.png";im.save(p)
            if i<2:(photos/f"Foto_{i+1}_copia.png").write_bytes(p.read_bytes())
        backup=base/"Backup";backup.mkdir()
        for p in photos.glob("*.png"):(backup/p.name).write_bytes(p.read_bytes())
        before={p.name:digest(p) for p in photos.glob("*.png")}
        fs.save_preferences({"language":"it","theme":"light"})
        app=fs.App();app.update()
        app.update()
        # Real native dialogs are captured as they are displayed, then acknowledged
        # through Windows messages. No product code is edited.
        u=ctypes.windll.user32
        u.FindWindowW.argtypes=[ctypes.c_wchar_p,ctypes.c_wchar_p];u.FindWindowW.restype=ctypes.c_void_p
        u.PostMessageW.argtypes=[ctypes.c_void_p,ctypes.c_uint,ctypes.c_size_t,ctypes.c_ssize_t];u.PostMessageW.restype=ctypes.c_int
        u.GetDlgItem.argtypes=[ctypes.c_void_p,ctypes.c_int];u.GetDlgItem.restype=ctypes.c_void_p
        u.IsWindow.argtypes=[ctypes.c_void_p];u.IsWindow.restype=ctypes.c_int
        dialogs=[];errors=[]
        original_ask=messagebox.askyesno;original_info=messagebox.showinfo
        def wrapped(original, button, title, msg, *args, **kw):
            number=len(dialogs)+1;dialogs.append({"title":str(title),"message":str(msg)})
            started=time.monotonic()
            def snap():
                hwnd=None
                while time.monotonic()-started<10:
                    hwnd=u.FindWindowW("#32770",str(title))
                    if hwnd:break
                    time.sleep(.1)
                if not hwnd:
                    print("Dialog not located: "+str(title),flush=True);os._exit(3)
                time.sleep(.35)
                try:
                    im=ImageGrab.grab(window=hwnd).convert("RGB")
                    if im.width<100 or im.height<80:raise RuntimeError("Small dialog")
                    im.save(out/f"dialog_{number:02d}.png")
                except Exception as e:errors.append(str(e))
                finally:
                    ctrl=u.GetDlgItem(hwnd,button)
                    if ctrl:u.PostMessageW(ctrl,0xF5,0,0)
                    time.sleep(.5)
                    if u.IsWindow(hwnd):u.PostMessageW(hwnd,0x111,button,ctrl or 0)
                    time.sleep(.5)
                    if button==1 and u.IsWindow(hwnd):u.PostMessageW(hwnd,0x10,0,0)
                time.sleep(1)
                if u.IsWindow(hwnd):
                    print("Dialog failed to close: "+str(title),flush=True);os._exit(4)
            worker=threading.Thread(target=snap,daemon=True);worker.start()
            return original(title,msg,*args,**kw)
        messagebox.askyesno=lambda title,msg,*a,**kw:wrapped(original_ask,6,title,msg,*a,**kw)
        messagebox.showinfo=lambda title,msg,*a,**kw:wrapped(original_info,1,title,msg,*a,**kw)
        try:
            frame(app,"01_home")
            app.nav_buttons["scan"].invoke();app.update();frame(app,"02_scan_empty")
            app.set_root(photos);app.update();frame(app,"03_scan_ready")
            app.scan_btn.invoke();app.update()
            pump(app,lambda:not app.busy)
            assert {p.name:digest(p) for p in photos.glob("*.png")}==before
            frame(app,"04_scan_done")
            app.nav_buttons["results"].invoke();app.update()
            app.filter.set("Duplicati esatti");app.filter_change();app.update()
            app.panes.sashpos(0,max(150,app.panes.winfo_height()-105));app.update()
            items=app.tree.get_children();assert len(items)>=2
            app.tree.selection_set(items[0]);app.tree.focus(items[0]);app.selected();app.update()
            assert app.current["kind"]=="exact" and all(im is not None for im in app.preview_images)
            frame(app,"05_exact")
            app.show_wipe();app.update()
            popup=next(w for w in app.winfo_children() if isinstance(w,fs.tk.Toplevel))
            frame(popup,"06_zoom");popup.destroy();app.update();frame(app,"07_move_ready")
            target=Path(app.current["b"]);assert target.is_file()
            app.right_btn.invoke()
            pump(app,lambda:not app.busy)
            assert not target.exists(),"Quarantine failed"
            assert len(list(photos.glob("*.png")))==4
            app.nav_buttons["quarantine"].invoke();app.update()
            items=app.tree.get_children();assert items
            app.tree.selection_set(items[0]);app.tree.focus(items[0]);app.selected();app.update()
            frame(app,"08_quarantine")
            app.restore_btn.invoke()
            pump(app,lambda:not app.busy)
            assert {p.name:digest(p) for p in photos.glob("*.png")}==before,"Restore/hash check failed"
            frame(app,"09_restored")
            app.nav_buttons["home"].invoke();app.update();frame(app,"10_home_restored")
            assert not errors,errors
            assert len(dialogs)==4,dialogs
            (out/"verification.json").write_text(json.dumps({"version":str(APP_VERSION),"before":before,"after":{p.name:digest(p) for p in photos.glob("*.png")},"dialogs":dialogs,"scan_read_only":True,"quarantined_and_restored":True},ensure_ascii=False,indent=2),encoding="utf-8")
        finally:app.destroy()
if __name__=="__main__":main()
