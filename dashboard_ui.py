# Copyright (c) 2026 Pietro Morena. SPDX-License-Identifier: MIT
"""Desktop dashboard presentation. No file mutation or scan logic lives here."""
import sys
import time
from pathlib import Path
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageOps, ImageTk
from i18n import tr
import i18n
from photo_tools import advanced_filter, comparison_image
from desktop_tools import scaled, SCALES
from platform_support import APP_VERSION

UI_FONT = 'Segoe UI'
THEMES = {
    'light': dict(bg='#f3f5f9', card='#ffffff', alt='#edf1f7', line='#dce2eb',
                  text='#17243a', muted='#5f6e81', accent='#087870', accent_soft='#dff4ee',
                  teal='#086d65', green='#107d61', amber='#946018', sidebar='#ffffff',
                  nav='#536477', nav_active='#dff4ee', button_text='#ffffff', photo='#e1e6ed',
                  photo_text='#35495f', disabled='#e4e9ef', disabled_text='#546476'),
    'dark': dict(bg='#111925', card='#172231', alt='#1c2a3b', line='#304055',
                 text='#e7edf5', muted='#a4b4c8', accent='#65d5c7', accent_soft='#19403e',
                 teal='#92e8dc', green='#6ed7ac', amber='#f5c46e', sidebar='#172231',
                 nav='#a4b4c8', nav_active='#19403e', button_text='#0c312b', photo='#0d1521',
                 photo_text='#a4b4c8', disabled='#304055', disabled_text='#9eafc5'),
}
THEME_CHOICES=('auto','light','dark')
def windows_theme():
    if sys.platform=='win32':
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER,r'Software\Microsoft\Windows\CurrentVersion\Themes\Personalize') as key:
                light,_=winreg.QueryValueEx(key,'AppsUseLightTheme')
            return 'light' if light else 'dark'
        except (OSError,ValueError,TypeError):
            pass
    return 'light'
NAV = ('home','scan','results','quarantine','history','settings')
NAV_LABELS = dict(zip(NAV,('Panoramica','Scansione','Risultati','Quarantena','Cronologia','Impostazioni')))
def fmt_int(n):
    v=f'{int(n):,}'
    return v.replace(',','.') if i18n.LANG=='it' else v

def fmt_bytes(n):
    n=max(0,int(n or 0))
    for unit,scale in [('GB',1024**3),('MB',1024**2),('KB',1024)]:
        if n>=scale:
            value=f'{n/scale:.1f}'
            return f'{value.replace(".",",") if i18n.LANG=="it" else value} {unit}'
    return f'{n} B'

def fmt_duration(seconds):
    if seconds is None: return '—'
    s=max(0,int(seconds)); h,s=divmod(s,3600); m,s=divmod(s,60)
    return (f'{h} h ' if h else '')+(f'{m} min ' if m else '')+f'{s} s'

def filter_rows(rows,query):
    return advanced_filter(rows,query)

