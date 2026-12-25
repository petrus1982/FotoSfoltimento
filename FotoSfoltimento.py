# Copyright (c) 2026 Pietro Morena. SPDX-License-Identifier: MIT
import os, sys, threading, queue, traceback, time, json
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageOps, ImageTk
from motore import *
from i18n import tr, set_language, system_language
import i18n
from platform_support import data_directory, open_directory, APP_VERSION
from desktop_tools import WindowsFileDrop, dropped_archives, prepare_dpi, setup_window, scaled, valid_scale, cycle_focus, SCALES
from dashboard_ui import DashboardUI, fmt_int, fmt_bytes, filter_rows
from photo_tools import QUALITY_LABELS, normalize_roots, similarity_groups, export_pdf

BASE=data_directory()
UI_FONT='Segoe UI'
BASE.mkdir(parents=True,exist_ok=True)
BG='#f4f6f9'; DARK='#17324d'; ACCENT='#176d75'; MUTED='#637284'
FILTERS={'Tutti i confronti':'all','Duplicati esatti':'exact','Somiglianze visive':'visual','Possibili ritagli':'crop','Non leggibili / note':'error','Possibile sfocatura':'blur','Possibile sottoesposizione':'dark','Possibile sovraesposizione':'bright','Quarantena':'moves'}

def load_preferences():
    try:
        data=json.loads((BASE/'preferenze.json').read_text(encoding='utf-8')); return data if isinstance(data,dict) else {}
    except (OSError,ValueError): return {}
def save_preferences(prefs):
    path=BASE/'preferenze.json'; tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(prefs,ensure_ascii=False),encoding='utf-8'); os.replace(tmp,path)
def resource(name):
    return Path(getattr(sys,'_MEIPASS',Path(__file__).parent))/name

