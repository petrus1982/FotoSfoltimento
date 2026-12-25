# Copyright (c) 2026 Pietro Morena. SPDX-License-Identifier: MIT
"""Read-only quality heuristics, comparison, grouping, and report helpers."""
from __future__ import annotations
from collections import defaultdict
from pathlib import Path
import os, tempfile, shlex
from PIL import Image, ImageFilter, ImageOps, ImageStat
from i18n import tr

QUALITY_LABELS={'blur':'Possibile sfocatura','dark':'Possibile sottoesposizione','bright':'Possibile sovraesposizione'}

def measure_quality(image):
    """Bound the image used for estimates; flags are hints, not deletion criteria."""
    im=image.convert('L');im.thumbnail((384,384),Image.Resampling.LANCZOS)
    hist=im.histogram();n=max(1,sum(hist));mean=ImageStat.Stat(im).mean[0]
    dark=sum(hist[:24])/n;bright=sum(hist[232:])/n
    edge=im.filter(ImageFilter.Kernel((3,3),(0,1,0,1,-4,1,0,1,0),scale=1,offset=128))
    if min(edge.size)>4:edge=edge.crop((1,1,edge.width-1,edge.height-1))
    detail=ImageStat.Stat(edge).stddev[0];contrast=ImageStat.Stat(im).stddev[0]
    flags=[]
    if mean<48 and dark>.65:flags.append('dark')
    if mean>214 and bright>.65:flags.append('bright')
    if contrast>13 and detail<4 and not flags and min(im.size)>=48:flags.append('blur')
    return {'detail':round(detail,2),'mean':round(mean,1),'contrast':round(contrast,2),'flags':flags}

def recommendation_key(row,metrics):
    """Prefer unflagged images, then more pixels, detail and file size.
    Quality is only advisory; visual/crop matches must still be inspected.
    """
    q=metrics.get(row['path'],{});flags=q.get('flags',[])
    return (-len(flags),row['w']*row['h'],q.get('detail',0),row['size'],row['path'].casefold())

