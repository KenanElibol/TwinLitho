"""TwinLitho native Tk desktop application. No HTML, WebView or hardware I/O."""
from dataclasses import fields
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import time
import numpy as np
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Ellipse, Rectangle, FancyBboxPatch, Polygon
import twinlitho_workflows as tl

BG='#0b131e'; PANEL='#142330'; INK='#e1ecf2'; MUTED='#a4bac8'; ACCENT='#65ddca'; GRID='#344b5c'
WORKFLOWS={'Inverse lithography':'inverse','Forward lithography':'forward','Digital twin-driven lithography':'drive'}
SOURCES=('Uniform target exposure','Physics-optimized dose','Imported dose map','Last computed dose')


def calculate(workflow, settings, source=SOURCES[0], imported=None, instrument=tl.Instrument()):
    """Pure UI-facing workflow. Imported maps retain physical dose if threshold changes."""
    target=None; dose=None
    if workflow != 'inverse':
        if source in SOURCES[2:]:
            if imported is None: raise ValueError('Load a result or run inverse lithography first.')
            old,target,dose=imported
            dose=np.asarray(dose)*old.threshold_uC_cm2/settings.threshold_uC_cm2
            if np.max(dose)>tl.CAP+1e-10:
                raise ValueError('Imported physical dose exceeds the new threshold-normalized cap of 4. Increase threshold or use a new dose map.')
            dose=np.minimum(dose,tl.CAP)
        elif source == SOURCES[1]:
            target=tl.layout(settings.family,settings.seed); dose=tl.Model(settings).inverse(target)
        elif source != SOURCES[0]: raise ValueError('Unknown dose source')
    result=tl.run(workflow,settings,target,dose,instrument)
    result['dose_source']='physics inverse' if workflow=='inverse' else source
    return result


def unpack(result):
    raw=result['settings']; s=tl.Settings(**{f.name:raw[f.name] for f in fields(tl.Settings)})
    return s,tl.array(result['target'],True),tl.array(result['planned_dose'])


