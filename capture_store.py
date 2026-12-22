"""Capture the genuine FotoSfoltimento 3.0 Tk interface on a Windows runner."""
import ctypes
import os
import time
import json
import shutil
import tempfile
from pathlib import Path
from unittest.mock import patch
from PIL import Image, ImageGrab, ImageChops
from skimage import data
import win32api
import FotoSfoltimento as fs

out = Path("store-screenshots").resolve()
out.mkdir(exist_ok=True)
report = []

def display():
    # Request a real larger desktop if the hosted display supports it.
    try:
        for i in range(500):
            try: mode = win32api.EnumDisplaySettings(None, i)
            except Exception: break
            if (mode.PelsWidth, mode.PelsHeight) == (1920,1080):
                result = win32api.ChangeDisplaySettings(mode, 0)
                print("Display change:", result, flush=True)
                if result == 0: break
    except Exception as exc: print("Display mode:", exc, flush=True)

def settle(app, duration=.7):
    end = time.monotonic() + duration
    while time.monotonic() < end:
        app.update()
        time.sleep(.025)

def wait_done(app):
    end = time.monotonic() + 45
    while app.busy and time.monotonic() < end:
        app.update()
        time.sleep(.025)
    assert not app.busy, "Operation timed out"
    settle(app)

def capture(app, path):
    app.lift()
    app.update_idletasks()
    settle(app)
    # Get the real Windows top-level HWND (Tk may expose its child HWND).
    user32 = ctypes.windll.user32
    user32.GetAncestor.argtypes = [ctypes.c_void_p, ctypes.c_uint]
    user32.GetAncestor.restype = ctypes.c_void_p
    hwnd = user32.GetAncestor(app.winfo_id(), 2)
    assert hwnd
    window = ImageGrab.grab(window=hwnd).convert("RGB")
    # Prefer the exact client area captured from a visible desktop when possible.
    w, h = app.winfo_width(), app.winfo_height()
    x, y = app.winfo_rootx(), app.winfo_rooty()
    screen_width, screen_height = app.winfo_screenwidth(), app.winfo_screenheight()
    if x >= 0 and y >= 0 and x+w <= screen_width and y+h <= screen_height:
        visible = ImageGrab.grab(bbox=(x,y,x+w,y+h)).convert("RGB")
        # Screen capture could contain another window; the direct window image is preferred.
        if window.width < 1366 or window.height < 768:
            window = visible
    assert window.width >= 1366 and window.height >= 768, ("Screenshot too small", window.size, (w,h), (screen_width,screen_height))
    assert len(window.getcolors(1000000) or []) > 80, "Blank screenshot"
    path.parent.mkdir(parents=True, exist_ok=True)
    window.save(path, format="PNG", optimize=True)
    assert path.stat().st_size < 50_000_000
    report.append({"file": str(path.relative_to(out)), "size": list(window.size), "bytes":path.stat().st_size})
    print(report[-1], flush=True)

def fixtures(root, lang):
    # Public domain test photographs documented by scikit-image: Chelsea (Stefan van der Walt),
    # coffee (Rachel Michetti), and rocket (SpaceX). No personal files.
    names = ("Gatto", "Caffe", "Lancio") if lang == "it" else ("Cat", "Coffee", "Launch")
    for name, pixels in zip(names, (data.chelsea(), data.coffee(), data.rocket())):
        im = Image.fromarray(pixels).convert("RGB")
        im.save(root / (name + "_01.jpg"), quality=95)
        shutil.copyfile(root / (name + "_01.jpg"), root / (name + "_02.jpg"))
        im.resize((im.width*3//4, im.height*3//4), Image.Resampling.LANCZOS).save(root / (name + "_03.jpg"), quality=86)

display()
for lang in ("it", "en"):
    with tempfile.TemporaryDirectory(prefix="FotoSfoltimentoDemo-") as tmp:
        base = Path(tmp)
        root = base / ("Foto" if lang == "it" else "Photos")
        root.mkdir()
        fixtures(root, lang)
        fs.BASE = base
        fs.save_preferences({"language":lang,"theme":"light"})
        app = fs.App()
        app.geometry("1600x900+0+0")
        settle(app)
        label = out / ("Italiano" if lang == "it" else "English")
        names = ("Dashboard_chiara","Dashboard_scura","Confronto_foto","Quarantena") if lang=="it" else ("Dashboard_light","Dashboard_dark","Photo_comparison","Quarantine")
        def snap(i):
            capture(app, label / f"FotoSfoltimento_3.0_{i+1:02d}_{names[i]}.png")
        with patch.object(fs.messagebox, "askyesno", return_value=True), patch.object(fs.messagebox,"showinfo"),patch.object(fs.messagebox,"showwarning"),patch.object(fs.messagebox,"showerror") as errors:
            app.set_root(root)
            app.start()
            wait_done(app)
            assert app.complete and app.summary["files"].get() == "9", "Real scan failed"
            app.navigate("home"); snap(0)
            app.apply_theme("dark",True); snap(1)
            app.apply_theme("light",True)
            app.navigate("results"); settle(app)
            i = next(i for i, row in enumerate(app.rows) if row["kind"] == "exact")
            app.tree.selection_set(str(i)); app.tree.focus(str(i)); app.tree.see(str(i)); app.selected(); settle(app)
            assert all(p is not None for p in app.preview_images)
            snap(2)
            app.bulk(); wait_done(app)
            app.navigate("quarantine"); settle(app)
            assert len(app.rows) >= 3, "Quarantine failed"
            app.show_qpreview.set(True); app.toggle_quarantine_preview(); settle(app)
            app.tree.selection_set("0"); app.tree.focus("0"); app.selected(); settle(app)
            snap(3)
            assert not errors.called, str(errors.call_args)
            app.select_all(); app.restore_selected(); wait_done(app)
            assert len(list(root.glob("*.jpg"))) == 9
        app.after_cancel(app.poll_timer)
        app.destroy()
assert len(report)==8
(out/"Verifica.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
(out/"LEGGIMI.txt").write_text("FotoSfoltimento 3.0 - screenshot reali su Windows, con l'archivio dimostrativo acquisito eseguendo una scansione e uno spostamento in quarantena. Le schermate derivano dall'interfaccia del codice 3.0 e non sono mockup. / Genuine screenshots captured from the Windows source application, with actual scan and quarantine.\n\nFoto dimostrative / Sample photograph credits: Chelsea - Stefan van der Walt (public domain); coffee - Rachel Michetti (CC0); rocket - SpaceX (public domain). Source: https://scikit-image.org/docs/0.25.x/api/skimage.data.html\n",encoding="utf-8")
