# Copyright (c) 2026 Pietro Morena. SPDX-License-Identifier: MIT
import os, sys, threading, queue, traceback, time, json
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageOps, ImageTk
from motore import *
from i18n import tr, set_language, system_language
import i18n
from platform_support import data_directory, open_directory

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

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.preferences=load_preferences()
        set_language(self.preferences.get('language',system_language()))
        self.restart_language=False
        self.filters={tr(label):key for label,key in FILTERS.items()}
        self.title(tr('FotoSfoltimento 2.1 • Archivio fotografico')); self.geometry(f'{min(1320,self.winfo_screenwidth()-40)}x{min(860,self.winfo_screenheight()-90)}'); self.minsize(min(1100,self.winfo_screenwidth()-40),min(680,self.winfo_screenheight()-90)); self.configure(bg=BG)
        self.rootpath=None; self.db=None; self.busy=False; self.pause=threading.Event(); self.stop=threading.Event(); self.events=queue.Queue(); self.rows=[]; self.selected_indices=set(); self.page=0; self.photos=[]; self.current=None
        self.folder=tk.StringVar(value=tr('Nessuna cartella selezionata')); self.status=tk.StringVar(value=tr('Seleziona la cartella contenente le fotografie.')); self.info=tk.StringVar(value=tr('Nessuna scansione')); self.stage=tk.StringVar(value=tr('In attesa')); self.filter=tk.StringVar(value=tr('Tutti i confronti')); self.sensitivity=tk.StringVar(value=tr('Equilibrata (5)')); self.crops=tk.BooleanVar(value=True); self.force=tk.BooleanVar(value=False); self.pageinfo=tk.StringVar(); self.selectioninfo=tk.StringVar(value=tr("0 selezionati")); self.detail=tk.StringVar(value=tr('Seleziona un confronto per esaminare le due foto.')); self.include=tk.BooleanVar(value=False)
        self.style=ttk.Style(self); self.style.theme_use('clam'); self.style.configure('.',font=(UI_FONT,10)); self.style.configure('TFrame',background=BG); self.style.configure('TLabel',background=BG,foreground=DARK); self.style.configure('TButton',padding=(11,6)); self.style.configure('Accent.TButton',background=ACCENT,foreground='white'); self.style.map('Accent.TButton',background=[('disabled','#a3b6b7'),('active','#12565d')]); self.style.configure('Treeview',rowheight=27,background='white',fieldbackground='white',foreground=DARK); self.style.configure('Treeview.Heading',padding=6,background='#e8eef4',foreground=DARK); self.style.map('Treeview',background=[('selected','#cce6e8')],foreground=[('selected',DARK)]); self.style.configure('Horizontal.TProgressbar',background=ACCENT,troughcolor='#dee6ed'); self.style.configure('TCheckbutton',background=BG)
        self.make_ui(); self.protocol('WM_DELETE_WINDOW',self.close); self.poll_timer=self.after(100,self.poll)
        try:
            saved=self.preferences; p=Path(saved['root']);
            if p.is_dir(): self.set_root(p)
        except Exception: pass
    def make_ui(self):
        header=tk.Frame(self,bg=DARK,padx=22,pady=14); header.pack(fill='x')
        try:
            self.iconphoto(True,ImageTk.PhotoImage(Image.open(resource('assets/logo.png'))))
        except Exception: pass
        self.language_choice=tk.StringVar(value='Italiano' if i18n.LANG=='it' else 'English')
        language_panel=tk.Frame(header,bg=DARK); language_panel.pack(side='right',anchor='n')
        tk.Label(language_panel,text='Lingua / Language',bg=DARK,fg='#c6d6e5').pack(anchor='e')
        self.language_box=ttk.Combobox(language_panel,textvariable=self.language_choice,values=['Italiano','English'],state='readonly',width=11); self.language_box.pack(anchor='e'); self.language_box.bind('<<ComboboxSelected>>',self.change_language)
        tk.Label(header,text='FotoSfoltimento 2.1',font=(UI_FONT,23,'bold'),bg=DARK,fg='white').pack(anchor='w'); tk.Label(header,text=tr('Archivio fotografico  •  Analisi locale e quarantena reversibile'),font=(UI_FONT,10),bg=DARK,fg='#c6d6e5').pack(anchor='w'); tk.Label(header,text='© 2026 Pietro Morena  •  MIT',font=(UI_FONT,9),bg=DARK,fg='#c6d6e5').pack(anchor='w')
        top=ttk.Frame(self,padding=(18,12)); top.pack(fill='x'); top.columnconfigure(1,weight=1)
        self.pick=ttk.Button(top,text=tr('Scegli cartella…'),command=self.choose); self.pick.grid(row=0,column=0,padx=(0,12)); ttk.Label(top,textvariable=self.folder,font=(UI_FONT,11,'bold'),wraplength=790).grid(row=0,column=1,sticky='w'); self.scan_btn=ttk.Button(top,text=tr('Avvia / riprendi scansione'),style='Accent.TButton',command=self.start); self.scan_btn.grid(row=0,column=2,padx=4)
        opts=ttk.Frame(top); opts.grid(row=1,column=0,columnspan=3,sticky='ew',pady=(9,0)); ttk.Label(opts,text=tr('Sensibilità visiva:')).pack(side='left'); self.combo=ttk.Combobox(opts,textvariable=self.sensitivity,values=[tr('Prudente (3)'),tr('Equilibrata (5)'),tr('Ampia (7)')],state='readonly',width=19); self.combo.pack(side='left',padx=6); self.cropcheck=ttk.Checkbutton(opts,text=tr('Cerca ritagli centrali'),variable=self.crops); self.cropcheck.pack(side='left',padx=10); self.forcecheck=ttk.Checkbutton(opts,text=tr('Rileggi tutti i file'),variable=self.force); self.forcecheck.pack(side='left',padx=6); self.pause_btn=ttk.Button(opts,text=tr('Pausa'),command=self.toggle_pause,state='disabled'); self.pause_btn.pack(side='right'); self.stop_btn=ttk.Button(opts,text=tr('Interrompi'),command=self.halt,state='disabled'); self.stop_btn.pack(side='right',padx=6)
        self.progress=ttk.Progressbar(top,mode='determinate'); self.progress.grid(row=2,column=0,columnspan=3,sticky='ew',pady=(11,3)); ttk.Label(top,textvariable=self.stage).grid(row=3,column=0,columnspan=3,sticky='w'); ttk.Label(top,textvariable=self.info,foreground=ACCENT,font=(UI_FONT,10,'bold')).grid(row=4,column=0,columnspan=3,sticky='w',pady=(5,0))
        body=ttk.Frame(self,padding=(18,0,18,8)); body.pack(fill='both',expand=True)
        toolbar=ttk.Frame(body); toolbar.pack(fill='x',pady=(3,8)); ttk.Label(toolbar,text=tr('Risultati'),font=(UI_FONT,15,'bold')).pack(side='left'); self.filterbox=ttk.Combobox(toolbar,textvariable=self.filter,values=list(self.filters),state='readonly',width=25); self.filterbox.pack(side='left',padx=12); self.filterbox.bind('<<ComboboxSelected>>',lambda _:self.refresh()); self.hidecheck=ttk.Checkbutton(toolbar,text=tr('Mostra anche coppie non più presenti'),variable=self.include,command=self.refresh); self.hidecheck.pack(side='left'); self.report_btn=ttk.Button(toolbar,text=tr('Esporta CSV…'),command=self.report); self.report_btn.pack(side='right')
        panes=ttk.Panedwindow(body,orient='vertical'); panes.pack(fill='both',expand=True)
        listpane=ttk.Frame(panes); panes.add(listpane,weight=2)
        cols=('tipo','a','b','score'); self.tree=ttk.Treeview(listpane,columns=cols,show='headings',selectmode='extended',height=9)
        for name,label,w in [('tipo',tr('Tipo'),155),('a',tr('Foto consigliata / originale'),390),('b',tr('Altra foto / destinazione'),390),('score',tr('Dettagli'),180)]: self.tree.heading(name,text=label); self.tree.column(name,width=w,minwidth=90,stretch=True)
        sb=ttk.Scrollbar(listpane,orient='vertical',command=self.tree.yview); self.tree.configure(yscrollcommand=sb.set); sb.pack(side='right',fill='y'); self.tree.pack(fill='both',expand=True); self.tree.bind('<<TreeviewSelect>>',self.selected); self.tree.bind('<Control-a>',self.select_all); self.tree.bind('<Control-A>',self.select_all)
        if sys.platform=='darwin': self.tree.bind('<Command-a>',self.select_all); self.tree.bind('<Command-A>',self.select_all)
        nav=ttk.Frame(listpane); nav.pack(fill='x',pady=4); ttk.Button(nav,text=tr('‹ Precedente'),command=lambda:self.change_page(-1)).pack(side='left'); ttk.Button(nav,text=tr('Successiva ›'),command=lambda:self.change_page(1)).pack(side='left',padx=4); ttk.Label(nav,textvariable=self.pageinfo).pack(side='left',padx=10); self.bulk_btn=ttk.Button(nav,text=tr('Sposta tutti gli identici…'),command=self.bulk); self.bulk_btn.pack(side='right'); 
        selectionbar=ttk.Frame(listpane); selectionbar.pack(fill='x',pady=(0,5)); self.all_btn=ttk.Button(selectionbar,text=tr('Seleziona tutti (tutte le pagine)'),command=self.select_all); self.all_btn.pack(side='left'); self.none_btn=ttk.Button(selectionbar,text=tr('Deseleziona tutti'),command=self.select_none); self.none_btn.pack(side='left',padx=6); ttk.Label(selectionbar,textvariable=self.selectioninfo,foreground=ACCENT,font=(UI_FONT,10,'bold')).pack(side='left',padx=8); self.select_btn=ttk.Button(selectionbar,text=tr('Sposta selezionati in quarantena…'),style='Accent.TButton',command=self.bulk_selected); self.select_btn.pack(side='right')
        preview=ttk.Frame(panes,padding=(0,6,0,0)); panes.add(preview,weight=3); ttk.Label(preview,textvariable=self.detail,wraplength=1100).pack(anchor='w',pady=(0,6)); pictures=ttk.Frame(preview); pictures.pack(fill='both',expand=True); self.labels=[]; self.descriptions=[]
        for i,title in enumerate([tr('FOTO CONSIGLIATA'),tr('ALTRA FOTO')]):
            frame=tk.Frame(pictures,bg='white',highlightbackground='#d6dfe7',highlightthickness=1); frame.pack(side='left',fill='both',expand=True,padx=(0,5) if i==0 else (5,0)); tk.Label(frame,text=title,bg='white',fg=ACCENT,font=(UI_FONT,10,'bold')).pack(anchor='w',padx=10,pady=(8,0)); img=tk.Label(frame,bg='white',fg=MUTED,text=tr('Nessuna anteprima')); img.pack(fill='both',expand=True); self.labels.append(img); desc=tk.Label(frame,bg='white',fg=DARK,wraplength=470,justify='left',font=(UI_FONT,9)); desc.pack(fill='x',padx=10,pady=5); self.descriptions.append(desc)
        actions=ttk.Frame(preview); actions.pack(fill='x',pady=(8,0)); self.left_btn=ttk.Button(actions,text=tr('Sposta foto sinistra…'),command=lambda:self.move_one('a')); self.left_btn.pack(side='left'); self.right_btn=ttk.Button(actions,text=tr('Sposta foto destra…'),command=lambda:self.move_one('b')); self.right_btn.pack(side='left',padx=6); self.restore_btn=ttk.Button(actions,text=tr('Ripristina dalla quarantena…'),command=self.restore_selected); self.restore_btn.pack(side='right'); ttk.Button(actions,text=tr('Apri quarantena'),command=self.open_quarantine).pack(side='right',padx=5)
        ttk.Label(self,textvariable=self.status,background='#e8eef4',padding=(18,8),wraplength=1100).pack(fill='x',side='bottom'); self.controls()
    def controls(self):
        ready=bool(self.db) and not self.busy
        for w in [self.scan_btn,self.report_btn,self.bulk_btn,self.select_btn,self.all_btn,self.none_btn,self.restore_btn,self.left_btn,self.right_btn]: w.configure(state='normal' if ready else 'disabled')
        self.language_box.configure(state='disabled' if self.busy else 'readonly'); self.pick.configure(state='disabled' if self.busy else 'normal'); self.combo.configure(state='disabled' if self.busy else 'readonly'); self.cropcheck.configure(state='disabled' if self.busy else 'normal'); self.forcecheck.configure(state='disabled' if self.busy else 'normal'); self.filterbox.configure(state='disabled' if self.busy else 'readonly'); self.hidecheck.configure(state='disabled' if self.busy else 'normal')
        self.pause_btn.configure(state='normal' if self.busy and self.work_type=='scan' else 'disabled'); self.stop_btn.configure(state='normal' if self.busy and self.work_type=='scan' else 'disabled')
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
        self.busy=True; self.work_type=kind; self.stop.clear(); self.pause.clear(); self.pause_btn.configure(text=tr('Pausa')); self.controls(); self.status.set(tr('Operazione in corso…'))
        def worker():
            try: self.emit('done',fn())
            except Stop: self.emit('stopped')
            except Exception as e: self.emit('failed',str(e),traceback.format_exc())
        threading.Thread(target=worker,daemon=True).start()
    def start(self):
        if not self.rootpath: return
        threshold=int(self.sensitivity.get()[-2]); crops=self.crops.get(); force=self.force.get(); root=self.rootpath; db=self.db
        self.run('scan',lambda:scan(root,db,self.check,lambda *x:self.emit('progress',*x),threshold,crops,force))
    def toggle_pause(self):
        if self.pause.is_set(): self.pause.clear(); self.pause_btn.configure(text=tr('Pausa')); self.status.set(tr('Scansione ripresa.'))
        else: self.pause.set(); self.pause_btn.configure(text=tr('Riprendi')); self.status.set(tr('Pausa richiesta: riprenderà dal punto raggiunto.'))
    def halt(self): self.stop.set(); self.pause.clear(); self.status.set(tr('Interruzione sicura in corso…'))
    def poll(self):
        try:
            while True:
                ev=self.events.get_nowait(); typ=ev[0]
                if typ=='progress':
                    _,phase,n,total,msg=ev; self.progress.configure(maximum=max(total,1),value=n if total else 0); self.stage.set(f'{tr(phase)}: {n:,}'.replace(',','.')+(f' / {total:,}'.replace(',','.') if total else '')+(f'  •  {tr(msg)}' if msg else ''))
                else:
                    self.busy=False; self.controls(); self.refresh()
                    if typ=='done':
                        result=ev[1]; self.stage.set(tr('Operazione completata'));
                        if self.work_type=='scan':
                            total,cached,invalid,warnings=result; self.status.set(tr(f'Analizzate {total} immagini; {cached} già in archivio; {invalid} non leggibili. {len(warnings)} errori di accesso.'));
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
            counts=dict(c.execute('SELECT kind,count(*) FROM pairs GROUP BY kind').fetchall()); n=c.execute('SELECT count(*) FROM files').fetchone()[0]; bad=c.execute("SELECT count(*) FROM files WHERE features='' ").fetchone()[0]; moves=c.execute("SELECT count(*) FROM moves WHERE status IN ('moved','pending')").fetchone()[0]; complete=c.execute("SELECT v FROM meta WHERE k='complete'").fetchone(); self.complete=bool(complete and complete[0]=='1'); self.info.set(tr(f'{n:,} file  •  {counts.get("exact",0):,} identici  •  {counts.get("visual",0):,} visivi  •  {counts.get("crop",0):,} ritagli  •  {bad:,} non leggibili  •  {moves:,} in quarantena'.replace(',','.'))+(tr('  •  Risultati parziali') if not self.complete else ''))
            kind=self.filters[self.filter.get()]
            if kind=='error': self.rows=[dict(r) for r in c.execute("SELECT path AS a,'' AS b,'error' AS kind,note AS details,w AS aw,h AS ah,size AS asize, features='' AS unreadable,sha FROM files WHERE features='' OR note<>'' ORDER BY path")]
            elif kind=='moves': self.rows=[dict(r) for r in c.execute("SELECT source AS a,dest AS b,'moves' AS kind,status AS details,id FROM moves ORDER BY at DESC")]
            else:
                self.rows=[dict(r) for r in pair_rows(c,kind)];
                if not self.include.get():
                    present={r['path'] for r in c.execute('SELECT path FROM files') if Path(r['path']).is_file()}; self.rows=[r for r in self.rows if r['a'] in present and r['b'] in present]
        finally:c.close()
        self.page=0; self.selected_indices.clear(); self.render_page(); self.current=None; self.clear_preview()
    def render_page(self):
        self.tree.delete(*self.tree.get_children()); start=self.page*300
        for i,r in enumerate(self.rows[start:start+300],start):
            self.tree.insert('', 'end',iid=str(i),values=(tr(KINDS.get(r['kind'],'Quarantena')),Path(r['a']).name,Path(r['b']).name,tr(r['details'])))
        self.tree.selection_set([str(i) for i in range(start,min(start+300,len(self.rows))) if i in self.selected_indices])
        self.pageinfo.set(tr(f'{start+1 if self.rows else 0}–{min(start+300,len(self.rows))} di {len(self.rows)}')); self.update_selection_label()
    def update_selection_label(self):
        self.selectioninfo.set(tr(f'{len(self.selected_indices):,} selezionati'.replace(',','.')))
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
        self.sync_selection(); self.page=max(0,min(self.page+d,max(0,(len(self.rows)-1)//300))); self.render_page(); self.clear_preview()
    def clear_preview(self):
        self.current=None; self.photos=[]; self.detail.set(tr('Seleziona un confronto per esaminare le due foto.'));
        for label,desc in zip(self.labels,self.descriptions): label.configure(image='',text=tr('Nessuna anteprima')); desc.configure(text='')
    def selected(self,e=None):
        self.sync_selection(); sel=self.tree.selection();
        if not sel: self.clear_preview(); return
        r=self.rows[int(sel[0])]; self.current=r; self.photos=[]; self.detail.set(f'{tr(KINDS.get(r["kind"],"Quarantena"))}  •  {tr(r["details"])}'+(tr('  •  Verifica sempre prima di spostare.') if r['kind'] in ('visual','crop') else ''))
        for i,key in enumerate(('a','b')):
            path=r[key]; label=self.labels[i]; desc=self.descriptions[i]; label.configure(image='',text=tr('Nessuna anteprima')); size=''
            if path and Path(path).is_file():
                try:
                    with Image.open(path) as src:
                        im=ImageOps.exif_transpose(src); w,h=im.size; im.thumbnail((max(250,min(550,self.winfo_width()//2-80)),max(120,min(270,self.winfo_height()//3-55)))); photo=ImageTk.PhotoImage(im.convert('RGBA')); self.photos.append(photo); label.configure(image=photo,text=''); size=f'{w} × {h} px  ·  {Path(path).stat().st_size/1024/1024:.2f} MB\n'
                except Exception: label.configure(text=tr('Anteprima non disponibile'))
            elif path: label.configure(text=tr('File non presente'))
            desc.configure(text=size+path)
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