def draw_column(ax,s):
    ax.clear(); ax.set_facecolor(BG); ax.set(xlim=(-2.8,3.8),ylim=(0,12)); ax.axis('off')
    stem=s.mode=='STEM'; sample=3.0 if stem else 1.8
    ax.add_patch(FancyBboxPatch((-1.02,sample+.35),2.04,10.7-sample,boxstyle='round,pad=.06,rounding_size=.22',facecolor='#223c4b',edgecolor='#678594',lw=1.1))
    ax.add_patch(Rectangle((-.57,sample+.35),1.14,10.65-sample,facecolor='#091722',edgecolor='#3e5a69'))
    def lens(y,txt,side=1):
        for sign in (-1,1):
            ax.add_patch(FancyBboxPatch((sign*.58-.33,y-.16),.66,.32,boxstyle='round,pad=.03',facecolor='#a6754f',edgecolor='#e0b28b',lw=.8))
        label(y,txt,side)
    def label(y,text,side=1):
        x=1.2*side; xx=1.45*side
        ax.plot([.95*side,x],[y,y],color='#7593a3',lw=.7)
        ax.text(xx,y,text,ha='left' if side>0 else 'right',va='center',color=INK,fontsize=9)
    ax.add_patch(Ellipse((0,10.65),.37,.23,facecolor='#c4d6db',edgecolor='#e1c4a4'))
    ax.plot([-.12,0,.12],[10.61,10.33,10.61],color='#efbb82',lw=1.4); label(10.65,'Field-emission gun')
    for y in np.linspace(9.4,10.1,5): ax.add_patch(Rectangle((-.46,y),.92,.1,facecolor='#65808d'))
    label(9.7,'Accelerating stack',-1)
    lens(8.7,'Condenser 1'); lens(7.7,'Condenser 2')
    ax.plot([-.7,-.15,np.nan,.15,.7],[7,7,np.nan,7,7],color='#a5bdc8',lw=3); label(7,'Aperture',-1)
    if stem:
        for y in (6.2,6.45,6.7):
            for sign in (-1,1): ax.add_patch(Rectangle((sign*.55-.2,y),.4,.11,color='#c18c63'))
        label(6.45,'Probe corrector')
    lens(5.5,'Scan deflectors',-1); lens(sample+1.1,'Objective lens')
    ax.add_patch(Ellipse((0,sample-.13),1.9,.27,facecolor='#657f91',edgecolor='#a9c2ce'))
    ax.add_patch(Ellipse((0,sample),1.7,.2,facecolor='#b48c59',edgecolor='#e6c188')); label(sample,s.material)
    for sign in (-1,1): ax.plot([0,sign*.40,sign*.17,sign*.32,0],[10.33,8.7,7,5.5,sample],color=ACCENT,lw=1.4)
    ax.plot([0,0],[10.33,sample],color='#b8ffe8',lw=.8)
    if stem:
        ax.plot([0,0],[sample,.6],color=ACCENT,lw=1.1)
        for sign in (-1,1): ax.plot([0,sign*.57],[sample,1.1],color='#e9b77f',lw=1)
        ax.add_patch(Ellipse((0,1.1),1.55,.28,facecolor='#a98255',edgecolor='#e8ba84')); ax.add_patch(Ellipse((0,1.1),.6,.15,facecolor=BG)); label(1.1,'Annular dark field')
        ax.add_patch(Ellipse((0,.55),.45,.17,color='#90b2c4')); label(.55,'Bright field',-1)
    else:
        ax.plot([0,-.8],[sample,2.4],color='#a7b9ff'); ax.add_patch(Rectangle((-1,2.35),.25,.25,color='#94b6ce')); label(2.15,'SE detector',-1)
        ax.plot([0,.66],[sample,2.72],color='#e7b276'); ax.add_patch(Ellipse((.66,2.72),.4,.16,color='#c09760')); label(2.72,'BSE detector',-1)
    ax.set_title(f'{s.mode} electron column',color=INK,fontsize=13,loc='left',pad=10)
    ax.text(-2.6,.12,'Illustrative cutaway · not to scale',color=MUTED,fontsize=8)


def draw_psf(ax,s):
    ax.clear(); ax.set_facecolor(BG)
    r=np.linspace(0,20,500)
    def g(sig): return np.exp(-.5*(r/sig)**2)/(2*np.pi*sig**2)
    core=(1-s.fraction)*g(s.effective_core); halo=s.fraction*g(s.halo); peak=core[0]+halo[0]
    ax.semilogy(r,np.maximum((core+halo)/peak,1e-8),color=ACCENT,lw=2.2,label='Combined PSF')
    if s.fraction<1: ax.semilogy(r,np.maximum(core/peak,1e-8),'--',color='#8faaff',label='Core')
    if s.fraction>0: ax.semilogy(r,np.maximum(halo/peak,1e-8),'--',color='#e9b77f',label='Halo')
    ax.set(xlim=(0,20),ylim=(1e-4,1),xlabel='Radius (nm)',ylabel='Density / peak')
    ax.set_title('Exposure kernel',loc='left',color=INK,fontsize=13,pad=10); ax.grid(alpha=.22); ax.legend(facecolor=PANEL,edgecolor=GRID,labelcolor=INK,fontsize=9)
    style_axis(ax)


def style_axis(ax):
    ax.set_facecolor(BG); ax.tick_params(colors=MUTED,labelsize=8); ax.xaxis.label.set_color(MUTED); ax.yaxis.label.set_color(MUTED)
    for spine in ax.spines.values(): spine.set_color(GRID)


