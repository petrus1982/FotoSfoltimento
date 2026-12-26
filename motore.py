# Copyright (c) 2026 Pietro Morena. SPDX-License-Identifier: MIT
"""Motore locale di FotoSfoltimento. Non effettua accessi alla rete."""
import csv, hashlib, json, os, sqlite3, uuid, traceback, math
from pathlib import Path
from collections import defaultdict
from itertools import groupby
from datetime import datetime
from PIL import Image, ImageOps, ImageStat
from i18n import tr
from photo_tools import measure_quality, recommendation_key

VERSION=3
EXT={'.jpg','.jpeg','.png','.webp','.bmp','.gif','.tif','.tiff','.ico','.avif','.heic','.heif','.dng','.cr2','.cr3','.nef','.arw','.raf','.rw2'}
QUAR='FotoSfoltimento_Quarantena'
QUAR_DIRS={QUAR.casefold(),'fotosfoltimento_quarantena_dev'}
CROP_FRACTIONS=(.9,.8,.7,.6)
KINDS={'exact':'Identico (SHA-256)','visual':'Somiglianza visiva','crop':'Possibile ritaglio','error':'Non leggibile','quality':'Qualità fotografica'}
try:
    import pillow_heif
    pillow_heif.register_heif_opener()
except ImportError: pass

class Stop(Exception): pass

def now(): return datetime.now().isoformat(timespec='seconds')
def signature(path,check=lambda:None):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):
            check(); h.update(b)
    return h.hexdigest()

def pixel_values(im):
    return list(im.get_flattened_data() if hasattr(im,"get_flattened_data") else im.getdata())

def bits(values):
    out=0
    for v in values: out=(out<<1)|bool(v)
    return out

def feature(im):
    gray=im.convert('L')
    p=pixel_values(gray.resize((9,8),Image.Resampling.LANCZOS))
    d=bits(p[y*9+x]>p[y*9+x+1] for y in range(8) for x in range(8))
    a=pixel_values(gray.resize((8,8),Image.Resampling.LANCZOS)); avg=sum(a)/64
    ah=bits(x>avg for x in a)
    rgb=ImageStat.Stat(im.resize((16,16)).convert('RGB')).mean
    # A coarse spatial signature rejects lookalikes with similar perceptual
    # hashes but different colour placement. Relative luminance tolerates
    # reasonable exposure changes; aspect ratio rejects incompatible layouts.
    grid=im.resize((4,4),Image.Resampling.BOX).convert('RGB')
    colors=[list(v) for v in pixel_values(grid)]
    lum=[.299*r+.587*g+.114*b for r,g,b in colors];mean=sum(lum)/16
    sd=max(8,(sum((v-mean)**2 for v in lum)/16)**.5)
    layout=[round((v-mean)/sd,2) for v in lum]
    return [d,ah,[round(x) for x in rgb],round(ImageStat.Stat(gray.resize((32,32))).stddev[0],1),layout,colors,round(math.log(im.width/im.height),4)]

def describe(path,check,include_metrics=False,known_sha=None):
    sha=signature(path,check) if known_sha is None else known_sha
    try:
        with Image.open(path) as src:
            fmt=src.format; frames=getattr(src,'n_frames',1)
            # Render first frame only. Full pixel decode detects many broken files.
            w,h=src.size
            if src.getexif().get(274) in (5,6,7,8):w,h=h,w
            # JPEG supports bounded decoder downsampling; retain original
            # dimensions and still decode the compressed stream for validation.
            if fmt=='JPEG':src.draft('RGB',(1536,1536))
            im=ImageOps.exif_transpose(src); im.load()
            if im.mode in ('RGBA','LA') or 'transparency' in im.info:
                rgba=im.convert('RGBA'); base=Image.new('RGBA',rgba.size,'white'); base.alpha_composite(rgba); im=base.convert('RGB')
            else: im=im.convert('RGB')
            im.thumbnail((768,768),Image.Resampling.LANCZOS)
            f=[feature(im)]
            for k in CROP_FRACTIONS:
                x,y=im.size; l=round(x*(1-k)/2); t=round(y*(1-k)/2)
                f.append(feature(im.crop((l,t,x-l,y-t))))
            result=(sha,w,h,fmt or '',json.dumps(f),'' if frames==1 else f'{frames} fotogrammi: confrontato solo il primo')
            return (*result,measure_quality(im)) if include_metrics else result
    except (OSError,ValueError,Image.DecompressionBombError) as e:
        result=(sha,0,0,'','',str(e));return (*result,{}) if include_metrics else result

