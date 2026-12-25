"""Capture only our own Windows Tk window with synthetic test images."""
import ctypes,json,os,sys,tempfile,time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from PIL import Image,ImageDraw,ImageGrab

def capture(app,path):
    app.lift();app.focus_force()
    for _ in range(10): app.update();time.sleep(.08)
    get_ancestor=ctypes.windll.user32.GetAncestor
    get_ancestor.argtypes=[ctypes.c_void_p,ctypes.c_uint]
    get_ancestor.restype=ctypes.c_void_p
    hwnd=get_ancestor(app.winfo_id(),2)
    if not hwnd:raise RuntimeError("Missing window handle")
    image=ImageGrab.grab(window=hwnd).convert("RGB")
    if image.width<600 or image.height<450 or len(image.getcolors(maxcolors=512) or [0]*513)<20:raise RuntimeError("Empty or undersized window capture")
    image.save(path);print(path.name,image.size,flush=True)

def main(out):
    out.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="FS-demo-",dir=os.environ.get("RUNNER_TEMP")) as directory:
        root=Path(directory);os.environ["LOCALAPPDATA"]=str(root)
        import FotoSfoltimento as fs
        from motore import scan,cache_path
        photos=root/"Demo";photos.mkdir()
        for i in range(3):
            im=Image.new("RGB",(960,640),(110+i*30,180,216));d=ImageDraw.Draw(im)
            d.ellipse((680,64,800,184),fill=(255,220,130))
            d.polygon([(0,420),(210,150),(420,440),(650,170),(960,440),(960,640),(0,640)],fill=(62,110+i*18,120))
            d.polygon([(0,540),(260,350),(500,540),(750,400),(960,530),(960,640),(0,640)],fill=(33,90,75))
            d.rectangle((0,580,960,640),fill=(21,70,65))
            im.save(photos/f"Demo_{i+1}.png")
            (photos/f"Demo_{i+1}_copy.png").write_bytes((photos/f"Demo_{i+1}.png").read_bytes())
        scan(photos,cache_path(photos,fs.BASE),lambda:None,lambda *a:None,crops=False)
        for lang in ("it","en"):
            fs.save_preferences({"language":lang,"theme":"light","root":str(photos)})
            app=fs.App()
            try:
                app.update();app.set_root(photos);app.navigate("results");app.update()
                app.panes.sashpos(0,max(150,app.panes.winfo_height()-105));app.update()
                items=app.tree.get_children()
                if not items:raise RuntimeError("No demo comparison")
                app.tree.selection_set(items[0]);app.tree.focus(items[0]);app.selected();app.update()
                if not all(im is not None for im in app.preview_images):raise RuntimeError("Demo previews missing")
                for theme in ("light","dark"):
                    app.apply_theme(theme);app.update();app.panes.sashpos(0,max(150,app.panes.winfo_height()-105));app.update();app.render_previews();capture(app,out/f"FotoSfoltimento_{lang}_{theme}.png")
            finally:app.destroy()
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