class DashboardUI:
    def apply_theme(self, theme=None, persist=False):
        if theme in THEME_CHOICES:self.theme=theme
        if getattr(self,'theme',None) not in THEME_CHOICES:self.theme='auto'
        self.appearance=windows_theme() if self.theme=='auto' else self.theme
        c=THEMES[self.appearance]; self.colors=c
        self.configure(bg=c['bg'])
        s=self.style
        s.theme_use('clam')
        s.configure('.',font=(UI_FONT,10),background=c['bg'],foreground=c['text'])
        for name,bg in [('TFrame','bg'),('Card.TFrame','card'),('Alt.TFrame','alt'),('Side.TFrame','sidebar'),('Photo.TFrame','photo')]:
            s.configure(name,background=c[bg])
        for name,bg,fg,size,weight in [
            ('TLabel','bg','text',10,'normal'),('Title.TLabel','bg','text',24,'bold'),
            ('Subtitle.TLabel','bg','muted',10,'normal'),('Muted.TLabel','bg','muted',9,'normal'),
            ('Card.TLabel','card','text',10,'normal'),('CardTitle.TLabel','card','text',12,'bold'),
            ('CardMuted.TLabel','card','muted',9,'normal'),('CardBig.TLabel','card','text',25,'bold'),
            ('CardAccent.TLabel','card','accent',11,'bold'),('CardGood.TLabel','card','green',10,'bold'),
            ('Side.TLabel','sidebar','nav',10,'normal'),('SideBrand.TLabel','sidebar','text',13,'bold'),
            ('SideMuted.TLabel','sidebar','nav',9,'normal'),('Photo.TLabel','photo','photo_text',10,'normal'),
            ('Status.TLabel','card','muted',9,'normal')]:
            s.configure(name,background=c[bg],foreground=c[fg],font=(UI_FONT,size,weight))
        s.configure('TButton',padding=(9,6),background=c['card'],foreground=c['text'],bordercolor=c['line'],lightcolor=c['line'],darkcolor=c['line'],relief='flat')
        s.map('TButton',background=[('disabled',c['disabled']),('active',c['accent_soft'])],foreground=[('disabled',c['disabled_text'])],bordercolor=[('focus',c['accent'])])
        s.configure('Accent.TButton',background=c['accent'],foreground=c['button_text'],bordercolor=c['accent'],lightcolor=c['accent'],darkcolor=c['accent'],font=(UI_FONT,10,'bold'))
        s.map('Accent.TButton',background=[('disabled',c['disabled']),('active',c['teal'])],foreground=[('disabled',c['disabled_text']),('active',c['button_text'])])
        for name,fill in [('Nav.TButton','sidebar'),('NavActive.TButton','nav_active')]:
            s.configure(name,background=c[fill],foreground=c['accent'] if name=='NavActive.TButton' else c['nav'],bordercolor=c[fill],lightcolor=c[fill],darkcolor=c[fill],anchor='w',padding=(12,9),font=(UI_FONT,10,'bold' if name=='NavActive.TButton' else 'normal'))
            s.map(name,background=[('active',c['nav_active']),('disabled',c['sidebar'])],foreground=[('disabled',c['disabled_text'])])
        s.configure('Treeview',background=c['card'],fieldbackground=c['card'],foreground=c['text'],rowheight=scaled(self.ui_ratio,31),bordercolor=c['line'])
        s.configure('Treeview.Heading',padding=6,background=c['alt'],foreground=c['muted'],font=(UI_FONT,9,'bold'),bordercolor=c['line'])
        s.map('Treeview',background=[('selected',c['accent_soft'])],foreground=[('selected',c['text'])])
        s.configure('TCombobox',fieldbackground=c['card'],background=c['card'],foreground=c['text'],arrowcolor=c['text'],selectbackground=c['accent_soft'],selectforeground=c['text'])
        s.map('TCombobox',fieldbackground=[('readonly',c['card']),('disabled',c['disabled'])],foreground=[('disabled',c['disabled_text']),('readonly',c['text'])])
        self.option_add('*TCombobox*Listbox.background',c['card']); self.option_add('*TCombobox*Listbox.foreground',c['text'])
        self.option_add('*TCombobox*Listbox.selectBackground',c['accent_soft']); self.option_add('*TCombobox*Listbox.selectForeground',c['text'])
        s.configure('TEntry',fieldbackground=c['card'],foreground=c['text'],insertcolor=c['text'],bordercolor=c['line'])
        s.configure('TScrollbar',background=c['alt'],troughcolor=c['bg'],arrowcolor=c['text'])
        for st,bg in [('TCheckbutton','bg'),('Card.TCheckbutton','card')]:
            s.configure(st,background=c[bg],foreground=c['text'],indicatorbackground=c['card'])
            s.map(st,background=[('active',c[bg])],foreground=[('disabled',c['disabled_text'])])
        s.configure('Horizontal.TProgressbar',background=c['accent'],troughcolor=c['line'],bordercolor=c['line'],lightcolor=c['accent'],darkcolor=c['accent'],thickness=13)
        s.configure('TPanedwindow',background=c['bg']);s.configure('Sash',sashthickness=7)
        s.configure('Card.TRadiobutton',background=c['card'],foreground=c['text']);s.map('Card.TRadiobutton',background=[('active',c['card'])])
        s.configure('TSeparator',background=c['line'])
        if hasattr(self,'settings_canvas'):self.settings_canvas.configure(bg=c['bg'])
        if hasattr(self,'gallery_canvas'):
            self.gallery_canvas.configure(bg=c['card'],highlightbackground=c['line'])
        if hasattr(self,'theme_choice'):self.theme_choice.set(tr(dict(auto='Sistema',light='Chiaro',dark='Scuro')[self.theme]))
        if hasattr(self,'theme_buttons'):
            for key,widget in self.theme_buttons.items():widget.configure(style='Accent.TButton' if key==self.theme else 'TButton')
        if hasattr(self,'distribution'):self.draw_distribution()
        if persist:
            self.preferences['theme']=self.theme
            try:self._save_preferences()
            except OSError as e:self.status.set(str(e))
    def check_system_theme(self):
        if self.theme=='auto' and windows_theme()!=self.appearance:self.apply_theme('auto')
        self.theme_timer=self.after(4000,self.check_system_theme)

    def card(self,parent,padding=15):return ttk.Frame(parent,style='Card.TFrame',padding=padding)
    def label(self,parent,text='',style='TLabel',**kw):return ttk.Label(parent,text=tr(text),style=style,**kw)
    def page_header(self,parent,title,sub,action=None,command=None):
        box=ttk.Frame(parent);box.pack(fill='x',pady=(0,12));box.columnconfigure(0,weight=1)
        self.label(box,title,'Title.TLabel').grid(row=0,column=0,sticky='w')
        self.label(box,sub,'Subtitle.TLabel',wraplength=690).grid(row=1,column=0,sticky='w',pady=(4,0))
        if action:return ttk.Button(box,text=tr(action),command=command,style='Accent.TButton').grid(row=0,column=1,rowspan=2,sticky='e',padx=(8,0))
        return box

    def make_ui(self):
        self.theme_buttons={};self.nav_buttons={};self.pages={};self.view_mode='results';self.active_page='home'
        self.search=tk.StringVar();self.grid_view=tk.BooleanVar(value=False);self.show_qpreview=tk.BooleanVar(value=False)
        self.gallery_refs=[];self.gallery_checks={};self.preview_images=[None,None];self.zoom=1.0;self._preview_timer=None
        self.scan_pct=tk.StringVar(value='—');self.scan_counter=tk.StringVar(value='—');self.scan_eta=tk.StringVar(value='—')
        self.scan_elapsed=tk.StringVar(value='—');self.scan_message=tk.StringVar(value=tr('Nessuna scansione'))
        self.phase_names=('Ricerca immagini','Analisi file','Confronto visivo');self.phase_vars={p:tk.StringVar(value=tr('In attesa')) for p in self.phase_names}
        self.summary={k:tk.StringVar(value='0') for k in ('files','pairs','exact','visual','crop','bad','moves','recoverable','quarantine_size')}
        self.summary['recoverable'].set('—');self.summary['quarantine_size'].set('—')
        self.scan_state=tk.StringVar(value=tr('Nessuna scansione'))
        self.move_state=tk.StringVar(value=tr('Nessun file in quarantena'))
        self.history_state=tk.StringVar(value=tr('Nessuna operazione registrata'))
        self.apply_theme()
        shell=ttk.Frame(self);shell.pack(fill='both',expand=True);shell.rowconfigure(0,weight=1);shell.columnconfigure(1,weight=1)
        side=ttk.Frame(shell,style='Side.TFrame',padding=(12,16));side.grid(row=0,column=0,sticky='ns');side.columnconfigure(0,weight=1)
        brand=ttk.Frame(side,style='Side.TFrame');brand.pack(fill='x',pady=(0,19))
        try:
            with Image.open(self._resource('assets/logo.png')) as im:
                self.app_icon=ImageTk.PhotoImage(im.copy());self.iconphoto(True,self.app_icon)
                im.thumbnail((42,42));self.sidebar_logo=ImageTk.PhotoImage(im.copy())
            ttk.Label(brand,image=self.sidebar_logo,style='Side.TLabel').pack(side='left',padx=(0,7))
        except (OSError,tk.TclError):pass
        brandtext=ttk.Frame(brand,style='Side.TFrame');brandtext.pack(side='left')
        self.label(brandtext,'FotoSfoltimento','SideBrand.TLabel').pack(anchor='w')
        self.label(brandtext,'Pietro Morena Software','SideMuted.TLabel').pack(anchor='w')
        self.label(side,'ARCHIVIO','SideMuted.TLabel').pack(anchor='w',padx=9,pady=(8,4))
        for key in NAV:
            if key=='history':self.label(side,'STRUMENTI','SideMuted.TLabel').pack(anchor='w',padx=9,pady=(26,4))
            button=ttk.Button(side,text=tr(NAV_LABELS[key]),style='Nav.TButton',width=19,command=lambda k=key:self.navigate(k))
            button.pack(fill='x',pady=2);self.nav_buttons[key]=button
        footer=ttk.Frame(side,style='Side.TFrame');footer.pack(side='bottom',fill='x',pady=(16,0))
        self.label(footer,'Elaborazione locale','SideMuted.TLabel').pack(anchor='w',pady=(0,8))
        self.label(footer,'Pietro Morena','SideBrand.TLabel').pack(anchor='w');self.label(footer,'Open source · MIT','SideMuted.TLabel').pack(anchor='w')
        workspace=ttk.Frame(shell);workspace.grid(row=0,column=1,sticky='nsew');workspace.rowconfigure(1,weight=1);workspace.columnconfigure(0,weight=1)
        top=ttk.Frame(workspace,style='Card.TFrame',padding=(17,9));top.grid(row=0,column=0,sticky='ew')
        self.crumb=tk.StringVar(value=tr('Panoramica'));ttk.Label(top,textvariable=self.crumb,style='CardTitle.TLabel').pack(side='left')
        self.language_choice=tk.StringVar(value='Italiano' if i18n.LANG=='it' else 'English')
        self.language_box=ttk.Combobox(top,textvariable=self.language_choice,values=['Italiano','English'],state='readonly',width=9)
        self.language_box.pack(side='right',padx=(8,0));self.language_box.bind('<<ComboboxSelected>>',self.change_language)
        for k,name in [('dark','Scuro'),('light','Chiaro'),('auto','Sistema')]:
            b=ttk.Button(top,text=tr(name),command=lambda k=k:self.apply_theme(k,True));b.pack(side='right',padx=2);self.theme_buttons[k]=b
        self.page_host=ttk.Frame(workspace,padding=(18,14));self.page_host.grid(row=1,column=0,sticky='nsew');self.page_host.columnconfigure(0,weight=1);self.page_host.rowconfigure(0,weight=1)
        for key in ('home','scan','results','settings'):
            f=ttk.Frame(self.page_host);f.grid(row=0,column=0,sticky='nsew');self.pages[key]=f
        self.pages['quarantine']=self.pages['results'];self.pages['history']=self.pages['results']
        self.make_home(self.pages['home']);self.make_scan(self.pages['scan']);self.make_results(self.pages['results']);self.make_settings(self.pages['settings'])
        bottom=ttk.Frame(workspace,style='Card.TFrame',padding=(12,6));bottom.grid(row=2,column=0,sticky='ew');bottom.columnconfigure(0,weight=1)
        self.status_label=ttk.Label(bottom,textvariable=self.status,style='Status.TLabel',wraplength=760,justify='left');self.status_label.grid(row=0,column=0,sticky='w')
        self.label(bottom,APP_VERSION,'Status.TLabel').grid(row=0,column=1,sticky='e',padx=(8,0))
        bottom.bind('<Configure>',lambda e:self.status_label.configure(wraplength=max(200,e.width-125)))
        self.apply_theme();self.navigate('home',initial=True);self.controls()

    def make_home(self,p):
        self.page_header(p,'Panoramica','Organizza il tuo archivio fotografico in modo sicuro.','Nuova scansione',lambda:self.navigate('scan'))
        cards=ttk.Frame(p);cards.pack(fill='x',pady=(0,12))
        for col,(key,title,detail) in enumerate([
            ('files','Foto analizzate','File nell’archivio di scansione'),
            ('pairs','Coppie rilevate','Confronti registrati'),
            ('recoverable','Spazio recuperabile','Stima dei soli duplicati esatti'),
            ('moves','In quarantena','File registrati come spostati')]):
            cards.columnconfigure(col,weight=1,uniform='stat')
            f=self.card(cards,12);f.grid(row=0,column=col,sticky='nsew',padx=(0,8) if col<3 else 0)
            self.label(f,title,'CardTitle.TLabel',wraplength=180).pack(anchor='w')
            ttk.Label(f,textvariable=self.summary[key],style='CardBig.TLabel').pack(anchor='w',pady=(9,3))
            self.label(f,detail,'CardMuted.TLabel',wraplength=175).pack(anchor='w')
        middle=ttk.Frame(p);middle.pack(fill='both',expand=True,pady=(0,12));middle.columnconfigure(0,weight=3);middle.columnconfigure(1,weight=2);middle.rowconfigure(0,weight=1)
        last=self.card(middle);last.grid(row=0,column=0,sticky='nsew',padx=(0,8))
        self.label(last,'Archivio selezionato','CardTitle.TLabel').pack(anchor='w')
        ttk.Label(last,textvariable=self.folder,style='CardAccent.TLabel',wraplength=430,justify='left').pack(fill='x',anchor='w',pady=(13,9))
        ttk.Label(last,textvariable=self.scan_state,style='CardGood.TLabel').pack(anchor='w',pady=(0,12))
        ttk.Separator(last).pack(fill='x',pady=7)
        ttk.Label(last,textvariable=self.info,style='CardMuted.TLabel',wraplength=420,justify='left').pack(fill='x',pady=5)
        ttk.Button(last,text=tr('Apri risultati'),command=lambda:self.navigate('results')).pack(side='bottom',anchor='e')
        dist=self.card(middle);dist.grid(row=0,column=1,sticky='nsew',padx=(8,0))
        self.label(dist,'Tipologia dei risultati','CardTitle.TLabel').pack(anchor='w')
        self.distribution=tk.Canvas(dist,height=115,highlightthickness=0,borderwidth=0);self.distribution.pack(fill='both',expand=True,pady=(10,3))
        self.distribution.bind('<Configure>',lambda e:self.draw_distribution())
        self.dist_vars={}
        for key,title in [('exact','Duplicati esatti'),('visual','Somiglianze visive'),('crop','Possibili ritagli')]:
            row=ttk.Frame(dist,style='Card.TFrame');row.pack(fill='x',pady=3)
            self.label(row,title,'CardMuted.TLabel').pack(side='left');ttk.Label(row,textvariable=self.summary[key],style='Card.TLabel').pack(side='right')
        q=self.card(p);q.pack(fill='x');self.label(q,'Quarantena','CardTitle.TLabel').grid(row=0,column=0,sticky='w')
        ttk.Label(q,textvariable=self.move_state,style='CardMuted.TLabel',wraplength=500).grid(row=1,column=0,sticky='w',pady=(4,0))
        q.columnconfigure(0,weight=1);ttk.Button(q,text=tr('Gestisci quarantena'),command=lambda:self.navigate('quarantine')).grid(row=0,column=1,rowspan=2,sticky='e',padx=(8,0))
        self.label(p,'Nessuna eliminazione definitiva. Gli spostamenti richiedono conferma.','Muted.TLabel',wraplength=750).pack(anchor='w',pady=(10,0))

    def draw_distribution(self):
        if not hasattr(self,'summary'):return
        cv=self.distribution;c=self.colors;cv.configure(bg=c['card']);cv.delete('all')
        width=max(10,cv.winfo_width());height=max(10,cv.winfo_height())
        if width<25 or height<25:return
        counts=[]
        for k in ('exact','visual','crop'):
            try:counts.append(int(self.summary[k].get().replace('.','').replace(',','')))
            except ValueError:counts.append(0)
        total=sum(counts);diam=min(125,width-8,height-8);x=(width-diam)/2;y=(height-diam)/2
        cv.create_oval(x,y,x+diam,y+diam,fill=c['line'],outline='')
        start=90
        for n,color in zip(counts,(c['accent'],c['teal'],c['amber'])):
            if n and total:
                arc=-360*n/total
                if n==total:cv.create_oval(x,y,x+diam,y+diam,fill=color,outline='')
                else:cv.create_arc(x,y,x+diam,y+diam,start=start,extent=arc,fill=color,outline='')
                start+=arc
        gap=diam*0.19
        cv.create_oval(x+gap,y+gap,x+diam-gap,y+diam-gap,fill=c['card'],outline='')
        cv.create_text(width/2,height/2,text=fmt_int(total),font=(UI_FONT,18,'bold'),fill=c['text'])

    def make_scan(self,p):
        self.page_header(p,'Scansione','Controlla l’avanzamento e personalizza la ricerca dei doppioni.')
        body=ttk.Frame(p);body.pack(fill='both',expand=True);body.columnconfigure(0,weight=3);body.columnconfigure(1,weight=2);body.rowconfigure(0,weight=1)
        left=ttk.Frame(body);left.grid(row=0,column=0,sticky='nsew',padx=(0,8))
        right=ttk.Frame(body);right.grid(row=0,column=1,sticky='nsew',padx=(8,0))
        progress=self.card(left);progress.pack(fill='x',pady=(0,12))
        self.label(progress,'Analisi delle fotografie','CardTitle.TLabel').pack(anchor='w')
        top=ttk.Frame(progress,style='Card.TFrame');top.pack(fill='x',pady=(9,4))
        ttk.Label(top,textvariable=self.scan_pct,style='CardBig.TLabel').pack(side='left')
        duration=ttk.Frame(top,style='Card.TFrame');duration.pack(side='right')
        self.label(duration,'Tempo residuo della fase','CardMuted.TLabel').pack(anchor='e');ttk.Label(duration,textvariable=self.scan_eta,style='CardAccent.TLabel').pack(anchor='e')
        ttk.Label(progress,textvariable=self.scan_counter,style='CardMuted.TLabel').pack(anchor='w')
        self.progress=ttk.Progressbar(progress,mode='determinate');self.progress.pack(fill='x',pady=(13,8))
        ttk.Label(progress,textvariable=self.stage,style='CardAccent.TLabel',wraplength=480).pack(fill='x',anchor='w')
        ttk.Label(progress,textvariable=self.scan_message,style='CardMuted.TLabel',wraplength=480).pack(fill='x',pady=(4,8))
        elapsed=ttk.Frame(progress,style='Card.TFrame');elapsed.pack(fill='x',pady=(5,0))
        self.label(elapsed,'Tempo trascorso:','CardMuted.TLabel').pack(side='left');ttk.Label(elapsed,textvariable=self.scan_elapsed,style='Card.TLabel').pack(side='left',padx=5)
        buttons=ttk.Frame(progress,style='Card.TFrame');buttons.pack(fill='x',pady=(12,0))
        self.pause_btn=ttk.Button(buttons,text=tr('Pausa'),command=self.toggle_pause);self.pause_btn.pack(side='left',padx=(0,6))
        self.stop_btn=ttk.Button(buttons,text=tr('Interrompi'),command=self.halt);self.stop_btn.pack(side='left')
        phases=self.card(left);phases.pack(fill='both',expand=True)
        self.label(phases,'Fasi della scansione','CardTitle.TLabel').pack(anchor='w',pady=(0,9))
        for k in self.phase_names:
            row=ttk.Frame(phases,style='Card.TFrame');row.pack(fill='x',pady=7);self.label(row,k,'Card.TLabel').pack(side='left')
            ttk.Label(row,textvariable=self.phase_vars[k],style='CardAccent.TLabel').pack(side='right')
        source=self.card(right);source.pack(fill='x',pady=(0,12))
        self.label(source,'Cartella di origine','CardTitle.TLabel').pack(anchor='w')
        ttk.Label(source,textvariable=self.folder,style='Card.TLabel',wraplength=325,justify='left').pack(fill='x',pady=(11,9))
        self.pick=ttk.Button(source,text=tr('Scegli cartella…'),command=self.choose);self.pick.pack(fill='x',pady=3)
        self.drop_hint=self.label(source,'Scegli cartella (Ctrl+O)','CardMuted.TLabel',wraplength=scaled(self.ui_ratio,280));self.drop_hint.pack(anchor='w',pady=4)
        self.add_archive_btn=ttk.Button(source,text=tr('Aggiungi archivio…'),command=self.add_archive);self.add_archive_btn.pack(fill='x',pady=3)
        self.archives_box=ttk.Combobox(source,textvariable=self.archive_choice,values=[],state='readonly',width=22);self.archives_box.pack(fill='x',pady=3);self.archives_box.bind('<<ComboboxSelected>>',self.switch_archive)
        self.all_archives_check=ttk.Checkbutton(source,text=tr('Scansiona tutti gli archivi'),variable=self.scan_all,style='Card.TCheckbutton');self.all_archives_check.pack(anchor='w',pady=3)
        self.cross_btn=ttk.Button(source,text=tr('Confronta archivi…'),command=self.cross_archives);self.cross_btn.pack(fill='x',pady=3)
        self.scan_btn=ttk.Button(source,text=tr('Avvia / riprendi scansione'),style='Accent.TButton',command=self.start);self.scan_btn.pack(fill='x',pady=(5,0))
        options=self.card(right);options.pack(fill='x',pady=(0,12));self.label(options,'Opzioni di scansione','CardTitle.TLabel').pack(anchor='w')
        self.label(options,'Sensibilità visiva:','CardMuted.TLabel').pack(anchor='w',pady=(12,4))
        self.combo=ttk.Combobox(options,textvariable=self.sensitivity,values=[tr('Prudente (3)'),tr('Equilibrata (5)'),tr('Ampia (7)')],state='readonly');self.combo.pack(fill='x')
        self.cropcheck=ttk.Checkbutton(options,text=tr('Cerca ritagli centrali'),variable=self.crops,style='Card.TCheckbutton');self.cropcheck.pack(anchor='w',pady=(13,3))
        self.forcecheck=ttk.Checkbutton(options,text=tr('Rileggi tutti i file'),variable=self.force,style='Card.TCheckbutton');self.forcecheck.pack(anchor='w',pady=3)
        self.label(right,'Analisi in sola lettura. Le fotografie originali non vengono modificate durante la scansione.','Muted.TLabel',wraplength=320,justify='left').pack(anchor='w',pady=5)

    def make_results(self,p):
        head=ttk.Frame(p);head.pack(fill='x',pady=(0,10));head.columnconfigure(0,weight=1)
        self.result_title=tk.StringVar(value=tr('Risultati e confronto'));self.result_sub=tk.StringVar(value=tr('Verifica sempre le fotografie prima di spostarle.'))
        ttk.Label(head,textvariable=self.result_title,style='Title.TLabel').grid(row=0,column=0,sticky='w')
        ttk.Label(head,textvariable=self.result_sub,style='Subtitle.TLabel',wraplength=680).grid(row=1,column=0,sticky='w',pady=(3,0))
        exports=ttk.Frame(head);exports.grid(row=0,column=1,rowspan=2,sticky='e',padx=(8,0))
        self.report_btn=ttk.Button(exports,text=tr('Esporta report…'),command=self.report);self.report_btn.pack(side='left')
        self.groups_btn=ttk.Button(exports,text=tr('Gruppi di foto…'),command=self.show_groups);self.groups_btn.pack(side='left',padx=(4,0))
        # Live metrics from the existing scan database, not inferred stats.
        self.result_summary=ttk.Frame(p);self.result_summary.pack(fill='x',pady=(0,8))
        for i,(label,key) in enumerate([('Foto analizzate','files'),('Duplicati esatti','exact'),('Spazio recuperabile','recoverable')]):
            self.result_summary.columnconfigure(i,weight=1,uniform='resultstat')
            f=self.card(self.result_summary,8);f.grid(row=0,column=i,sticky='nsew',padx=(0,7) if i<2 else 0)
            self.label(f,label,'CardMuted.TLabel').pack(anchor='w')
            ttk.Label(f,textvariable=self.summary[key],style='CardBig.TLabel').pack(anchor='w',pady=(2,0))
        self.q_summary=ttk.Frame(p)
        for i,(label,key) in enumerate([('File in quarantena','moves'),('Dimensione totale','quarantine_size')]):
            self.q_summary.columnconfigure(i,weight=1,uniform='qstat')
            f=self.card(self.q_summary,9);f.grid(row=0,column=i,sticky='nsew',padx=(0,8))
            self.label(f,label,'CardMuted.TLabel').pack(anchor='w');ttk.Label(f,textvariable=self.summary[key],style='CardBig.TLabel').pack(anchor='w',pady=2)
        self.q_summary.columnconfigure(2,weight=1,uniform='qstat')
        f=self.card(self.q_summary,9);f.grid(row=0,column=2,sticky='nsew')
        self.label(f,'Stato dei file','CardMuted.TLabel').pack(anchor='w');self.label(f,'Ripristinabili','CardTitle.TLabel').pack(anchor='w',pady=(7,2))
        self.q_note=self.label(p,'Quarantena reversibile. I file possono essere ripristinati nella posizione originale.','Muted.TLabel',wraplength=730)
        tools=ttk.Frame(p,style='Card.TFrame',padding=(8,6));tools.pack(fill='x',pady=(0,9));tools.columnconfigure(2,weight=1);self.result_tools=tools
        self.filterbox=ttk.Combobox(tools,textvariable=self.filter,values=list(self.filters),state='readonly',width=23)
        self.filterbox.grid(row=0,column=0,sticky='w',padx=(0,8));self.filterbox.bind('<<ComboboxSelected>>',self.filter_change)
        self.hidecheck=ttk.Checkbutton(tools,text=tr('Mostra anche coppie non più presenti'),variable=self.include,command=self.refresh,style='Card.TCheckbutton')
        self.hidecheck.grid(row=1,column=0,columnspan=3,sticky='w',pady=(5,0))
        self.search_entry=ttk.Entry(tools,textvariable=self.search,width=18);self.search_entry.grid(row=0,column=2,sticky='ew',padx=4)
        self.label(tools,'Cerca file:','CardMuted.TLabel').grid(row=0,column=1,sticky='e')
        self.label(tools,'Ricerca: ext:jpg, type:visual o più parole','CardMuted.TLabel').grid(row=1,column=3,sticky='e',padx=3)
        self.gridcheck=ttk.Checkbutton(tools,text=tr('Griglia'),variable=self.grid_view,command=self.toggle_grid,style='Card.TCheckbutton');self.gridcheck.grid(row=0,column=3,padx=(8,0))
        self.qpreviewcheck=ttk.Checkbutton(tools,text=tr('Mostra anteprima'),variable=self.show_qpreview,command=self.toggle_quarantine_preview,style='Card.TCheckbutton')
        # Put the photographs above the table; drag the sash to resize.
        self.panes=ttk.Panedwindow(p,orient='vertical');self.panes.pack(fill='both',expand=True)
        self.listpane=self.card(self.panes,8);self.panes.add(self.listpane,weight=1)
        self.tree_frame=ttk.Frame(self.listpane,style='Card.TFrame');self.tree_frame.pack(fill='both',expand=True)
        cols=('tipo','a','b','score','at','size')
        self.tree=ttk.Treeview(self.tree_frame,columns=cols,show='headings',selectmode='extended',height=3,displaycolumns=('tipo','a','b','score'))
        for name,title,w in [('tipo','Tipo',104),('a','Foto consigliata / originale',125),('b','Altra foto / destinazione',125),('score','Dettagli',130),('at','Spostato il',125),('size','Dimensione',83)]:
            self.tree.heading(name,text=tr(title));self.tree.column(name,width=w,minwidth=60,stretch=True)
        scroll=ttk.Scrollbar(self.tree_frame,orient='vertical',command=self.tree.yview);scroll.pack(side='right',fill='y');self.tree.configure(yscrollcommand=scroll.set)
        sx=ttk.Scrollbar(self.tree_frame,orient='horizontal',command=self.tree.xview);sx.pack(side='bottom',fill='x');self.tree.configure(xscrollcommand=sx.set)
        self.tree.pack(fill='both',expand=True);self.tree.bind('<<TreeviewSelect>>',self.selected)
        for binding in ('<Control-a>','<Control-A>'):
            self.tree.bind(binding,self.select_all)
        self.gallery_frame=ttk.Frame(self.listpane,style='Card.TFrame')
        self.gallery_canvas=tk.Canvas(self.gallery_frame,highlightthickness=0,borderwidth=0,bg=self.colors['card'])
        gscroll=ttk.Scrollbar(self.gallery_frame,orient='vertical',command=self.gallery_canvas.yview);gscroll.pack(side='right',fill='y');self.gallery_canvas.configure(yscrollcommand=gscroll.set);self.gallery_canvas.pack(fill='both',expand=True)
        self.gallery_inner=ttk.Frame(self.gallery_canvas,style='Card.TFrame')
        self.gallery_window=self.gallery_canvas.create_window((0,0),window=self.gallery_inner,anchor='nw')
        self.gallery_inner.bind('<Configure>',lambda e:self.gallery_canvas.configure(scrollregion=self.gallery_canvas.bbox('all')))
        self.gallery_canvas.bind('<Configure>',lambda e:self.gallery_canvas.itemconfigure(self.gallery_window,width=e.width))
        nav=ttk.Frame(self.listpane,style='Card.TFrame');nav.pack(fill='x',pady=(6,0))
        ttk.Button(nav,text='‹',width=3,command=lambda:self.change_page(-1)).pack(side='left');ttk.Button(nav,text='›',width=3,command=lambda:self.change_page(1)).pack(side='left',padx=4)
        ttk.Label(nav,textvariable=self.pageinfo,style='CardMuted.TLabel').pack(side='left',padx=6)
        self.preview=self.card(self.panes,8);self.panes.insert(0,self.preview,weight=4)
        phead=ttk.Frame(self.preview,style='Card.TFrame');phead.pack(fill='x',pady=(0,5))
        self.label(phead,'Confronto fotografico','CardTitle.TLabel').pack(side='left')
        self.wipe_btn=ttk.Button(phead,text=tr('Confronto scorrevole…'),command=self.show_wipe);self.wipe_btn.pack(side='left',padx=5)
        ttk.Button(phead,text='−',width=2,command=lambda:self.set_zoom(-.25)).pack(side='right')
        ttk.Button(phead,text='+',width=2,command=lambda:self.set_zoom(.25)).pack(side='right',padx=3)
        ttk.Button(phead,text=tr('Adatta'),command=lambda:self.set_zoom(0)).pack(side='right',padx=3)
        ttk.Label(self.preview,textvariable=self.detail,style='CardMuted.TLabel',wraplength=530,justify='left').pack(fill='x',pady=(0,6))
        pics=ttk.Frame(self.preview,style='Card.TFrame');pics.pack(fill='both',expand=True);pics.rowconfigure(0,weight=1)
        self.labels=[];self.descriptions=[];self.photo_titles=[];self.photo_buttons=[]
        for i,k in enumerate(('a','b')):
            pics.columnconfigure(i,weight=1,uniform='photo')
            f=ttk.Frame(pics,style='Card.TFrame',padding=5);f.grid(row=0,column=i,sticky='nsew',padx=(0,4) if i==0 else (4,0));f.rowconfigure(1,weight=1);f.columnconfigure(0,weight=1)
            title=self.label(f,'FOTO CONSIGLIATA' if i==0 else 'ALTRA FOTO','CardAccent.TLabel');title.grid(row=0,column=0,sticky='w',pady=(0,4));self.photo_titles.append(title)
            image=ttk.Label(f,text=tr('Nessuna anteprima'),style='Photo.TLabel',anchor='center');image.grid(row=1,column=0,sticky='nsew')
            image.bind('<Configure>',self.schedule_preview);image.bind('<Double-Button-1>',lambda e,i=i:self.full_preview(i));self.labels.append(image)
            desc=ttk.Label(f,style='CardMuted.TLabel',wraplength=220,justify='left');desc.grid(row=2,column=0,sticky='ew',pady=(6,5));self.descriptions.append(desc)
            f.bind('<Configure>',lambda e,w=desc:w.configure(wraplength=max(110,e.width-12)))
            button=ttk.Button(f,text=tr('Sposta foto sinistra…' if i==0 else 'Sposta foto destra…'),command=lambda k=k:self.move_one(k),style='Accent.TButton' if i else 'TButton');button.grid(row=3,column=0,sticky='ew');self.photo_buttons.append(button)
        self.left_btn,self.right_btn=self.photo_buttons
        self.label(self.preview,'Doppio clic sulla foto per ingrandire.','CardMuted.TLabel').pack(anchor='w',pady=(7,0))
        self.actionbar=ttk.Frame(p,style='Card.TFrame',padding=(8,7));self.actionbar.pack(fill='x',pady=(9,0));self.actionbar.columnconfigure(4,weight=1)
        ttk.Label(self.actionbar,textvariable=self.selectioninfo,style='CardAccent.TLabel').grid(row=0,column=0,columnspan=2,sticky='w',padx=(0,5))
        self.bulk_btn=ttk.Button(self.actionbar,text=tr('Sposta tutti gli identici…'),command=self.bulk);self.bulk_btn.grid(row=0,column=4,sticky='e')
        self.all_btn=ttk.Button(self.actionbar,text=tr('Seleziona tutti (tutte le pagine)'),command=self.select_all);self.all_btn.grid(row=1,column=0,padx=(0,5),pady=(5,0),sticky='w')
        self.none_btn=ttk.Button(self.actionbar,text=tr('Deseleziona tutti'),command=self.select_none);self.none_btn.grid(row=1,column=1,padx=(0,5),pady=(5,0))
        self.select_btn=ttk.Button(self.actionbar,text=tr('Sposta selezionati in quarantena…'),style='Accent.TButton',command=self.bulk_selected);self.select_btn.grid(row=1,column=2,columnspan=3,sticky='e',pady=(5,0))
        self.restore_btn=ttk.Button(self.actionbar,text=tr('Ripristina dalla quarantena…'),command=self.restore_selected,style='Accent.TButton')
        self.open_btn=ttk.Button(self.actionbar,text=tr('Apri quarantena'),command=self.open_quarantine)
        self.search.trace_add('write',self.schedule_search)

    def make_settings(self,p):
        self.page_header(p,'Impostazioni','Personalizza FotoSfoltimento senza modificare il tuo archivio.')
        panel=ttk.Frame(p);panel.pack(fill='both',expand=True)
        self.settings_canvas=tk.Canvas(panel,bg=self.colors['bg'],highlightthickness=0,takefocus=0)
        scrollbar=ttk.Scrollbar(panel,orient='vertical',command=self.settings_canvas.yview);scrollbar.pack(side='right',fill='y')
        self.settings_canvas.configure(yscrollcommand=scrollbar.set);self.settings_canvas.pack(side='left',fill='both',expand=True)
        p=ttk.Frame(self.settings_canvas);window=self.settings_canvas.create_window(0,0,anchor='nw',window=p)
        p.bind('<Configure>',lambda e:self.settings_canvas.configure(scrollregion=self.settings_canvas.bbox('all')))
        self.settings_canvas.bind('<Configure>',lambda e:self.settings_canvas.itemconfigure(window,width=e.width))
        self.settings_canvas.bind('<MouseWheel>',lambda e:self.settings_canvas.yview_scroll(-int(e.delta/120),'units'))
        f=self.card(p);f.pack(fill='x',pady=(0,12));self.label(f,'Aspetto','CardTitle.TLabel').pack(anchor='w')
        scale=ttk.Frame(f,style='Card.TFrame');scale.pack(fill='x',pady=5);self.label(scale,'Scala interfaccia (al riavvio)','Card.TLabel').pack(side='left')
        self.scale_choice=tk.StringVar(value=f'{self.ui_scale}%');self.scale_box=ttk.Combobox(scale,textvariable=self.scale_choice,values=[f'{i}%' for i in SCALES],state='readonly',width=7);self.scale_box.pack(side='left',padx=8);self.scale_box.bind('<<ComboboxSelected>>',self.change_ui_scale)
        self.theme_choice=tk.StringVar(value=tr(dict(auto='Sistema',light='Chiaro',dark='Scuro')[self.theme]))
        for key,t in [('auto','Sistema'),('light','Chiaro'),('dark','Scuro')]:
            ttk.Radiobutton(f,text=tr(t),variable=self.theme_choice,value=tr(t),style='Card.TRadiobutton',command=lambda k=key:self.apply_theme(k,True)).pack(anchor='w',pady=5)
        self.label(f,'Lingua / Language','CardTitle.TLabel').pack(anchor='w',pady=(16,5))
        self.settings_language=ttk.Combobox(f,textvariable=self.language_choice,values=['Italiano','English'],state='readonly',width=12)
        self.settings_language.pack(anchor='w');self.settings_language.bind('<<ComboboxSelected>>',self.change_language)
        g=self.card(p);g.pack(fill='x')
        self.label(g,'Informazioni','CardTitle.TLabel').pack(anchor='w')
        self.label(g,f'FotoSfoltimento {APP_VERSION} · Pietro Morena','Card.TLabel').pack(anchor='w',pady=8)
        self.label(g,'Open source · Licenza MIT','CardMuted.TLabel').pack(anchor='w')
        self.label(g,'Nessuna connessione di rete necessaria.','CardMuted.TLabel').pack(anchor='w',pady=(4,0))
        actions=ttk.Frame(g,style='Card.TFrame');actions.pack(fill='x',pady=8)
        self.updates_btn=ttk.Button(actions,text=tr('Verifica aggiornamenti…'),command=self.check_updates);self.updates_btn.pack(side='left',padx=(0,5))
        self.help_btn=ttk.Button(actions,text=tr('Guida (F1)'),command=self.show_guide);self.help_btn.pack(side='left')
        self.diag_btn=ttk.Button(actions,text=tr('Diagnostica…'),command=self.show_diagnostics);self.diag_btn.pack(side='left',padx=5)

    def navigate(self,key,initial=False):
        if key not in self.pages:return
        if self.busy and not initial:return
        self.active_page=key
        self.crumb.set(tr(NAV_LABELS[key]))
        self.pages[key].tkraise()
        for k,b in self.nav_buttons.items():b.configure(style='NavActive.TButton' if key==k else 'Nav.TButton')
        if key in ('results','quarantine','history'):
            old=self.view_mode
            if key!=old or initial:
                self.view_mode=key
                if key=='results':
                    self.filter.set(tr('Tutti i confronti'))
                else:
                    self.filter.set(tr('Quarantena'));self.grid_view.set(False)
                self.search.set('')
                self.set_results_layout()
                self.refresh()
        self.controls()

    def filter_change(self,event=None):
        if self.filters.get(self.filter.get())=='moves':self.navigate('quarantine')
        else:self.refresh()

    def set_results_layout(self):
        quarantine=self.view_mode!='results'
        self.result_title.set(tr('Cronologia' if self.view_mode=='history' else ('Quarantena' if quarantine else 'Risultati e confronto')))
        self.result_sub.set(tr('Registro degli spostamenti e ripristini dell’archivio.' if self.view_mode=='history' else ('Controlla e ripristina le fotografie spostate dall’archivio.' if quarantine else 'Verifica sempre le fotografie prima di spostarle.')))
        if quarantine:
            self.result_summary.pack_forget()
            self.q_summary.pack(fill='x',pady=(0,7),before=self.result_tools);self.q_note.pack(anchor='w',pady=(0,8),before=self.result_tools)
            self.filterbox.grid_remove();self.hidecheck.grid_remove();self.gridcheck.grid_remove();self.qpreviewcheck.grid(row=0,column=3,padx=(8,0))
            self.bulk_btn.grid_remove();self.select_btn.grid_remove()
            self.restore_btn.grid(row=1,column=2,columnspan=2,sticky='e',pady=(5,0));self.open_btn.grid(row=0,column=4,sticky='e')
            self.tree['displaycolumns']=('tipo','a','b','size','at','score')
            self.tree.heading('a',text=tr('Posizione originale'));self.tree.heading('b',text=tr('Destinazione'))
            self.preview_visible(self.show_qpreview.get());self.gallery_frame.pack_forget();self.tree_frame.pack(fill='both',expand=True,before=self.listpane.winfo_children()[-1])
            for b in self.photo_buttons:b.grid_remove()
            self.photo_titles[0].configure(text=tr('Posizione originale'));self.photo_titles[1].configure(text=tr('Destinazione'))
        else:
            self.q_summary.pack_forget();self.q_note.pack_forget()
            self.result_summary.pack(fill='x',pady=(0,8),before=self.result_tools)
            self.qpreviewcheck.grid_remove();self.filterbox.grid();self.hidecheck.grid();self.gridcheck.grid()
            self.restore_btn.grid_remove();self.open_btn.grid_remove();self.bulk_btn.grid();self.select_btn.grid()
            self.tree['displaycolumns']=('tipo','a','b','score')
            self.tree.heading('a',text=tr('Foto consigliata / originale'));self.tree.heading('b',text=tr('Altra foto / destinazione'))
            self.preview_visible(True)
            for b in self.photo_buttons:b.grid()
            self.photo_titles[0].configure(text=tr('FOTO CONSIGLIATA'));self.photo_titles[1].configure(text=tr('ALTRA FOTO'))
        self.toggle_grid(refresh=False)

    def preview_visible(self,visible):
        current=str(self.preview) in self.panes.panes()
        if visible and not current:self.panes.insert(0,self.preview,weight=4)
        elif not visible and current:self.panes.forget(self.preview)

    def toggle_quarantine_preview(self):
        self.preview_visible(self.show_qpreview.get());self.selected()

    def toggle_grid(self,refresh=True):
        if self.busy:return
        if refresh:self.sync_selection()
        self.page_size=24 if self.grid_view.get() and self.view_mode=='results' else 300
        if self.page_size==24:
            self.tree_frame.pack_forget();self.gallery_frame.pack(fill='both',expand=True,before=self.listpane.winfo_children()[-1])
        else:
            self.gallery_frame.pack_forget();self.tree_frame.pack(fill='both',expand=True,before=self.listpane.winfo_children()[-1])
        if refresh:self.page=0;self.render_page();self.clear_preview()

    def render_gallery(self):
        for w in self.gallery_inner.winfo_children():w.destroy()
        self.gallery_refs=[];self.gallery_checks={}
        for j in range(2):self.gallery_inner.columnconfigure(j,weight=1,uniform='gallery')
        for n,i in enumerate(range(self.page*self.page_size,min((self.page+1)*self.page_size,len(self.rows)))):
            r=self.rows[i];f=ttk.Frame(self.gallery_inner,style='Card.TFrame',padding=4);f.grid(row=n//2,column=n%2,sticky='nsew',padx=3,pady=4)
            v=tk.BooleanVar(value=i in self.selected_indices);self.gallery_checks[i]=v
            b=ttk.Checkbutton(f,text=Path(r['a']).name[:23],variable=v,command=lambda i=i,v=v:self.gallery_select(i,v.get()),style='Card.TCheckbutton');b.pack(anchor='w')
            try:
                with Image.open(r['a']) as im:
                    im.draft('RGB',(140,100));thumb=ImageOps.exif_transpose(im);thumb.thumbnail((140,100));pic=ImageTk.PhotoImage(thumb.convert('RGB'))
                self.gallery_refs.append(pic);tile=ttk.Label(f,image=pic,style='Card.TLabel',cursor='hand2')
            except (OSError,ValueError,Image.DecompressionBombError):tile=self.label(f,'Nessuna anteprima','CardMuted.TLabel')
            tile.pack(fill='x');tile.bind('<Button-1>',lambda e,i=i:self.gallery_select(i,True))
        self.gallery_canvas.yview_moveto(0)
    def gallery_select(self,i,value):
        if self.busy:return
        if value:self.tree.selection_add(str(i));self.tree.focus(str(i))
        else:self.tree.selection_remove(str(i))
        self.selected()
    def sync_gallery(self):
        for i,v in self.gallery_checks.items():v.set(i in self.selected_indices)
    def schedule_search(self,*_):
        if hasattr(self,'_search_timer') and self._search_timer:self.after_cancel(self._search_timer)
        self._search_timer=self.after(200,self.apply_search)
    def apply_search(self):
        if getattr(self,'_search_timer',None):
            try:self.after_cancel(self._search_timer)
            except tk.TclError:pass
        self._search_timer=None
        if self.busy:return
        self.rows=filter_rows(getattr(self,'all_rows',[]),self.search.get())
        self.selected_indices.clear();self.page=0;self.render_page();self.clear_preview()

    def schedule_preview(self,event=None):
        if self._preview_timer:
            try:self.after_cancel(self._preview_timer)
            except tk.TclError:pass
        self._preview_timer=self.after(60,self.render_previews)
    def set_zoom(self,d):
        self.zoom=1.0 if d==0 else min(3,max(1.0,self.zoom+d));self.render_previews()
    def render_previews(self):
        self._preview_timer=None;self.photos=[]
        for label,im in zip(self.labels,self.preview_images):
            if im is None:continue
            w=max(100,label.winfo_width()-6);h=max(90,label.winfo_height()-6)
            # Do not let the image determine the pane's requested size.
            w=min(w,scaled(self.ui_ratio,700),1500);h=min(h,scaled(self.ui_ratio,520),1100)
            if self.zoom>1:
                iw,ih=im.size;cw,ch=max(1,int(iw/self.zoom)),max(1,int(ih/self.zoom));l=(iw-cw)//2;t=(ih-ch)//2
                work=im.crop((l,t,l+cw,t+ch))
            else:work=im.copy()
            work.thumbnail((w,h),Image.Resampling.LANCZOS);pic=ImageTk.PhotoImage(work);self.photos.append(pic);label.configure(image=pic,text='')
    def show_wipe(self):
        if self.busy or any(im is None for im in self.preview_images):return
        left,right=(im.copy() for im in self.preview_images)
        w=tk.Toplevel(self);w.title(tr('Confronto scorrevole'));w.geometry('850x580');w.minsize(360,320)
        frame=ttk.Frame(w,padding=10);frame.pack(fill='both',expand=True)
        self.label(frame,'Sinistra: foto consigliata · Destra: altra foto','Muted.TLabel').pack(anchor='w')
        position=tk.DoubleVar(value=.5);zoom=tk.DoubleVar(value=1)
        controls=ttk.Frame(frame);controls.pack(fill='x')
        self.label(controls,'Separatore').pack(side='left');ttk.Scale(controls,from_=0,to=1,variable=position,command=lambda _:draw()).pack(side='left',fill='x',expand=True,padx=6)
        self.label(controls,'Zoom').pack(side='left');ttk.Scale(controls,from_=1,to=3,variable=zoom,command=lambda _:draw()).pack(side='left',fill='x',expand=True,padx=6)
        preview=ttk.Label(frame,style='Photo.TLabel',anchor='center');preview.pack(fill='both',expand=True)
        def draw(event=None):
            width=min(1000,max(200,preview.winfo_width()-8));height=min(680,max(180,preview.winfo_height()-8))
            image=comparison_image(left,right,position.get(),zoom.get(),(width,height));preview.photo=ImageTk.PhotoImage(image);preview.configure(image=preview.photo)
        preview.bind('<Configure>',draw);w.after_idle(draw);w.bind('<Escape>',lambda e:w.destroy())

    def full_preview(self,i):
        im=self.preview_images[i]
        if im is None:return
        w=tk.Toplevel(self);w.title(tr('Anteprima fotografica'));w.configure(bg=self.colors['photo'])
        w.geometry(f'{min(self.winfo_screenwidth()-80,1100)}x{min(self.winfo_screenheight()-100,780)}')
        frame=ttk.Frame(w,style='Photo.TFrame');frame.pack(fill='both',expand=True)
        view=ttk.Label(frame,style='Photo.TLabel',anchor='center');view.pack(fill='both',expand=True)
        image=im.copy();image.thumbnail((min(self.winfo_screenwidth()-100,1050),min(self.winfo_screenheight()-140,730)))
        view.photo=ImageTk.PhotoImage(image);view.configure(image=view.photo);w.bind('<Escape>',lambda e:w.destroy())

    def start_progress(self):
        self._phase=None;self._phase_at=time.monotonic();self._started=self._phase_at;self._paused_at=None;self._paused_total=0
        self.scan_pct.set('—');self.scan_counter.set('—');self.scan_eta.set('—');self.scan_elapsed.set('0 s');self.scan_message.set('')
        for v in self.phase_vars.values():v.set(tr('In attesa'))
    def update_progress(self,phase,n,total,msg):
        now=time.monotonic()
        if phase!=getattr(self,'_phase',None):
            self._phase=phase;self._phase_at=now
        self.progress.configure(maximum=max(total,1),value=min(n,total) if total else 0)
        self.scan_counter.set(f'{fmt_int(n)} / {fmt_int(total)}' if total else fmt_int(n))
        self.scan_pct.set(f'{min(100,max(0,int(n*100/total)))}%' if total else '—')
        self.scan_message.set(tr(msg))
        self.stage.set(tr(phase))
        if hasattr(self,'_started'):self.scan_elapsed.set(fmt_duration(now-self._started-getattr(self,'_paused_total',0)))
        self.scan_eta.set(fmt_duration((now-self._phase_at)*(total-n)/n) if total and n>0 and now-self._phase_at>2 else '—')
        if self.work_type=='scan' and phase in self.phase_names:
            pos=self.phase_names.index(phase)
            for i,k in enumerate(self.phase_names):self.phase_vars[k].set(tr('Completata' if i<pos else ('In corso' if i==pos else 'In attesa')))
        self.status.set(f'{tr(phase)} · {self.scan_counter.get()}'+(f' · {tr(msg)}' if msg else ''))

    def update_summary(self,n,counts,bad,moves,complete,recoverable,quarantine_size,all_moves):
        for k,v in dict(files=n,pairs=sum(counts.values()),exact=counts.get('exact',0),visual=counts.get('visual',0),crop=counts.get('crop',0),bad=bad,moves=moves).items():
            self.summary[k].set(fmt_int(v))
        self.summary['recoverable'].set(fmt_bytes(recoverable));self.summary['quarantine_size'].set(fmt_bytes(quarantine_size))
        self.scan_state.set(tr('Scansione completata') if complete else tr('Risultati parziali') if n else tr('Nessuna scansione'))
        self.move_state.set(f'{fmt_int(moves)} · {fmt_bytes(quarantine_size)}  |  '+tr('Registrati in quarantena'))
        self.history_state.set(f'{fmt_int(all_moves)} · '+tr('Operazioni registrate'))
        self.draw_distribution()