def dbopen(path):
    c=sqlite3.connect(path,timeout=30); c.row_factory=sqlite3.Row
    c.execute('PRAGMA journal_mode=WAL')
    c.executescript('''CREATE TABLE IF NOT EXISTS files(path TEXT PRIMARY KEY, size INTEGER, mtime INTEGER, sha TEXT, w INTEGER, h INTEGER, fmt TEXT, features TEXT, note TEXT, seen INTEGER, version INTEGER);
    CREATE INDEX IF NOT EXISTS idx_sha ON files(sha);
    CREATE TABLE IF NOT EXISTS pairs(a TEXT,b TEXT,kind TEXT,d INTEGER,details TEXT,PRIMARY KEY(a,b,kind));
    CREATE TABLE IF NOT EXISTS moves(id TEXT PRIMARY KEY,source TEXT,dest TEXT,sha TEXT,status TEXT,at TEXT,reason TEXT);
    CREATE TABLE IF NOT EXISTS meta(k TEXT PRIMARY KEY,v TEXT);
    CREATE TABLE IF NOT EXISTS quality_metrics(path TEXT PRIMARY KEY,metrics TEXT NOT NULL);
    CREATE INDEX IF NOT EXISTS idx_pair_kind ON pairs(kind,d);
    CREATE INDEX IF NOT EXISTS idx_seen ON files(seen);''')
    return c

def cache_path(root,base):
    key=hashlib.sha256(os.path.normcase(str(Path(root).resolve())).encode()).hexdigest()[:24]
    return Path(base)/f'{key}.sqlite3'

def walk(root,onerror):
    for folder, dirs, names in os.walk(root,followlinks=False,onerror=onerror):
        dirs[:]=[d for d in dirs if d.casefold() not in QUAR_DIRS and not is_link(Path(folder)/d)]
        for name in names:
            p=Path(folder)/name
            if p.suffix.lower() in EXT and not is_link(p): yield p

def is_link(p):
    try: return p.is_symlink() or bool(getattr(p,'is_junction',lambda:False)()) or bool(getattr(p.lstat(),'st_file_attributes',0)&0x400)
    except FileNotFoundError: return False
    except OSError: return True

def quality(r): return (r['w']*r['h'],r['size'],r['path'].casefold())
def pair_rows(c,kind):
    cur=c.execute('''SELECT p.*,a.size as asize,a.w as aw,a.h as ah,b.size as bsize,b.w as bw,b.h as bh
      FROM pairs p JOIN files a ON a.path=p.a JOIN files b ON b.path=p.b WHERE (?='all' OR p.kind=?)
      ORDER BY CASE p.kind WHEN 'exact' THEN 0 WHEN 'visual' THEN 1 ELSE 2 END,p.d,p.a,p.b''',(kind,kind))
    return cur.fetchall()

def compare(a,b,threshold):
    # Low contrast hashes are too ambiguous for a visual suggestion.
    if min(a[3],b[3])<3: return None
    d=(a[0]^b[0]).bit_count(); ad=(a[1]^b[1]).bit_count()
    col=sum(abs(x-y) for x,y in zip(a[2],b[2]))/3
    if d>threshold or ad>threshold+5 or col>55:return None
    if len(a)<7 or len(b)<7:return None
    if abs(a[6]-b[6])>.12+threshold*.025:return None
    shape=sum(abs(x-y) for x,y in zip(a[4],b[4]))/16
    spatial=sum(abs(x-y) for p,q in zip(a[5],b[5]) for x,y in zip(p,q))/48
    if shape>.25+.06*threshold or spatial>27+4*threshold:return None
    return (d,ad,round(col,1))

def bands(h): return [(h>>(16*j))&65535 for j in range(4)]
def candidate_ids(index,h,threshold):
    ids=set()
    for j,b in enumerate(bands(h)):
        ids.update(index[j].get(b,()))
        if threshold>=4:
            for bit in range(16): ids.update(index[j].get(b^(1<<bit),()))
    return ids

