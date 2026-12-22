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
from dashboard_ui import DashboardUI, fmt_int, fmt_bytes, filter_rows

BASE=data_directory()
UI_FONT='Segoe UI' if sys.platform=='win32' else ('Helvetica' if sys.platform=='darwin' else 'DejaVu Sans')
BASE.mkdir(parents=True,exist_ok=True)
BG='#f4f6f9'; DARK='#17324d'; ACCENT='#176d75'; MUTED='#637284'
FILTERS={'Tutti i confronti':'all','Duplicati esatti':'exact','Somiglianze visive':'visual','Possibili ritagli':'crop','Non leggibili / note':'error','Quarantena':'moves'}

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
        super().__init__()
        self.preferences=load_preferences()
        set_language(self.preferences.get('language',system_language()))
        self.restart_language=False
        self.filters={tr(label):key for label,key in FILTERS.items()}
        self.title(tr('FotoSfoltimento 3.0 • Archivio fotografico')+' — Beta'); self.geometry(f'{min(1440,self.winfo_screenwidth()-35)}x{min(900,self.winfo_screenheight()-75)}'); self.minsize(min(1080,self.winfo_screenwidth()-35),min(680,self.winfo_screenheight()-75)); self.theme=self.preferences.get('theme','light'); self.page_size=300; self.all_rows=[]; self.complete=False
        self.rootpath=None; self.db=None; self.busy=False; self.pause=threading.Event(); self.stop=threading.Event(); self.events=queue.Queue(); self.rows=[]; self.selected_indices=set(); self.page=0; self.photos=[]; self.current=None
        self.folder=tk.StringVar(value=tr('Nessuna cartella selezionata')); self.status=tk.StringVar(value=tr('Seleziona la cartella contenente le fotografie.')); self.info=tk.StringVar(value=tr('Nessuna scansione')); self.stage=tk.StringVar(value=tr('In attesa')); self.filter=tk.StringVar(value=tr('Tutti i confronti')); self.sensitivity=tk.StringVar(value=tr('Equilibrata (5)')); self.crops=tk.BooleanVar(value=True); self.force=tk.BooleanVar(value=False); self.pageinfo=tk.StringVar(); self.selectioninfo=tk.StringVar(value=tr("0 selezionati")); self.detail=tk.StringVar(value=tr('Seleziona un confronto per esaminare le due foto.')); self.include=tk.BooleanVar(value=False)
        self.style=ttk.Style(self)
        self.make_ui(); self.protocol('WM_DELETE_WINDOW',self.close); self.poll_timer=self.after(100,self.poll)
        try:
            saved=self.preferences; p=Path(saved['root']);
            if p.is_dir(): self.set_root(p)
        except Exception: pass
    def _resource(self,name): return resource(name)
    def _save_preferences(self): save_preferences(self.preferences)
    def controls(self):
        ready=bool(self.db) and not self.busy
        for w in [self.scan_btn,self.report_btn,self.bulk_btn,self.select_btn,self.all_btn,self.none_btn,self.restore_btn,self.left_btn,self.right_btn,self.open_btn]: w.configure(state='normal' if ready else 'disabled')
        for w in [self.pick,self.cropcheck,self.forcecheck,self.hidecheck,self.gridcheck,self.qpreviewcheck,self.search_entry]:w.configure(state='disabled' if self.busy else 'normal')
        for w in [self.language_box,self.settings_language,self.combo,self.filterbox]:w.configure(state='disabled' if self.busy else 'readonly')
        for b in self.nav_buttons.values():b.configure(state='disabled' if self.busy else 'normal')
        scanning=self.busy and self.work_type=='scan'
        self.pause_btn.configure(state='normal' if scanning else 'disabled'); self.stop_btn.configure(state='normal' if scanning else 'disabled')
    def choose(self):
        p=filedialog.askdirectory(title=tr('Seleziona l’archivio fotografico'));
        if p: self.set_root(Path(p))
    def set_root(self,p):
        self.rootpath=p.resolve(); self.db=cache_path(self.rootpath,BASE); self.folder.set(str(self.rootpath)); self.preferences.update(root=str(self.rootpath),language=i18n.LANG); save_preferences(self.preferences); self.refresh(); self.controls()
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
        self.run('scan',lambda:scan(root,db,self.check,lambda *x:self.emit('progress',*x),threshold,crops,force))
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
    def report(self):
        if self.busy or not self.db:return
        p=filedialog.asksaveasfilename(title=tr('Esporta report'),defaultextension='.csv',initialfile='FotoSfoltimento_report.csv',filetypes=[('CSV','*.csv')]);
        if not p:return
        try:
            c=dbopen(self.db)
            try: export_report(c,p)
            finally: c.close()
            messagebox.showinfo(tr('Report esportato'),p)
        except Exception as e: messagebox.showerror(tr('Errore'),tr(str(e)))
    def close(self):
        if self.busy:
            if self.work_type!='scan': messagebox.showinfo(tr('Attendere'),tr('Attendi il completamento dello spostamento o ripristino.'));return
            if messagebox.askyesno(tr('Esci'),tr('Interrompere la scansione? I dati analizzati saranno conservati.')): self.closing=True; self.halt()
        else:self.destroy()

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