def comparison_image(left,right,position=.5,zoom=1,box=(800,470)):
    """Return a new illustrative bitmap; never modify the two input objects."""
    w,h=box;position=max(0,min(1,float(position)));zoom=max(1,min(3,float(zoom)))
    def fit(im):
        work=im.copy().convert('RGB')
        if zoom>1:
            iw,ih=work.size;cw,ch=max(1,int(iw/zoom)),max(1,int(ih/zoom));x=(iw-cw)//2;y=(ih-ch)//2
            work=work.crop((x,y,x+cw,y+ch))
        work=ImageOps.contain(work,(w,h),Image.Resampling.LANCZOS)
        panel=Image.new('RGB',(w,h),(22,28,37));panel.paste(work,((w-work.width)//2,(h-work.height)//2));return panel
    a,b=fit(left),fit(right);x=round(w*position);a.paste(b.crop((x,0,w,h)),(x,0))
    return a

def similarity_groups(rows):
    """Connected sets of existing matches. Transitivity isn't proof of identity."""
    parent={};sizes={}
    def find(x):
        parent.setdefault(x,x);sizes.setdefault(x,1)
        while parent[x]!=x:
            parent[x]=parent[parent[x]];x=parent[x]
        return x
    def union(a,b):
        a,b=find(a),find(b)
        if a==b:return
        if sizes[a]<sizes[b]:a,b=b,a
        parent[b]=a;sizes[a]+=sizes[b]
    for r in rows:
        if r['kind'] in ('exact','visual','crop') and r['a'] and r['b']:union(r['a'],r['b'])
    groups=defaultdict(list)
    for path in parent:groups[find(path)].append(path)
    return sorted((sorted(g,key=str.casefold) for g in groups.values()),key=lambda g:(-len(g),g[0].casefold()))

def advanced_filter(rows,query):
    """Search all terms; extension: and type: permit stable, explicit filters."""
    try:terms=shlex.split(query.casefold(),posix=False)
    except ValueError:terms=query.casefold().split()
    terms=[t.strip('"\'') for t in terms if t.strip('"\'')]
    def match(r,term):
        if term.startswith(('ext:','extension:')):
            ext=term.split(':',1)[1].lstrip('.');return bool(ext) and any(Path(str(r.get(k,''))).suffix.casefold()=='.'+ext for k in ('a','b'))
        if term.startswith(('tipo:','type:')):return term.split(':',1)[1] in (str(r.get('kind','')).casefold(),str(r.get('quality_kind','')).casefold())
        return any(term in str(r.get(k,'')).casefold() for k in ('a','b','details','kind','at','quality_kind'))
    return [r for r in rows if all(match(r,t) for t in terms)]

def normalize_roots(roots):
    result=[]
    for path in roots:
        p=Path(path).resolve(strict=True)
        if not p.is_dir():raise ValueError(str(p))
        if p in result:continue
        if any(p.is_relative_to(x) or x.is_relative_to(p) for x in result):raise ValueError(tr('Le cartelle non devono essere annidate.'))
        result.append(p)
    return result

def export_pdf(c,target,*,font_path=None):
    """Stream a detailed, text-searchable local PDF using ReportLab (BSD)."""
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from motore import KINDS
    target=Path(target)
    if target.exists() or target.is_symlink():raise FileExistsError(str(target))
    # Windows ships Segoe UI. Fallback to standard Helvetica if unavailable.
    candidates=[Path(font_path)] if font_path else [Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'/'segoeui.ttf',Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')]
    font='Helvetica'
    for path in candidates:
        if path.is_file():
            pdfmetrics.registerFont(TTFont('FotoReport',str(path)));font='FotoReport';break
    fd,tmp=tempfile.mkstemp(prefix='.foto-report-',suffix='.pdf',dir=target.parent);os.close(fd)
    try:
        out=canvas.Canvas(tmp,pagesize=A4,pageCompression=1);out.setTitle('FotoSfoltimento — '+tr('Report'))
        w,h=A4;page=0;y=0
        def newpage():
            nonlocal page,y
            if page:out.showPage()
            page+=1;out.setFillColorRGB(.06,.3,.28);out.setFont(font,15);out.drawString(40,h-43,'FotoSfoltimento — '+tr('Report'))
            out.setFillColorRGB(.3,.35,.4);out.setFont(font,9);out.drawRightString(w-40,25,str(page));y=h-67
        def line(s):
            nonlocal y
            s=''.join(ch if ord(ch)>=32 else ' ' for ch in str(s))
            if not s:s=' '
            # Wrap by measured text width, preserving complete file paths.
            while s:
                if y<45:newpage()
                lo,hi=1,len(s)
                while lo<hi:
                    mid=(lo+hi+1)//2
                    if pdfmetrics.stringWidth(s[:mid],font,9)<=w-80:lo=mid
                    else:hi=mid-1
                out.setFillColorRGB(.13,.18,.23);out.setFont(font,9);out.drawString(40,y,s[:lo]);s=s[lo:];y-=13
        newpage()
        for kind,n in c.execute('SELECT kind,count(*) FROM pairs GROUP BY kind ORDER BY kind'):line(f'{tr(KINDS.get(kind,kind))}: {n}')
        line(tr('Le segnalazioni di qualità sono indicative. Nessuna eliminazione automatica.'));line('')
        line(tr('Confronti'))
        for r in c.execute('SELECT a,b,kind,details FROM pairs ORDER BY kind,a,b'):
            line(tr(KINDS.get(r['kind'],r['kind']))+' — '+tr(r['details']));line(r['a']);line(r['b']);line('')
        line(tr('Qualità fotografica'))
        for r in c.execute('SELECT path,metrics FROM quality_metrics ORDER BY path'):
            import json
            q=json.loads(r['metrics'])
            if q.get('flags'):line(r['path']);line(', '.join(tr(QUALITY_LABELS[k]) for k in q['flags']));line('')
        line(tr('Quarantena'))
        for r in c.execute('SELECT source,dest,status,at FROM moves ORDER BY at'):
            line(r['at']+' — '+tr(r['status']));line(r['source']);line(r['dest']);line('')
        out.save()
        # Exclusive destination; never overwrite. Works on non-NTFS volumes too.
        created=False
        try:
            with target.open('xb') as f,open(tmp,'rb') as src:
                created=True
                import shutil
                shutil.copyfileobj(src,f,1024*1024)
        except BaseException:
            if created:target.unlink(missing_ok=True)
            raise
    finally:Path(tmp).unlink(missing_ok=True)