def build_pairs(c,check,progress,threshold,crops):
    c.execute('DELETE FROM pairs'); c.commit()
    # Stream narrow rows grouped by hash. Keep decoded features/quality in memory
    # only for representatives of distinct byte streams. Preserve the prior
    # representative order (lexical earliest member) for deterministic matches.
    unique_groups=[];exact=0;metrics={}
    cur=c.execute("SELECT path,sha,w,h,size FROM files WHERE sha<>'' ORDER BY sha,path")
    for sha,members_iter in groupby(cur,key=lambda r:r['sha']):
        members=[]
        for row in members_iter:
            if len(members)%256==0:check()
            members.append(row)
        check();keeper=max(members,key=quality)
        for i,other in enumerate(members):
            if i%256==0:check()
            if other['path']==keeper['path']:continue
            c.execute('INSERT INTO pairs VALUES(?,?,?,?,?)',(keeper['path'],other['path'],'exact',0,'SHA-256 identico'));exact+=1
        row=c.execute('SELECT f.*,q.metrics FROM files f LEFT JOIN quality_metrics q ON f.path=q.path WHERE f.path=?',(keeper['path'],)).fetchone()
        if row['features']:
            unique_groups.append((members[0]['path'],row,json.loads(row['features'])))
            if row['metrics']:metrics[row['path']]=json.loads(row['metrics'])
    cur.close();c.commit()
    unique_groups.sort(key=lambda item:item[0]);unique=[x[1] for x in unique_groups];data=[x[2] for x in unique_groups];del unique_groups
    index=[defaultdict(list) for _ in range(4)]
    for i,fs in enumerate(data):
        if fs[0][3]>=3:
            for j,b in enumerate(bands(fs[0][0])): index[j][b].append(i)
    def add(i,j,kind,score,detail):
        a,b=sorted((unique[i],unique[j]),key=lambda row:recommendation_key(row,metrics),reverse=True)
        c.execute('INSERT OR IGNORE INTO pairs VALUES(?,?,?,?,?)',(a['path'],b['path'],kind,score,detail))
    total=len(unique)
    for i,fs in enumerate(data):
        check(); best=None
        # Keep the best prior match for each picture, avoiding quadratic output.
        for k,j in enumerate(candidate_ids(index,fs[0][0],threshold)):
            if k%256==0: check()
            if j>=i: continue
            score=compare(fs[0],data[j][0],threshold)
            if score is not None and (best is None or (*score,j)<best): best=(*score,j)
        if best:
            d,a,col,j=best; add(i,j,'visual',d,f'dHash {d}/64; aHash {a}/64; colore {col}')
        if crops:
            best=None
            for n,feat in enumerate(fs[1:],1):
                if feat[3]<3: continue
                for k,j in enumerate(candidate_ids(index,feat[0],threshold)):
                    if k%256==0: check()
                    if j==i: continue
                    if compare(fs[0],data[j][0],threshold) is not None: continue
                    score=compare(feat,data[j][0],threshold)
                    if score is not None and (best is None or (*score,j,n)<best): best=(*score,j,n)
            if best:
                d,a,col,j,n=best; add(i,j,'crop',d,f'Ritaglio centrale {round(CROP_FRACTIONS[n-1]*100)}%; dHash {d}/64; confronto da verificare')
        if i%100==0: c.commit(); progress('Confronto visivo',i,total,f'{exact} copie identiche trovate')
    c.commit(); progress('Confronto visivo',total,total,'Confronto completato')