class Desktop(tk.Tk):
    def __init__(self):
        super().__init__(); self.title('TwinLitho v2.0 | Native desktop'); self.geometry('1440x880'); self.minsize(1000,680); self.configure(bg=BG)
        self.result=None; self.last=None; self.imported=None; self.import_name=''; self.busy=False; self.loading=False; self.pool=ThreadPoolExecutor(max_workers=1); self.future=None
        self.protocol('WM_DELETE_WINDOW',self.close)
        style=ttk.Style(self); style.theme_use('clam'); style.configure('.',background=PANEL,foreground=INK,font=('Segoe UI',10)); style.configure('TFrame',background=PANEL); style.configure('TLabel',background=PANEL,foreground=INK); style.configure('Muted.TLabel',foreground=MUTED); style.configure('Title.TLabel',font=('Segoe UI',23,'bold'),foreground=ACCENT); style.configure('Section.TLabel',font=('Segoe UI',11,'bold'),foreground=ACCENT); style.configure('TButton',background='#294252',foreground=INK,padding=6); style.map('TButton',background=[('active','#395969'),('disabled','#24333d')],foreground=[('disabled','#81919d')]); style.configure('Primary.TButton',background=ACCENT,foreground=BG,font=('Segoe UI',10,'bold')); style.map('Primary.TButton',background=[('active','#a0efdd'),('disabled','#344c52')]); style.configure('TEntry',fieldbackground=BG,foreground=INK,insertcolor=INK); style.configure('TCombobox',fieldbackground=BG,foreground=INK,arrowcolor=ACCENT); style.map('TCombobox',fieldbackground=[('readonly',BG)],foreground=[('readonly',INK)]); style.configure('Treeview',background=BG,fieldbackground=BG,foreground=INK,rowheight=26); style.configure('Treeview.Heading',background='#294252',foreground=INK); style.configure('TNotebook',background=BG,borderwidth=0); style.configure('TNotebook.Tab',padding=(18,9),background=PANEL,foreground=MUTED); style.map('TNotebook.Tab',background=[('selected','#294252')],foreground=[('selected',ACCENT)]); self.option_add('*TCombobox*Listbox.background',BG); self.option_add('*TCombobox*Listbox.foreground',INK)
        header=ttk.Frame(self,padding=(18,10)); header.pack(fill='x'); ttk.Label(header,text='TwinLitho',style='Title.TLabel').pack(side='left'); ttk.Label(header,text='  v2.0  /  SEM & STEM electron-beam lithography',style='Muted.TLabel').pack(side='left',padx=8); ttk.Label(header,text='OFFLINE  •  VIRTUAL INSTRUMENT',style='Section.TLabel').pack(side='right')
        self.status=tk.StringVar(value='Ready. Select a lithography workflow.'); ttk.Label(self,textvariable=self.status,padding=(12,8),wraplength=1050).pack(side='bottom',fill='x')
        body=ttk.Panedwindow(self,orient='horizontal'); body.pack(fill='both',expand=True,padx=10,pady=8)
        left=ttk.Frame(body,width=340); right=ttk.Frame(body); body.add(left,weight=0); body.add(right,weight=1)
        top=ttk.Frame(left,padding=10); top.pack(fill='x'); ttk.Label(top,text='LITHOGRAPHY WORKFLOW',style='Section.TLabel').pack(anchor='w'); self.workflow=tk.StringVar(value=next(iter(WORKFLOWS))); self.workflow_box=ttk.Combobox(top,textvariable=self.workflow,values=list(WORKFLOWS),state='readonly',width=33); self.workflow_box.pack(fill='x',pady=6); self.workflow_box.bind('<<ComboboxSelected>>',self.mode_changed)
        self.desc=tk.StringVar(); ttk.Label(top,textvariable=self.desc,wraplength=310,style='Muted.TLabel').pack(anchor='w'); self.import_btn=ttk.Button(top,text='Import TwinLitho JSON…',command=self.load); self.import_btn.pack(fill='x',pady=(8,0)); self.import_label=tk.StringVar(value='No imported result'); ttk.Label(top,textvariable=self.import_label,wraplength=305,style='Muted.TLabel').pack(anchor='w',pady=4)
        bottom=ttk.Frame(left,padding=10); bottom.pack(side='bottom',fill='x'); self.run_button=ttk.Button(bottom,text='Run inverse lithography',style='Primary.TButton',command=self.run); self.run_button.pack(fill='x',pady=(0,5)); self.export_button=ttk.Button(bottom,text='Export result JSON…',command=lambda:self.export('result')); self.export_button.pack(fill='x'); self.recipe_buttons=[]
        for label,kind in [('Export recipe JSON…','recipe'),('Export recipe CSV…','csv')]:
            b=ttk.Button(bottom,text=label,command=lambda k=kind:self.export(k)); b.pack(fill='x',pady=(5,0)); self.recipe_buttons.append(b)
        scroll=ttk.Frame(left); scroll.pack(fill='both',expand=True); self.sc=tk.Canvas(scroll,bg=PANEL,highlightthickness=0,width=325); sb=ttk.Scrollbar(scroll,orient='vertical',command=self.sc.yview); self.sc.configure(yscrollcommand=sb.set); sb.pack(side='right',fill='y'); self.sc.pack(side='left',fill='both',expand=True); self.form=ttk.Frame(self.sc,padding=(10,0,10,12)); wi=self.sc.create_window((0,0),window=self.form,anchor='nw'); self.form.bind('<Configure>',lambda e:self.sc.configure(scrollregion=self.sc.bbox('all'))); self.sc.bind('<Configure>',lambda e:self.sc.itemconfigure(wi,width=e.width)); self.bind_all('<MouseWheel>',self.wheel); self.bind_all('<Button-4>',self.wheel); self.bind_all('<Button-5>',self.wheel)
        self.vars={}; self.widgets=[]; self.source=tk.StringVar(value=SOURCES[0]); self.source_frame=ttk.Frame(self.form); ttk.Label(self.source_frame,text='Dose source').pack(anchor='w'); self.source_box=ttk.Combobox(self.source_frame,textvariable=self.source,values=SOURCES,state='readonly'); self.source_box.pack(fill='x',pady=(2,7)); self.source_frame.pack(fill='x'); self.widgets.append((self.source_box,'readonly')); self.source.trace_add('write',self.changed)
        self.section(self.form,'PROCESS & GEOMETRY')
        defaults=tl.Settings(); names=[('mode','Instrument',('SEM','STEM')),('material','Resist',('PMMA/Si','HSQ/Si')),('family','Target geometry',('bowtie','lines','dots','rings')),('seed','Geometry seed',()),('dx','Horizontal drift (px)',()),('dy','Vertical drift (px)',()),('gain','Exposure gain',()),('steps','Inverse solver steps',()),('energy_keV','Beam energy (keV)',()),('probe_fwhm_nm','Probe FWHM (nm)',()),('uniform_dose_uC_cm2','Uniform areal dose (µC/cm²)',()),('threshold_uC_cm2','Reference threshold (µC/cm²)',()),('core','Core σ (nm)',()),('halo','Halo σ (nm)',()),('fraction','Halo weight',())]
        for k,label,choices in names:
            w=self.field(self.form,k,label,getattr(defaults,k),choices)
            if k in ('mode','material'): w.bind('<<ComboboxSelected>>',self.preset)
        ttk.Label(self.form,text='Dose cap: 4 × reference threshold. Energy is metadata; edit PSF widths independently. Scroll for all settings.',wraplength=290,style='Muted.TLabel').pack(anchor='w',pady=6)
        self.drive_frame=ttk.Frame(self.form); self.drive_frame.pack(fill='x'); self.section(self.drive_frame,'VIRTUAL INSTRUMENT')
        for k,label in [('current','Beam current (pA)'),('tick','Dwell tick (µs)'),('min','Minimum dwell (µs)'),('max','Maximum dwell (µs)'),('settle','Settling per point (µs)'),('order','Scan order')]: self.field(self.drive_frame,k,label,getattr(tl.Instrument(),k),('serpentine','raster') if k=='order' else ())
        ttk.Label(self.drive_frame,text='No microscope connection. Timing excludes travel and flyback.',wraplength=290,style='Muted.TLabel').pack(anchor='w',pady=5)
        self.tabs=ttk.Notebook(right); self.tabs.pack(fill='both',expand=True)
        maps_tab=ttk.Frame(self.tabs); optics_tab=ttk.Frame(self.tabs); scan_tab=ttk.Frame(self.tabs); self.tabs.add(maps_tab,text='Pattern & metrics'); self.tabs.add(optics_tab,text='Electron optics'); self.tabs.add(scan_tab,text='Virtual scan / recipe')
        self.metrics_text=tk.StringVar(value='Run a workflow to view quantitative results.'); ttk.Label(maps_tab,textvariable=self.metrics_text,style='Section.TLabel',padding=10,wraplength=950).pack(fill='x')
        table_frame=ttk.Frame(maps_tab,padding=(8,4)); table_frame.pack(side='bottom',fill='x'); self.table=self.tree(table_frame,('Method','IoU','Dice','Contour (nm)','Mean dose'),(180,95,95,125,120),3); self.table.pack(fill='x'); ttk.Label(table_frame,text='Blue: missed target  ·  Red: unintended exposure  ·  Gold: normalized dose/exposure  ·  White: exposed region',style='Muted.TLabel',wraplength=900).pack(anchor='w',pady=5)
        self.fig=Figure(figsize=(10,6),facecolor=BG,constrained_layout=True); self.axes=self.fig.subplots(2,3).ravel(); self.canvas=self.embed(maps_tab,self.fig)
        self.optics_text=tk.StringVar(); ttk.Label(optics_tab,textvariable=self.optics_text,style='Muted.TLabel',padding=10,wraplength=900).pack(fill='x'); self.opt_fig=Figure(figsize=(10,6),facecolor=BG,constrained_layout=True); self.opt_axes=self.opt_fig.subplots(1,2); self.opt_canvas=self.embed(optics_tab,self.opt_fig)
        self.scan_text=tk.StringVar(value='Run digital twin-driven lithography to generate a virtual scan recipe.'); ttk.Label(scan_tab,textvariable=self.scan_text,padding=10,wraplength=900).pack(fill='x'); scan_table=ttk.Frame(scan_tab,padding=(8,4)); scan_table.pack(side='bottom',fill='x'); self.scan_table=self.tree(scan_table,('Index','X (nm)','Y (nm)','Dwell (µs)','Blank on move'),(70,100,100,125,130),5); self.scan_table.pack(side='left',fill='x',expand=True); scroll2=ttk.Scrollbar(scan_table,command=self.scan_table.yview); scroll2.pack(side='right',fill='y'); self.scan_table.configure(yscrollcommand=scroll2.set); self.scan_fig=Figure(figsize=(10,4),facecolor=BG,constrained_layout=True); self.scan_axes=self.scan_fig.subplots(1,2); self.scan_canvas=self.embed(scan_tab,self.scan_fig)
        self.tabs.bind('<<NotebookTabChanged>>',lambda e:self.after(100,self.fit_canvas)); self.mode_changed(); self.after_idle(self.run)

    def fit_canvas(self):
        # Tk's initial device-DPI change can occur after the first resize on a hidden tab.
        canvases=(self.canvas,self.opt_canvas,self.scan_canvas)
        canvas=canvases[self.tabs.index(self.tabs.select())]
        w=canvas.get_tk_widget(); width,height=w.winfo_width(),w.winfo_height()
        if width>10 and height>10:
            canvas.figure.set_size_inches(width/canvas.figure.dpi,height/canvas.figure.dpi,forward=False)
            canvas.draw_idle()
    def wheel(self,e):
        if self.busy: return
        x,y=self.winfo_pointerxy(); w=self.winfo_containing(x,y)
        if w and str(w).startswith(str(self.sc)):
            delta=(-1 if getattr(e,'num',0)==4 else 1) if getattr(e,'num',0) in (4,5) else -int(e.delta/120 or (1 if e.delta>0 else -1)); self.sc.yview_scroll(delta,'units')
    def section(self,parent,text): ttk.Label(parent,text=text,style='Section.TLabel').pack(anchor='w',pady=(12,4))
    def field(self,parent,key,label,default,choices):
        ttk.Label(parent,text=label).pack(anchor='w',pady=(3,1)); v=self.vars[key]=tk.StringVar(value=str(default)); w=ttk.Combobox(parent,textvariable=v,values=choices,state='readonly') if choices else ttk.Entry(parent,textvariable=v); w.pack(fill='x',pady=(0,3)); self.widgets.append((w,'readonly' if choices else 'normal')); v.trace_add('write',self.changed); return w
    def tree(self,parent,cols,widths,height):
        t=ttk.Treeview(parent,columns=cols,show='headings',height=height); 
        for col,w in zip(cols,widths): t.heading(col,text=col); t.column(col,width=w,anchor='center',stretch=True)
        return t
    def embed(self,parent,fig):
        c=FigureCanvasTkAgg(fig,master=parent); c.get_tk_widget().pack(fill='both',expand=True); return c
    def changed(self,*_):
        if not self.loading and not self.busy:
            self.result=None; self.export_state(); self.status.set('Settings changed · displayed plots are previous results. Run to refresh.')
    def mode_changed(self,*_):
        m=WORKFLOWS[self.workflow.get()]; self.source_frame.pack_forget(); self.drive_frame.pack_forget()
        if m!='inverse': self.source_frame.pack(fill='x',before=self.form.winfo_children()[1])
        if m=='drive': self.drive_frame.pack(fill='x')
        self.desc.set({'inverse':'Find a bounded dose map for the target pattern.','forward':'Predict exposure and development from a specified dose.','drive':'Convert a planned dose to dwell instructions and simulate virtual execution.'}[m]); self.run_button.configure(text={'inverse':'Run inverse lithography','forward':'Run forward lithography','drive':'Execute virtual lithography'}[m]); self.changed()
    def preset(self,*_):
        s=tl.Settings.preset(self.vars['mode'].get(),self.vars['material'].get()); self.loading=True
        for k in ('core','halo','fraction','energy_keV','probe_fwhm_nm'): self.vars[k].set(str(getattr(s,k)))
        self.loading=False; self.changed()
    def settings(self):
        ints={'seed','dx','dy','steps'}; strings={'mode','material','family'}; return tl.Settings(**{f.name:(self.vars[f.name].get() if f.name in strings else int(self.vars[f.name].get()) if f.name in ints else float(self.vars[f.name].get())) for f in fields(tl.Settings)})
    def instrument(self):
        return tl.Instrument(**{f.name:(self.vars[f.name].get() if f.name=='order' else float(self.vars[f.name].get())) for f in fields(tl.Instrument)})
    def load(self,path=None):
        path=path or filedialog.askopenfilename(filetypes=[('TwinLitho JSON','*.json')]);
        if not path: return
        try:
            if Path(path).stat().st_size>20_000_000: raise ValueError('JSON exceeds 20 MB')
            data=tl.load_result(path); self.loading=True
            for f in fields(tl.Settings): self.vars[f.name].set(str(getattr(data[0],f.name)))
            self.imported=data; self.import_label.set(Path(path).name+' · imported target and planned dose'); self.source.set(SOURCES[2]);
            if WORKFLOWS[self.workflow.get()]=='inverse': self.workflow.set('Forward lithography')
            self.loading=False; self.mode_changed(); self.status.set('Imported settings and dose. Select forward or digital twin-driven lithography, then Run.'); return True
        except Exception as e:
            self.loading=False; messagebox.showerror('Import failed',str(e)); return False
    def export_state(self):
        self.export_button.configure(state='normal' if self.result is not None and not self.busy else 'disabled')
        for b in self.recipe_buttons: b.configure(state='normal' if self.result and self.result['recipe'] and not self.busy else 'disabled')
    def set_busy(self,b):
        self.busy=b; self.run_button.configure(state='disabled' if b else 'normal'); self.import_btn.configure(state='disabled' if b else 'normal'); self.workflow_box.configure(state='disabled' if b else 'readonly')
        for w,normal in self.widgets: w.configure(state='disabled' if b else normal)
        self.export_state()
    def run(self):
        if self.busy: return
        try:
            s=self.settings(); m=WORKFLOWS[self.workflow.get()]; source=self.source.get(); c=self.instrument() if m=='drive' else tl.Instrument(); imported=self.last if source==SOURCES[3] else self.imported
        except Exception as e: self.status.set('Invalid configuration: '+str(e)); return
        self.result=None; self.set_busy(True); self.status.set('Computing '+m+' lithography…'); self.started=time.perf_counter(); self.future=self.pool.submit(calculate,m,s,source,imported,c); self.after(30,self.poll)
    def poll(self):
        if not self.future.done(): self.after(40,self.poll); return
        try:
            result=self.future.result(); self.result=result; self.render(result); self.last=unpack(result); self.status.set(f'Completed {result["workflow"]} · {time.perf_counter()-self.started:.2f} s including display · synthetic model')
        except Exception as e: self.result=None; self.status.set('Simulation failed: '+str(e))
        finally: self.set_busy(False)
    def render(self,r):
        s,t,d=unpack(r); m=tl.Model(s); e=np.array(r['exposure']); mask=np.array(r['developed']); delivered=np.array(r['delivered_dose']); u=m.uniform(t); planned=tl.develop(m.forward(d)); err=np.where((t==1)&(mask==0),1,np.where((t==0)&(mask==1),2,0)); workflow=r['workflow']; extent=(-20,20,-20,20)
        if workflow=='inverse': panels=[(t,'Target','mask'),(u,'Uniform dose','dose'),(d,'Optimized dose','dose'),(tl.develop(m.forward(u)),'Uniform development','mask'),(mask,'Optimized development','mask'),(err,'Pattern error','error')]
        elif workflow=='forward': panels=[(t,'Reference target','mask'),(d,'Incident dose','dose'),(e,'Effective exposure','dose'),(u,'Uniform reference dose','dose'),(mask,'Developed pattern','mask'),(err,'Pattern error','error')]
        else: panels=[(t,'Reference target','mask'),(d,'Planned dose','dose'),(delivered,'Delivered dose','dose'),(planned,'Planned development','mask'),(mask,'Executed development','mask'),(err,'Pattern error','error')]
        from matplotlib.colors import LinearSegmentedColormap
        cmap={'mask':ListedColormap([BG,INK]),'dose':LinearSegmentedColormap.from_list('gold',[BG,'#98622a','#ffda64']),'error':ListedColormap([BG,'#5c9bff','#f06a64'])}
        for ax,(a,title,kind) in zip(self.axes,panels):
            ax.clear(); ax.imshow(a,origin='lower',extent=extent,cmap=cmap[kind],vmin=0,vmax={'mask':1,'dose':4,'error':2}[kind],interpolation='nearest'); ax.set_title(title,color=INK,fontsize=11); ax.set(xlabel='x (nm)',ylabel='y (nm)',xticks=[-20,0,20],yticks=[-20,0,20]); style_axis(ax); ax.plot([-17,-7],[-16,-16],color='white',lw=2); ax.text(-12,-14.5,'10 nm',color='white',ha='center',fontsize=8)
        self.canvas.draw_idle(); self.after(100,self.fit_canvas); self.table.delete(*self.table.get_children());
        for name,values in zip(r['score_names'],r['scores']): self.table.insert('', 'end',values=(name,*['Undefined' if v is None else f'{v:.4f}' for v in values]))
        self.metrics_text.set(f'{s.mode} / {s.material}  ·  80 × 80 pixels  ·  0.5 nm/pixel  ·  IoU {r["scores"][-1][0]:.4f}')
        draw_column(self.opt_axes[0],s); draw_psf(self.opt_axes[1],s); self.optics_text.set(f'{s.energy_keV:g} keV  ·  λ {1226.43/np.sqrt(1000*s.energy_keV*(1+s.energy_keV/1022)):.2f} pm  ·  probe FWHM {s.probe_fwhm_nm:g} nm  ·  effective core σ {s.effective_core:.3f} nm  ·  halo σ {s.halo:g} nm  ·  halo weight {s.fraction:g}. Energy is metadata; calibrate scattering independently.'); self.opt_canvas.draw_idle(); self.render_scan(r)
    def render_scan(self,r):
        self.scan_table.delete(*self.scan_table.get_children()); rec=r['recipe']; a,b=self.scan_axes
        for ax in (a,b): ax.clear(); style_axis(ax)
        if not rec:
            self.scan_text.set('Run digital twin-driven lithography to generate a virtual scan recipe.');
            for ax in (a,b): ax.axis('off'); ax.text(.5,.5,'No virtual scan',ha='center',va='center',color=MUTED,transform=ax.transAxes)
        else:
            commands=rec['commands']; self.scan_text.set(f'{len(commands):,} exposed points  ·  {rec["estimated_us"]:.2f} µs estimated dwell + settling  ·  dose RMSE {rec["rmse"]:.5f}  ·  {rec["skipped"]} skipped  ·  {rec["clipped"]} upper-limited. Virtual only.'); dwell=np.zeros((80,80));
            for c in commands:
                dwell[c['row'],c['col']]=c['dwell_us']; self.scan_table.insert('','end',values=(c['index'],f'{c["x_nm"]:.2f}',f'{c["y_nm"]:.2f}',f'{c["dwell_us"]:.6g}','Yes'))
            for ax in (a,b): ax.axis('on'); ax.set(xlim=(-20,20),ylim=(-20,20),aspect='equal',xlabel='x (nm)',ylabel='y (nm)')
            a.imshow(dwell,origin='lower',extent=(-20,20,-20,20),cmap='magma',interpolation='nearest'); a.set_title(f'Dwell map (µs) · max {dwell.max():.4g}',color=INK)
            if commands:
                x=[c['x_nm'] for c in commands]; y=[c['y_nm'] for c in commands]; b.plot(x,y,color=ACCENT,alpha=.55,lw=.5); b.scatter(x[0],y[0],c='#8cf29e',s=30,label='Start'); b.scatter(x[-1],y[-1],c='#ff9a79',s=30,label='End'); b.legend(facecolor=PANEL,labelcolor=INK,fontsize=8)
            b.set_title('Virtual scan order · blanked moves',color=INK)
        self.scan_canvas.draw_idle()
    def export(self,kind):
        if self.result is None or self.busy: return
        if kind!='result' and not self.result['recipe']: return
        ext='.csv' if kind=='csv' else '.json'; path=filedialog.asksaveasfilename(defaultextension=ext,initialfile='TwinLitho-'+kind+ext,filetypes=[(ext[1:].upper(),'*'+ext)])
        if not path: return
        try:
            if kind=='csv': tl.save_csv(path,self.result['recipe'])
            else: tl.save_json(path,self.result if kind=='result' else self.result['recipe'])
            self.status.set('Exported '+str(path))
        except Exception as e: messagebox.showerror('Export failed',str(e))
    def close(self):
        self.pool.shutdown(wait=False,cancel_futures=True); self.destroy()


def main(): Desktop().mainloop()
if __name__=='__main__': main()
