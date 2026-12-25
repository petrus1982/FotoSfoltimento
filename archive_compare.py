"""Cross-archive exact-match report. No cache changes, no quarantine actions."""
from __future__ import annotations
import csv,sqlite3,tempfile,os
from collections import defaultdict
from pathlib import Path
from motore import VERSION,signature,is_link,cache_path
from photo_tools import normalize_roots

def exact_archive_report(roots,base,target,check=lambda:None):
    roots=normalize_roots(roots)
    if len(roots)<2:raise ValueError('Servono almeno due archivi.')
    target=Path(target)
    if target.exists() or target.is_symlink():raise FileExistsError(target)
    candidates=defaultdict(list)
    for root in roots:
        check();db=cache_path(root,base)
        if not db.is_file() or db.is_symlink():raise ValueError('Completa prima la scansione di tutti gli archivi.')
        c=sqlite3.connect(db.resolve().as_uri()+'?mode=ro',uri=True)
        try:
            complete=c.execute("SELECT v FROM meta WHERE k='complete'").fetchone()
            if not complete or complete[0]!='1' or c.execute("SELECT COUNT(*) FROM files WHERE version<>? AND sha<>''",(VERSION,)).fetchone()[0]:
                raise ValueError('Completa prima la scansione di tutti gli archivi.')
            for path,sha,size in c.execute("SELECT path,sha,size FROM files WHERE sha<>'' AND version=?",(VERSION,)):
                check();p=Path(path)
                if p.is_absolute() and p.is_relative_to(root):candidates[sha].append((root,p,size))
        finally:c.close()
    # Candidate matches must be confirmed against current file bytes.
    groups=rows=skipped=0
    def safe(s):
        s=str(s);return "'"+s if s.startswith(('=','+','-','@','\t','\r','\n')) else s
    fd,tmp=tempfile.mkstemp(prefix='.foto-compare-',suffix='.csv',dir=target.parent);temp=Path(tmp);created=False
    try:
        with os.fdopen(fd,'w',encoding='utf-8-sig',newline='') as f:
            out=csv.writer(f,delimiter=';');out.writerow(['SHA-256','Archive / Archivio','Path / Percorso','Bytes'])
            for sha,entries in candidates.items():
                check()
                if len({r for r,p,z in entries})<2:continue
                verified=[]
                for root,p,size in entries:
                    check()
                    try:
                        if not p.resolve(strict=True).is_relative_to(root) or any(is_link(x) for x in [p,*p.parents] if x!=root) or p.stat().st_size!=size or signature(p,check)!=sha:skipped+=1;continue
                    except OSError:skipped+=1;continue
                    verified.append((root,p,size))
                if len({r for r,p,z in verified})<2:continue
                groups+=1;rows+=len(verified)
                for root,p,size in verified:out.writerow([sha,safe(root),safe(p),size])
        check()
        with target.open('xb') as dst:
            created=True
            with temp.open('rb') as src:
                for chunk in iter(lambda:src.read(1024*1024),b''):check();dst.write(chunk)
    except BaseException:
        if created:target.unlink(missing_ok=True)
        raise
    finally:temp.unlink(missing_ok=True)
    return groups,rows,skipped