def scan(root,db,check,progress,threshold=5,crops=True,force=False):
    root=Path(root).resolve(strict=True)
    c=dbopen(db); warnings=[]; seen=int(datetime.now().timestamp()*1e6)
    try:
        c.execute("INSERT OR REPLACE INTO meta VALUES('complete','0')"); c.commit()
        paths=[]
        for p in walk(root,lambda e:warnings.append(str(e))):
            check(); paths.append(p)
            if len(paths)%500==0: progress('Ricerca immagini',len(paths),0,'')
        total=len(paths); cached=0; invalid=0
        for i,p in enumerate(paths):
            check(); path=str(p)
            try:
                st=p.stat(); old=c.execute('SELECT size,mtime,version,features FROM files WHERE path=?',(path,)).fetchone()
                if not force and old and (old['size'],old['mtime'],old['version'])==(st.st_size,st.st_mtime_ns,VERSION):
                    c.execute('UPDATE files SET seen=? WHERE path=?',(seen,path)); cached+=1
                    if not old['features']: invalid+=1
                else:
                    sha=signature(p,check)
                    # Even when paths differ, identical SHA-256 means identical bytes.
                    # Reuse only successful, current-version features; keep force semantics
                    # by reusing only entries seen in this very scan when force=True.
                    cached_hash=c.execute("SELECT f.w,f.h,f.fmt,f.features,f.note,q.metrics FROM files f JOIN quality_metrics q ON f.path=q.path WHERE f.sha=? AND f.version=? AND f.features<>'' AND (?=0 OR f.seen=?) LIMIT 1",(sha,VERSION,int(force),seen)).fetchone()
                    if cached_hash:
                        w,h,fmt,features,note,metrics=cached_hash['w'],cached_hash['h'],cached_hash['fmt'],cached_hash['features'],cached_hash['note'],json.loads(cached_hash['metrics'])
                    else:sha,w,h,fmt,features,note,metrics=describe(p,check,include_metrics=True,known_sha=sha)
                    after=p.stat()
                    if (after.st_size,after.st_mtime_ns)!=(st.st_size,st.st_mtime_ns): raise OSError('File modificato durante la scansione; riprovare')
                    c.execute('INSERT OR REPLACE INTO files VALUES(?,?,?,?,?,?,?,?,?,?,?)',(path,st.st_size,st.st_mtime_ns,sha,w,h,fmt,features,note,seen,VERSION))
                    c.execute('INSERT OR REPLACE INTO quality_metrics VALUES(?,?)',(path,json.dumps(metrics)))
                    if not features: invalid+=1
            except OSError as e:
                c.execute('INSERT OR REPLACE INTO files VALUES(?,?,?,?,?,?,?,?,?,?,?)',(path,0,0,'',0,0,'','',str(e),seen,-1));c.execute('DELETE FROM quality_metrics WHERE path=?',(path,)); invalid+=1
            if i%40==0: c.commit(); progress('Analisi file',i+1,total,f'{cached} da archivio · {invalid} non leggibili')
        c.execute('DELETE FROM files WHERE seen<>?',(seen,));c.execute('DELETE FROM quality_metrics WHERE path NOT IN (SELECT path FROM files)'); c.commit()
        build_pairs(c,check,progress,threshold,crops)
        c.execute("INSERT OR REPLACE INTO meta VALUES('complete','1')")
        c.execute("INSERT OR REPLACE INTO meta VALUES('warnings',?)",(json.dumps(warnings),)); c.commit()
        return total,cached,invalid,warnings
    finally: c.commit(); c.close()

def ensure_inside(root,p):
    if not p.resolve().is_relative_to(root.resolve()) or p.resolve()==root.resolve(): raise ValueError('Percorso fuori dalla cartella selezionata')
    if any(is_link(x) for x in [p,*p.parents] if x!=root): raise ValueError('Collegamento non consentito')

def plan_bulk(rows, exists=lambda p: Path(p).is_file()):
    """Plan unique moves and reserve a directly compared keeper per pair."""
    jobs=[]; moving=set(); protected=set(); skipped=0; cached={}
    def present(path):
        if path not in cached: cached[path]=exists(path)
        return cached[path]
    priority={'exact':0,'visual':1,'crop':2,'error':3}
    for r in sorted(rows,key=lambda x:(priority.get(x['kind'],4),x.get('d',0),x['a'],x['b'])):
        kind=r['kind']; a=r['a']; b=r['b']
        if kind in ('exact','visual','crop'):
            if a==b or a in moving or b in protected or b in moving or not present(a) or not present(b):
                skipped+=1; continue
            protected.add(a); moving.add(b); jobs.append((b,a,kind))
        elif kind=='error' and r.get('unreadable') and r.get('sha') and a not in moving and a not in protected and present(a):
            moving.add(a); jobs.append((a,None,kind))
        else: skipped+=1
    return jobs,skipped

