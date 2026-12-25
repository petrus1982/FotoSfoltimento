import sys,time,tempfile,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
try:import resource
except ImportError:resource=None
def peak_rss():return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss if resource else 'n/a (Windows)'
from PIL import Image,ImageDraw
from motore import scan,dbopen,signature
with tempfile.TemporaryDirectory(dir=Path(__file__).parent,prefix='foto-') as tmp:
    base=Path(tmp);root=base/'photos';root.mkdir();db=base/'scan.db'
    seed=base/'seed.png';im=Image.new('RGB',(64,64),'white');ImageDraw.Draw(im).rectangle((3,4,50,31),fill='red');im.save(seed);data=seed.read_bytes();n=100001;t=time.monotonic()
    for i in range(n):
        folder=root/f'{i//1000:03d}';folder.mkdir(exist_ok=True);(folder/f'{i:06d}.png').write_bytes(data)
    print('INPUT',n,'copies',len(data),'bytes per file; creation seconds',round(time.monotonic()-t,2),flush=True)
    t=time.monotonic()
    def prog(stage,i,total,details):
        if i%10000==0:print(stage,i,total,flush=True)
    result=scan(root,db,lambda:None,prog,crops=False);elapsed=time.monotonic()-t
    assert result[:3]==(n,0,0),result
    c=dbopen(db);assert c.execute("SELECT COUNT(*) FROM pairs WHERE kind='exact'").fetchone()[0]==n-1;assert c.execute("SELECT COUNT(DISTINCT a) FROM pairs WHERE kind='exact'").fetchone()[0]==1
    assert c.execute("SELECT COUNT(DISTINCT sha) FROM files").fetchone()[0]==1
    assert c.execute("SELECT COUNT(*) FROM files").fetchone()[0]==n;c.close()
    assert sum(1 for _ in root.rglob('*.png'))==n
    original=hashlib.sha256(data).hexdigest();assert all(signature(p)==original for p in root.rglob('*.png'))
    print('PASS',result[:3],'pairs',n-1,'seconds',round(elapsed,2),'peak process RSS KiB'.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