class App(DashboardUI, tk.Tk):
    def __init__(self):
        prepare_dpi();super().__init__()
        self.preferences=load_preferences()
        set_language(self.preferences.get('language',system_language()))
        self.restart_language=False
        self.filters={tr(label):key for label,key in FILTERS.items()}
        self.title(tr('FotoSfoltimento 3.1 • Archivio fotografico')); self.ui_scale=valid_scale(self.preferences.get('ui_scale'));self.ui_ratio=setup_window(self,self.ui_scale,(1440,900),(1080,680)); self.theme=self.preferences.get('theme','auto'); self.page_size=300; self.all_rows=[]; self.complete=False
        self.rootpath=None; self.db=None; self.busy=False; self.pause=threading.Event(); self.stop=threading.Event(); self.events=queue.Queue(); self.rows=[]; self.selected_indices=set(); self.page=0; self.photos=[]; self.current=None
        self.archives=[];self.archive_choice=tk.StringVar();self.scan_all=tk.BooleanVar(value=False);self.folder=tk.StringVar(value=tr('Nessuna cartella selezionata')); self.status=tk.StringVar(value=tr('Seleziona la cartella contenente le fotografie.')); self.info=tk.StringVar(value=tr('Nessuna scansione')); self.stage=tk.StringVar(value=tr('In attesa')); self.filter=tk.StringVar(value=tr('Tutti i confronti')); self.sensitivity=tk.StringVar(value=tr('Equilibrata (5)')); self.crops=tk.BooleanVar(value=True); self.force=tk.BooleanVar(value=False); self.pageinfo=tk.StringVar(); self.selectioninfo=tk.StringVar(value=tr("0 selezionati")); self.detail=tk.StringVar(value=tr('Seleziona un confronto per esaminare le due foto.')); self.include=tk.BooleanVar(value=False)
        self.style=ttk.Style(self)
        self.make_ui(); self.bind("<F1>",lambda e:self.show_guide());self.bind("<Control-o>",lambda e:self.choose() if not self.busy else None);self.bind("<F5>",lambda e:self.refresh()); self.protocol('WM_DELETE_WINDOW',self.close); self.poll_timer=self.after(100,self.poll);self.theme_timer=self.after(4000,self.check_system_theme)
        self.bind('<Control-Shift-O>',lambda e:self.add_archive());self.bind('<Control-l>',lambda e:self.focus_search());self.bind('<Control-Prior>',lambda e:self.change_page(-1));self.bind('<Control-Next>',lambda e:self.change_page(1))
        self.bind('<F6>',lambda e:self.focus_panes());self.bind('<Shift-F6>',lambda e:self.focus_panes(True))
        self.file_drop=WindowsFileDrop(self,self.accept_drop);self.drop_hint.configure(text=tr('Trascina cartelle o fotografie qui' if self.file_drop.active else 'Scegli cartella (Ctrl+O)'))
        if self.scale_limited:self.status.set(tr('Scala adattata allo spazio disponibile sullo schermo.'))
        try:
            saved=self.preferences; p=Path(saved['root']);
            for path in saved.get('archives',[]):
                try:self.archives=normalize_roots([*self.archives,path])
                except (OSError,ValueError):pass
            if p.is_dir(): self.set_root(p)
        except Exception: pass
    def _resource(self,name): return resource(name)
    def _save_preferences(self): save_preferences(self.preferences)
    def controls(self):
        ready=bool(self.db) and not self.busy
        for w in [self.scan_btn,self.report_btn,self.bulk_btn,self.select_btn,self.all_btn,self.none_btn,self.restore_btn,self.left_btn,self.right_btn,self.open_btn,self.groups_btn,self.wipe_btn]: w.configure(state='normal' if ready else 'disabled')
        for w in [self.pick,self.cropcheck,self.forcecheck,self.hidecheck,self.gridcheck,self.qpreviewcheck,self.search_entry,self.add_archive_btn,self.all_archives_check,self.cross_btn,self.updates_btn,self.help_btn,self.diag_btn]:w.configure(state='disabled' if self.busy else 'normal')
        for w in [self.language_box,self.settings_language,self.combo,self.filterbox,self.archives_box,self.scale_box]:w.configure(state='disabled' if self.busy else 'readonly')
        for b in self.nav_buttons.values():b.configure(state='disabled' if self.busy else 'normal')
        scanning=self.busy and self.work_type=='scan'
        self.pause_btn.configure(state='normal' if scanning else 'disabled'); self.stop_btn.configure(state='normal' if scanning else 'disabled')
    def focus_panes(self,reverse=False):
        return cycle_focus(self,[self.nav_buttons[self.active_page],self.archives_box,self.search_entry,self.tree,self.scan_btn,self.updates_btn],reverse)
    def focus_search(self):
        if not self.busy:self.navigate('results');self.search_entry.focus_set()
    def accept_drop(self,paths):
        if self.busy:self.status.set(tr('Attendi il completamento dell’operazione prima di trascinare file.'));return
        folders,photo_count=dropped_archives(paths,EXT)
        if not folders:self.status.set(tr('Trascina cartelle o fotografie esistenti.'));return
        if photo_count and not messagebox.askyesno(tr('Aggiungi archivio…'),tr('Aggiungere le cartelle che contengono le fotografie trascinate? Nessuna scansione verrà avviata automaticamente.'),parent=self):return
        try:self.archives=normalize_roots([*self.archives,*folders]);self.set_root(folders[0]);self.navigate('scan');self.status.set(tr('Archivi aggiunti. Avvia la scansione quando desideri.'))
        except (OSError,ValueError) as e:messagebox.showerror(tr('Errore'),str(e),parent=self)
    def change_ui_scale(self,event=None):
        if self.busy:return
        try:value=int(self.scale_choice.get().rstrip('%'))
        except ValueError:return
        if value not in SCALES:return
        self.preferences['ui_scale']=value
        try:self._save_preferences();self.status.set(tr('Scala salvata. Riavvia il programma per applicarla.'))
        except OSError as e:messagebox.showerror(tr('Errore'),str(e),parent=self)

    def choose(self):
        p=filedialog.askdirectory(title=tr('Seleziona l’archivio fotografico'));
        if p: self.set_root(Path(p))
    def add_archive(self):
        if self.busy:return
        p=filedialog.askdirectory(title=tr('Aggiungi archivio…'))
        if p:
            try:self.archives=normalize_roots([*self.archives,p]);self.set_root(Path(p))
            except (OSError,ValueError) as e:messagebox.showerror(tr('Errore'),str(e))
    def switch_archive(self,event=None):
        if not self.busy and self.archive_choice.get():self.set_root(Path(self.archive_choice.get()))
    def set_root(self,p):
        if self.busy:return
        p=p.resolve();self.rootpath=p;self.db=cache_path(p,BASE)
        if p not in self.archives:
            # Choosing a single folder may intentionally reset an overlapping list.
            try:self.archives=normalize_roots([*self.archives,p])
            except ValueError:self.archives=[p]
        self.archives_box.configure(values=[str(x) for x in self.archives]);self.archive_choice.set(str(p));self.folder.set(str(p))
        self.preferences.update(root=str(p),archives=[str(x) for x in self.archives],language=i18n.LANG);save_preferences(self.preferences);self.refresh();self.controls()
    def change_language(self,event=None):
        if self.busy: return
        lang='it' if self.language_choice.get()=='Italiano' else 'en'
        if lang==i18n.LANG: return
        self.preferences.update(language=lang); save_preferences(self.preferences)
        self.restart_language=True; self.after_cancel(self.poll_timer); self.destroy()
    def check(self):
        while self.pause.is_set():
            if self.stop.wait(.15): raise Stop()
        if self.stop.is_set(): raise Stop()
    def emit(self,*args): self.events.put(args)
    def run(self,kind,fn):
        if self.busy: return
        self.busy=True; self.work_type=kind; self.stop.clear(); self.pause.clear(); self.start_progress(); self.pause_btn.configure(text=tr('Pausa')); self.controls(); self.status.set(tr('Operazione in corso…'))
        def worker():
            try: self.emit('done',fn())
            except Stop: self.emit('stopped')
            except Exception as e: self.emit('failed',str(e),traceback.format_exc())
        threading.Thread(target=worker,daemon=True).start()
    def start(self):
        if not self.rootpath or self.busy: return
        self.navigate('scan')
        threshold=int(self.sensitivity.get()[-2]); crops=self.crops.get(); force=self.force.get(); root=self.rootpath; db=self.db
        roots=list(self.archives) if self.scan_all.get() else [root]
        def work():
            total=cached=invalid=0;warnings=[]
            for i,archive in enumerate(roots,1):
                self.check()
                r=scan(archive,cache_path(archive,BASE),self.check,lambda phase,n,total,msg:self.emit('progress',phase,n,total,f'{i}/{len(roots)} · {archive.name} · {msg}'),threshold,crops,force)
                total+=r[0];cached+=r[1];invalid+=r[2];warnings.extend(r[3])
            return total,cached,invalid,warnings
        self.run('scan',work)
    def toggle_pause(self):
        if self.pause.is_set():
            if self._paused_at is not None:
                duration=time.monotonic()-self._paused_at;self._paused_total+=duration;self._phase_at+=duration;self._paused_at=None
            self.pause.clear(); self.pause_btn.configure(text=tr('Pausa')); self.status.set(tr('Scansione ripresa.'))
        else:
            self._paused_at=time.monotonic();self.pause.set(); self.pause_btn.configure(text=tr('Riprendi')); self.status.set(tr('Pausa richiesta: riprenderà dal punto raggiunto.'))
    def halt(self): self.stop.set(); self.pause.clear(); self.status.set(tr('Interruzione sicura in corso…'))
    def poll(self):
        try:
            while True:
                ev=self.events.get_nowait(); typ=ev[0]
                if typ=='progress':
                    _,phase,n,total,msg=ev; self.update_progress(phase,n,total,msg)
                else:
                    self.busy=False; self.controls(); self.refresh()
                    if typ=='done':
                        result=ev[1]; self.stage.set(tr('Operazione completata'));
                        if self.work_type=='scan':
                            total,cached,invalid,warnings=result; self.scan_pct.set('100%'); self.scan_counter.set(fmt_int(total)); self.scan_eta.set('—'); self.progress.configure(maximum=100,value=100);
                            for v in self.phase_vars.values():v.set(tr('Completata'))
                            self.status.set(tr(f'Analizzate {total} immagini; {cached} già in archivio; {invalid} non leggibili. {len(warnings)} errori di accesso.'));
                            if warnings: messagebox.showwarning(tr('Accesso parziale'),tr(f'{len(warnings)} cartelle non accessibili. Consulta il report CSV.'))
                        else: self.status.set(str(result)); messagebox.showinfo(tr('Operazione completata'),str(result))
                    elif typ=='stopped': self.stage.set(tr('Scansione interrotta')); self.status.set(tr('Risultati parziali. Avvia / riprendi per riutilizzare i file già analizzati.'))
                    else: self.stage.set(tr('Operazione non completata')); self.status.set(tr(ev[1])); (BASE/'ultimo_errore.log').write_text(ev[2],encoding='utf-8'); messagebox.showerror(tr('Errore'),tr(ev[1]))
                    if getattr(self,'closing',False): self.destroy(); return
        except queue.Empty: pass
        self.poll_timer=self.after(100,self.poll)
    def refresh(self):
        if not self.db or self.busy:return
        c=dbopen(self.db)
        try:
            counts=dict(c.execute('SELECT kind,count(*) FROM pairs GROUP BY kind').fetchall())
            files=[dict(r) for r in c.execute('SELECT path,size,features FROM files')]
            n=len(files);bad=sum(r['features']=='' for r in files)
            moves_data=[dict(r) for r in c.execute('SELECT source AS a,dest AS b,status AS details,id,at,reason FROM moves ORDER BY at DESC')]
            moves=[r for r in moves_data if r['details'] in ('moved','pending')]
            complete=c.execute("SELECT v FROM meta WHERE k='complete'").fetchone();self.complete=bool(complete and complete[0]=='1')
            present={r['path'] for r in files if Path(r['path']).is_file()}
            sizes={r['path']:r['size'] or 0 for r in files}
            jobs,_=plan_bulk([dict(r) for r in pair_rows(c,'exact')],exists=lambda p:p in present)
            recoverable=sum(sizes.get(p,0) for p,_,_ in jobs) if self.complete else 0
            quarantine_size=0
            for r in moves_data:
                r['kind']='moves'
                try:r['bsize']=Path(r['b']).stat().st_size if r['details'] in ('moved','pending') else 0
                except OSError:r['bsize']=0
                quarantine_size+=r['bsize']
            self.update_summary(n,counts,bad,len(moves),self.complete,recoverable,quarantine_size,len(moves_data))
            self.info.set(tr(f'{n:,} file  •  {counts.get("exact",0):,} identici  •  {counts.get("visual",0):,} visivi  •  {counts.get("crop",0):,} ritagli  •  {bad:,} non leggibili  •  {len(moves):,} in quarantena'.replace(',','.'))+(tr('  •  Risultati parziali') if not self.complete else ''))
            kind=self.filters.get(self.filter.get(),'all')
            if kind=='error': self.all_rows=[dict(r) for r in c.execute("SELECT path AS a,'' AS b,'error' AS kind,note AS details,w AS aw,h AS ah,size AS asize, features='' AS unreadable,sha FROM files WHERE features='' OR note<>'' ORDER BY path")]
            elif kind in QUALITY_LABELS:
                self.all_rows=[]
                for r in c.execute('SELECT f.path,f.w,f.h,f.size,q.metrics FROM files f JOIN quality_metrics q ON f.path=q.path ORDER BY f.path'):
                    metrics=json.loads(r['metrics'])
                    if kind in metrics.get('flags',[]) and r['path'] in present:self.all_rows.append(dict(a=r['path'],b='',kind='quality',quality_kind=kind,details=tr(QUALITY_LABELS[kind]),aw=r['w'],ah=r['h'],asize=r['size']))
            elif kind=='moves': self.all_rows=moves_data if self.view_mode=='history' else moves
            else:
                self.all_rows=[dict(r) for r in pair_rows(c,kind)]
                if not self.include.get(): self.all_rows=[r for r in self.all_rows if r['a'] in present and r['b'] in present]
        finally:c.close()
        self.apply_search()
    def render_page(self):
        self.tree.delete(*self.tree.get_children()); start=self.page*self.page_size
        for i,r in enumerate(self.rows[start:start+self.page_size],start):
            moving=r['kind']=='moves'
            self.tree.insert('', 'end',iid=str(i),values=(tr('Quarantena') if moving else tr(KINDS.get(r['kind'],'Quarantena')),r['a'] if moving else Path(r['a']).name,r['b'] if moving else Path(r['b']).name,tr(r['details']),r.get('at','').replace('T',' '),fmt_bytes(r.get('bsize',0)) if moving else ''))
        self.tree.selection_set([str(i) for i in range(start,min(start+self.page_size,len(self.rows))) if i in self.selected_indices])
        self.pageinfo.set(tr(f'{start+1 if self.rows else 0}–{min(start+self.page_size,len(self.rows))} di {len(self.rows)}')); self.update_selection_label()
        if self.grid_view.get() and self.view_mode=='results':self.render_gallery()
    def update_selection_label(self):
        self.selectioninfo.set(tr(f'{len(self.selected_indices):,} selezionati'.replace(',','.')))
        if getattr(self,"gallery_checks",None):self.sync_gallery()
    def sync_selection(self):
        visible={int(i) for i in self.tree.get_children()}; self.selected_indices.difference_update(visible); self.selected_indices.update(int(i) for i in self.tree.selection()); self.update_selection_label()
    def select_all(self,event=None):
        if not self.busy:
            self.selected_indices=set(range(len(self.rows))); self.tree.selection_set(self.tree.get_children()); self.update_selection_label()
        return 'break'
    def select_none(self):
        if not self.busy:
            self.selected_indices.clear(); self.tree.selection_remove(self.tree.selection()); self.update_selection_label(); self.clear_preview()
    def selected_rows(self):
        self.sync_selection(); return [self.rows[i] for i in sorted(self.selected_indices)]
    def change_page(self,d):
        if self.busy:return
        self.sync_selection(); self.page=max(0,min(self.page+d,max(0,(len(self.rows)-1)//self.page_size))); self.render_page(); self.clear_preview()
    def clear_preview(self):
        self.current=None; self.photos=[];self.preview_images=[None,None]; self.zoom=1
        for b in (self.left_btn,self.right_btn,self.wipe_btn):b.configure(state='disabled')
        self.detail.set(tr('Seleziona un confronto per esaminare le due foto.'))
        for label,desc in zip(self.labels,self.descriptions): label.configure(image='',text=tr('Nessuna anteprima')); desc.configure(text='')
    def selected(self,e=None):
        if self.busy:return
        self.sync_selection(); sel=self.tree.selection()
        if not sel: self.clear_preview(); return
        focused=self.tree.focus()
        i=int(focused if focused in sel else sel[0])
        if i>=len(self.rows):return
        r=self.rows[i]; self.current=r; self.photos=[];self.preview_images=[None,None];self.zoom=1
        self.detail.set(f'{tr(KINDS.get(r["kind"],"Quarantena"))}  •  {tr(r["details"])}'+(tr('  •  Verifica sempre prima di spostare.') if r['kind'] in ('visual','crop') else ''))
        if self.view_mode!='results' and not self.show_qpreview.get():return
        for i,key in enumerate(('a','b')):
            path=r[key]; label=self.labels[i]; desc=self.descriptions[i]; label.configure(image='',text=tr('Nessuna anteprima')); size=''
            if path and Path(path).is_file():
                try:
                    with Image.open(path) as src:
                        w,h=src.size
                        if src.getexif().get(274) in (5,6,7,8):w,h=h,w
                        src.draft('RGB',(1600,1200));im=ImageOps.exif_transpose(src);im.thumbnail((1600,1200));self.preview_images[i]=im.convert('RGB')
                        size=f'{w} × {h} px  ·  {fmt_bytes(Path(path).stat().st_size)}\n'
                except Exception: label.configure(text=tr('Anteprima non disponibile'))
            elif path: label.configure(text=tr('File non presente'))
            desc.configure(text=size+path)
        self.render_previews()
        comparable=r['kind'] in ('exact','visual','crop')
        for b in (self.left_btn,self.right_btn,self.wipe_btn):b.configure(state='normal' if comparable else 'disabled')
    def move_one(self,key):
        r=self.current
        if self.busy or not r or r['kind'] not in ('exact','visual','crop'): return
        path=r[key]; peer=r['b' if key=='a' else 'a']; exact=r['kind']=='exact'; msg=tr(f'Spostare in quarantena questo file?\n\n{path}\n\nNessuna cancellazione definitiva.')
        if not exact: msg+=tr('\n\nAttenzione: immagini simili possono essere fotografie diverse.')
        if not messagebox.askyesno(tr('Conferma spostamento'),msg): return
        self.move_jobs([(path,peer,r['kind'])])
    def bulk(self):
        if not self.db or self.busy:return
        if not self.complete: messagebox.showwarning(tr('Scansione incompleta'),tr('Completa la scansione prima dello spostamento massivo.'));return
        c=dbopen(self.db)
        try: rows=[dict(r) for r in pair_rows(c,'exact')]
        finally: c.close()
        self.confirm_bulk(rows)
    def bulk_selected(self):
        if not self.db or self.busy:return
        if not self.complete: messagebox.showwarning(tr('Scansione incompleta'),tr('Completa la scansione prima dello spostamento massivo.'));return
        self.confirm_bulk(self.selected_rows())
    def confirm_bulk(self,rows):
        jobs,skipped=plan_bulk(rows)
        counts={kind:sum(j[2]==kind for j in jobs) for kind in ('exact','visual','crop','error')}
        if not jobs: messagebox.showinfo(tr('Nessun file da spostare'),tr('Nessun candidato disponibile. Le voci di sola nota e le foto necessarie come riferimento sono escluse.')); return
        msg=tr(f'Risultati selezionati: {len(rows)}\nFile distinti da spostare: {len(jobs)}\n\n'
             f'Duplicati esatti: {counts["exact"]}\nSomiglianze visive: {counts["visual"]}\nPossibili ritagli: {counts["crop"]}\nFile non leggibili: {counts["error"]}\n'
             f'\nRisultati esclusi o già rappresentati da un altro confronto: {skipped}.\nPer ogni coppia spostata resta una foto di riferimento. Gli hash saranno ricontrollati. Nessuna cancellazione definitiva.')
        if counts['visual'] or counts['crop']: msg+=tr('\n\nATTENZIONE: le somiglianze e i ritagli possono includere fotografie diverse. La selezione massiva non equivale a una verifica manuale.')
        if counts['error']: msg+=tr('\n\nI file non leggibili possono avere un formato non supportato e potrebbero non essere danneggiati.')
        if messagebox.askyesno(tr('Conferma spostamento in quarantena'),msg,default='no'): self.move_jobs(jobs)
    def move_jobs(self,jobs):
        root=self.rootpath; db=self.db
        def work():
            c=dbopen(db); ok=0; errs=[]
            try:
                for i,(p,k,kind) in enumerate(jobs):
                    try: quarantine(root,c,p,kind,k); ok+=1
                    except Exception as e: errs.append(f'{p}: {tr(str(e))}')
                    self.emit('progress',tr('Spostamento in quarantena'),i+1,len(jobs),tr(f'{ok} spostati'))
            finally: c.close()
            if errs: (BASE/'errori_spostamento.txt').write_text('\n'.join(errs),encoding='utf-8')
            return tr(f'{ok} file spostati in quarantena. {len(errs)} non spostati.')+(tr(f'\nDettagli: {BASE / "errori_spostamento.txt"}') if errs else '')
        self.run('move',work)
    def restore_selected(self):
        if self.busy or self.filters[self.filter.get()]!='moves': messagebox.showinfo(tr('Ripristino'),tr('Seleziona Quarantena nei filtri, quindi seleziona un file.'));return
        rows=[r for r in self.selected_rows() if r['kind']=='moves' and r['details'] in ('moved','pending')];
        if not rows or not messagebox.askyesno(tr('Ripristino'),tr(f'Ripristinare {len(rows)} file selezionati nel percorso originale?')):return
        root=self.rootpath; db=self.db
        def work():
            c=dbopen(db); ok=0; errors=[]
            try:
                for r in rows:
                    try: restore(root,c,r['id']); ok+=1
                    except Exception as e: errors.append(tr(str(e)))
            finally: c.close()
            return tr(f'{ok} ripristinati; {len(errors)} non ripristinati.')+('\n'+ '\n'.join(errors[:5]) if errors else '')
        self.run('restore',work)
    def open_quarantine(self):
        if not self.rootpath:return
        p=self.rootpath/QUAR
        if not p.is_dir(): messagebox.showinfo(tr('Quarantena'),tr('Non è ancora presente una cartella di quarantena.'));return
        try: open_directory(p)
        except OSError as e: messagebox.showerror(tr('Errore'),str(e))
    def cross_archives(self):
        if self.busy:return
        if len(self.archives)<2:messagebox.showinfo(tr('Confronta archivi…'),tr('Servono almeno due archivi.'));return
        target=filedialog.asksaveasfilename(title=tr('Confronta archivi…'),defaultextension='.csv',initialfile='Confronto_archivi.csv',filetypes=[('CSV','*.csv')])
        if not target:return
        from archive_compare import exact_archive_report
        roots=list(self.archives)
        def work():
            groups,rows,skipped=exact_archive_report(roots,BASE,target,self.check)
            return f"{tr('Gruppi identici tra archivi')}: {groups}\n{tr('File verificati')}: {rows}\n{tr('File modificati o assenti')}: {skipped}\n{target}"
        self.run('report',work)

    def show_groups(self):
        if self.busy or not self.db:return
        c=dbopen(self.db)
        try:groups=similarity_groups(c.execute('SELECT a,b,kind FROM pairs'))
        finally:c.close()
        w=tk.Toplevel(self);w.title(tr('Gruppi di foto'));w.geometry('980x620');frame=ttk.Frame(w,padding=12);frame.pack(fill='both',expand=True)
        self.label(frame,'Gruppi collegati da confronti: non tutte le foto sono necessariamente identiche.',wraplength=900).pack(anchor='w')
        self.label(frame,'Visualizzazione limitata ai primi 250 gruppi. Nessuno spostamento da questa schermata.').pack(anchor='w')
        panes=ttk.Panedwindow(frame,orient='horizontal');panes.pack(fill='both',expand=True,pady=8)
        nav=ttk.Frame(panes);preview=ttk.Frame(panes,padding=6);panes.add(nav,weight=2);panes.add(preview,weight=1)
        tree=ttk.Treeview(nav,columns=('count',),show='tree headings');tree.heading('#0',text=tr('Gruppo / percorso'));tree.heading('count',text=tr('Foto'));tree.column('count',width=70,stretch=False);tree.column('#0',width=380)
        scroll=ttk.Scrollbar(nav,orient='vertical',command=tree.yview);tree.configure(yscrollcommand=scroll.set);scroll.pack(side='right',fill='y');tree.pack(fill='both',expand=True)
        image=ttk.Label(preview,style='Photo.TLabel',anchor='center',text=tr('Seleziona una foto del gruppo.'));image.pack(fill='both',expand=True)
        details=ttk.Label(preview,wraplength=300);details.pack(fill='x',pady=6);members={}
        for i,group in enumerate(groups[:250],1):
            parent=tree.insert('','end',text=f'{tr("Gruppo")} {i}',values=(len(group),))
            for path in group[:200]:
                item=tree.insert(parent,'end',text=Path(path).name);members[item]=path
            if len(group)>200:tree.insert(parent,'end',text=tr('Altri file non mostrati.'))
        def select(event=None):
            selected=tree.selection();path=members.get(selected[0]) if selected else None;image.configure(image='',text=tr('Seleziona una foto del gruppo.'));image.ref=None;details.configure(text='')
            if path:
                details.configure(text=path)
                try:
                    with Image.open(path) as src:
                        src.draft('RGB',(900,750));im=ImageOps.exif_transpose(src);im.thumbnail((340,400));image.ref=ImageTk.PhotoImage(im.convert('RGB'));image.configure(image=image.ref,text='')
                except (OSError,ValueError,Image.DecompressionBombError):image.configure(text=tr('Anteprima non disponibile'))
        tree.bind('<<TreeviewSelect>>',select);w.bind('<Escape>',lambda e:w.destroy())
    def report(self):
        if self.busy or not self.db:return
        p=filedialog.asksaveasfilename(title=tr('Esporta report'),defaultextension='.pdf',initialfile='FotoSfoltimento_report.pdf',filetypes=[('PDF','*.pdf'),('CSV','*.csv')]);
        if not p:return
        db=self.db
        def work():
            c=dbopen(db)
            try:
                if Path(p).suffix.casefold()=='.pdf':export_pdf(c,p)
                elif Path(p).suffix.casefold()=='.csv':
                    if Path(p).exists():raise FileExistsError(p)
                    export_report(c,p)
                else:raise ValueError(tr('Formato non supportato.'))
            finally:c.close()
            return tr('Report esportato')+'\n'+p
        self.run('report',work)

    def check_updates(self):
        if self.busy:return
        if not messagebox.askyesno(tr('Verifica aggiornamenti…'),tr('Contattare GitHub per verificare l’ultima release stabile? Nessun file verrà scaricato o installato.')):return
        from update_check import check_release
        def work():
            r=check_release('FotoSfoltimento',APP_VERSION)
            return tr('Nuova versione stabile disponibile.' if r['newer'] else 'Nessuna versione stabile più recente.')+'\n'+r['latest']+'\n'+r['url']
        self.run('update',work)
    def show_guide(self):
        if self.busy:return
        w=tk.Toplevel(self);w.title(tr('Guida (F1)'));w.geometry('700x485')
        text=tk.Text(w,wrap='word',padx=12,pady=12,bg=self.colors['card'],fg=self.colors['text']);text.pack(fill='both',expand=True)
        for line in ('Scegli una cartella, quindi avvia la scansione.','Puoi aggiungere più archivi: scansione in sequenza, confronti separati per archivio.','I duplicati esatti sono verificati con SHA-256. Le similitudini, i ritagli e la qualità sono suggerimenti da controllare.','Il confronto scorrevole e lo zoom permettono di esaminare le due foto.','La quarantena richiede conferma ed è reversibile. Nessuna eliminazione definitiva.','I report PDF e CSV restano sul PC. La verifica degli aggiornamenti è facoltativa e non installa nulla.','Su Windows trascina cartelle o foto nella finestra. Per le foto viene chiesta conferma della cartella; la scansione non parte automaticamente.','Scala interfaccia: dal 100% al 200%, adattata alla dimensione dello schermo al riavvio.','Scorciatoie: Ctrl+O (cartella), Ctrl+Maiusc+O (aggiungi archivio), Ctrl+L (ricerca), Ctrl+A (risultati), Ctrl+PagSu/PagGiù (pagine), F6/Maiusc+F6 (focus), F5 (aggiorna), F1 (guida).'):
            text.insert('end',tr(line)+'\n\n')
        text.configure(state='disabled');w.bind('<Escape>',lambda e:w.destroy())
    def show_diagnostics(self):
        if self.busy:return
        def work():
            import tempfile, sqlite3, PIL
            from photo_tools import measure_quality,comparison_image
            with tempfile.TemporaryDirectory() as d:
                c=dbopen(Path(d)/'diagnostic.sqlite3')
                try:assert c.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
                finally:c.close()
                a=Image.new('RGB',(64,64),'white');b=Image.new('RGB',(64,64),'black')
                assert 'bright' in measure_quality(a)['flags'] and 'dark' in measure_quality(b)['flags']
                assert comparison_image(a,b,.5,1,(64,64)).size==(64,64)
            return f'Python {sys.version.split()[0]}\nPillow {PIL.__version__}\nSQLite {sqlite3.sqlite_version}\n'+tr('Controlli sintetici locali riusciti. Nessun file personale analizzato.')
        self.run('diagnostic',work)

    def close(self):
        if self.busy:
            if self.work_type!='scan': messagebox.showinfo(tr('Attendere'),tr('Attendi il completamento dello spostamento o ripristino.'));return
            if messagebox.askyesno(tr('Esci'),tr('Interrompere la scansione? I dati analizzati saranno conservati.')): self.closing=True; self.halt()
        else:self.destroy()
    def destroy(self):
        if hasattr(self,"file_drop"):self.file_drop.close()
        for attr in ('theme_timer','poll_timer','_preview_timer','_search_timer'):
            timer=getattr(self,attr,None)
            if timer:
                try:self.after_cancel(timer)
                except tk.TclError:pass
                setattr(self,attr,None)
        super().destroy()

def main():
    if len(sys.argv)==3 and sys.argv[1]=='--self-test':
        from smoke_test import run_self_test
        return run_self_test(Path(sys.argv[2]))
    if len(sys.argv)==3 and sys.argv[1]=='--gui-test':
        from smoke_test import run_gui_test
        return run_gui_test(Path(sys.argv[2]))
    while True:
        app=App(); app.mainloop()
        if not app.restart_language: return 0

if __name__=='__main__': sys.exit(main())