def quarantine(root,c,path,reason,keeper=None):
    root=Path(root); src=Path(path); ensure_inside(root,src)
    q=root/QUAR; ensure_inside(root,q)
    if src.is_relative_to(q): raise ValueError('File già in quarantena')
    row=c.execute('SELECT * FROM files WHERE path=?',(str(src),)).fetchone()
    if not row or not row['sha']: raise ValueError('File non analizzato correttamente')
    if signature(src)!=row['sha']: raise ValueError('Il file è cambiato: rifare la scansione')
    if keeper:
        keep=Path(keeper); ensure_inside(root,keep)
        if keep==src or keep.is_relative_to(q): raise ValueError('Copia da conservare non valida')
        keep_row=c.execute('SELECT sha FROM files WHERE path=?',(str(keep),)).fetchone()
        if not keep_row or not keep_row['sha'] or signature(keep)!=keep_row['sha']: raise ValueError('La foto da conservare è assente o modificata: rifare la scansione')
        if reason=='exact' and keep_row['sha']!=row['sha']: raise ValueError('La copia da conservare non è più identica')
    mid=uuid.uuid4().hex; dest=q/mid/'foto'/src.name; dest.parent.mkdir(parents=True,exist_ok=False)
    # Independent recovery record survives loss of the local database.
    recovery={'originale':str(src),'quarantena':str(dest),'sha256':row['sha'],'data':now(),'motivo':reason}
    with open(dest.parent.parent/'_foto_sfoltimento_ripristino.json','x',encoding='utf-8') as f: json.dump(recovery,f,ensure_ascii=False,indent=2)
    c.execute('INSERT INTO moves VALUES(?,?,?,?,?,?,?)',(mid,str(src),str(dest),row['sha'],'pending',now(),reason)); c.commit()
    try:
        # Same-volume rename only: no copy-and-delete fallback and no overwrite.
        if dest.exists(): raise FileExistsError(dest)
        os.rename(src,dest)
    except Exception:
        c.execute("UPDATE moves SET status='failed' WHERE id=?",(mid,)); c.commit(); raise
    c.execute("UPDATE moves SET status='moved' WHERE id=?",(mid,)); c.commit()
    return str(dest)

def restore(root,c,mid):
    row=c.execute('SELECT * FROM moves WHERE id=?',(mid,)).fetchone()
    if not row or row['status'] not in ('moved','pending'): raise ValueError('Spostamento non ripristinabile')
    src,dest=Path(row['source']),Path(row['dest']); ensure_inside(root,src); ensure_inside(root,dest)
    if src.exists(): raise FileExistsError('Il percorso originale è occupato: nessun file sovrascritto')
    if not dest.is_file() or signature(dest)!=row['sha']: raise ValueError('File in quarantena assente o modificato')
    src.parent.mkdir(parents=True,exist_ok=True); os.rename(dest,src)
    c.execute("UPDATE moves SET status='restored' WHERE id=?",(mid,)); c.commit()

def export_report(c,path):
    def safe(x):
        s=str(x if x is not None else ''); return "'"+s if s.startswith(('=','+','-','@','\t','\r','\n')) else s
    with open(path,'w',encoding='utf-8-sig',newline='') as f:
        out=csv.writer(f,delimiter=';'); out.writerow([tr(x) for x in ['Tipo','Foto consigliata / originale','Altra foto / destinazione','Dettagli','Stato']])
        for r in pair_rows(c,'all'):
            out.writerow([tr(KINDS[r['kind']]),safe(r['a']),safe(r['b']),safe(tr(r['details'])),tr('Entrambe presenti' if Path(r['a']).is_file() and Path(r['b']).is_file() else 'Almeno una assente')])
        for r in c.execute("SELECT * FROM files WHERE features='' OR note<>''"):
            out.writerow([tr('Non leggibile' if not r['features'] else 'Nota'),safe(r['path']),'',safe(tr(r['note'])),''])
        for r in c.execute('SELECT path,metrics FROM quality_metrics ORDER BY path'):
            from photo_tools import QUALITY_LABELS
            q=json.loads(r['metrics'])
            if q.get('flags'):out.writerow([tr('Qualità fotografica'),safe(r['path']),'',safe(', '.join(tr(QUALITY_LABELS[k]) for k in q['flags'])),''])
        for r in c.execute('SELECT * FROM moves ORDER BY at'):
            out.writerow([tr('Quarantena'),safe(r['source']),safe(r['dest']),safe(tr(r['reason'])),tr(r['status'])])
        warn=c.execute("SELECT v FROM meta WHERE k='warnings'").fetchone()
        if warn:
            for w in json.loads(warn[0]): out.writerow([tr('Cartella non accessibile'),'','',safe(w),''])
