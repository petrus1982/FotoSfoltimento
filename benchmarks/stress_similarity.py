"""Synthetic distinct 12MP images + recompressions and central crops; never uses personal files."""
import sys,tempfile,time,resource
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from test_similarity_dev import image
from motore import scan,cache_path,dbopen,pair_rows,signature
from photo_tools import similarity_groups
from PIL import ImageEnhance

def main():
    with tempfile.TemporaryDirectory() as d:
        base=Path(d);root=base/'photos';root.mkdir()
        for i in range(20):
            im=image(i,(4000,3000));im.save(root/f'{i:02d}-original.jpg',quality=94)
            ImageEnhance.Brightness(im.resize((1200,900))).enhance(1.05).save(root/f'{i:02d}-small.jpg',quality=75)
            im.crop((400,300,3600,2700)).resize((1600,1200)).save(root/f'{i:02d}-crop.jpg',quality=85)
        before={p:signature(p) for p in root.iterdir()};db=cache_path(root,base);t=time.monotonic()
        scan(root,db,lambda:None,lambda *a:None,crops=True)
        elapsed=time.monotonic()-t
        c=dbopen(db)
        try:rows=pair_rows(c,'all');groups=similarity_groups(rows)
        finally:c.close()
        labels=lambda g:{Path(p).name[:2] for p in g}
        good=sum(len(g)==3 and len(labels(g))==1 for g in groups)
        false=sum(len(labels(g))>1 for g in groups)
        assert before=={p:signature(p) for p in root.iterdir()}
        print(f'{len(before)} files; {good}/20 complete groups; {false} mixed groups; {len(rows)} pairs; {elapsed:.2f} seconds; peak RSS {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss} KiB; originals intact')
        assert good==20 and false==0
if __name__=='__main__':main()
