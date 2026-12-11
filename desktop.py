"""Interactive desktop front end for the TwinLitho challenge simulator."""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from dataclasses import replace

import numpy as np
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from matplotlib.patches import Ellipse, Rectangle

from twinlitho import PRESETS, TwinLitho, geometry, metrics


def simulate(mode, material, family, seed, dx, dy, gain, steps):
    process = replace(PRESETS[mode, material], dx=dx, dy=dy, gain=gain)
    twin = TwinLitho(process)
    target = geometry(family, seed, pitch=process.pitch)
    uniform = 1.6 * target
    optimized, _ = twin.inverse(target, steps=steps)
    exposures = [twin.forward(dose) for dose in (uniform, optimized)]
    masks = [exposure >= 1 for exposure in exposures]
    return process, target, uniform, optimized, exposures, masks


def draw_column(ax, mode, material, process):
    ax.clear()
    ax.set(xlim=(-1.8, 2.45), ylim=(0, 10.6), title=f'{mode} electron column')
    ax.axis('off')
    ax.plot([0, 0], [1.1, 10], ':', color='#64748b', lw=1)
    ax.add_patch(Ellipse((0, 9.5), .25, .30, color='#e8ad40'))
    ax.text(.5, 9.5, 'Electron source', va='center')
    for y, label in [(7.6, 'Condenser lens'), (4.3, 'Objective lens')]:
        for side in (-1, 1):
            ax.add_patch(Ellipse((side*.88, y), .38, .7, color='#31668a'))
        ax.text(1.15, y, label, va='center', fontsize=9)
    ax.plot([-.75,-.18,np.nan,.18,.75], [6,6,np.nan,6,6], color='#64748b', lw=3)
    ax.text(1.15, 6, 'Aperture', va='center', fontsize=9)
    for side in (-1, 1):
        ax.plot([0, side*.62, side*.13, side*.55, 0], [9.35, 7.6, 6, 4.3, 2.1],
                color='#09a9bd', lw=1.55)
    ax.add_patch(Rectangle((-1.05, 1.75), 2.1, .35, color='#d3963c'))
    ax.add_patch(Rectangle((-1.05, 1.15), 2.1, .60, color='#667993'))
    ax.text(1.15, 1.8, material, va='center', fontsize=9)
    if mode == 'STEM':
        ax.annotate('', xy=(0, .36), xytext=(0, 1.14),
                    arrowprops={'arrowstyle':'->', 'color':'#09a9bd'})
        ax.text(.16, .53, 'Transmitted beam', fontsize=8)
    else:
        ax.annotate('', xy=(-1.23, 3.03), xytext=(-.12, 2.06),
                    arrowprops={'arrowstyle':'->', 'connectionstyle':'arc3,rad=.25',
                                'color':'#a15166'})
        ax.text(-1.65, 3.23, 'Backscatter', fontsize=8)
    ax.text(-1.65, .02, f'Schematic · core σ {process.core:g} nm', fontsize=8, color='#526175')


class Desktop(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('TwinLitho | Inverse electron-beam lithography')
        self.geometry('1230x800')
        self.minsize(950, 630)
        self.values = {}
        self.result = None
        tools = ttk.Frame(self, padding=(14, 8))
        tools.pack(fill='x')
        fields = [
            ('Instrument', 'SEM', ('SEM','STEM')), ('Resist', 'PMMA/Si', ('PMMA/Si','HSQ/Si')),
            ('Pattern', 'bowtie', ('lines','dots','rings','bowtie')), ('Seed', '2026', ()),
            ('X drift (px)', '2', ()), ('Y drift (px)', '-1', ()), ('Gain', '1.0', ()),
            ('Solver steps', '35', ()),
        ]
        for i, (name, default, choices) in enumerate(fields):
            ttk.Label(tools, text=name).grid(row=0, column=i, sticky='w', padx=4)
            value = self.values[name] = tk.StringVar(value=default)
            widget = (ttk.Combobox(tools, textvariable=value, values=choices,
                                   width=9, state='readonly') if choices
                      else ttk.Entry(tools, textvariable=value, width=10))
            widget.grid(row=1, column=i, padx=4)
            if choices:
                widget.bind('<<ComboboxSelected>>', lambda _: self.run())
        ttk.Button(tools, text='Simulate', command=self.run).grid(row=1, column=8, padx=6)
        self.export_button = ttk.Button(tools, text='Export NPZ', command=self.export)
        self.export_button.grid(row=1, column=9)
        self.status = tk.StringVar()
        ttk.Label(self, textvariable=self.status, padding=10).pack(side='bottom', fill='x')
        self.fig = Figure(figsize=(12, 7), layout='constrained', facecolor='#f5f7fa')
        grid = self.fig.add_gridspec(2, 4, width_ratios=[1.26,1,1,1])
        self.column = self.fig.add_subplot(grid[:,0])
        self.maps = [self.fig.add_subplot(grid[i,j]) for i in range(2) for j in range(1,4)]
        self.canvas = FigureCanvasTkAgg(self.fig, master=self)
        self.canvas.get_tk_widget().pack(fill='both', expand=True, padx=10)
        self.after_idle(self.run)

    def run(self):
        get = lambda name: self.values[name].get()
        try:
            seed, dx, dy = (int(get(k)) for k in ('Seed','X drift (px)','Y drift (px)'))
            steps, gain = int(get('Solver steps')), float(get('Gain'))
            if not (0 <= seed <= 2**32-1 and abs(dx) < 80 and abs(dy) < 80
                    and 1 <= steps <= 200 and .05 <= gain <= 5):
                raise ValueError('Use seed 0–4294967295, drift ±79 px, gain 0.05–5, and 1–200 steps.')
            mode, material = get('Instrument'), get('Resist')
            self.result = simulate(mode, material, get('Pattern'), seed, dx, dy, gain, steps)
        except ValueError as exc:
            self.result = None
            self.export_button.state(['disabled'])
            self.status.set(f'Previous view · {exc}')
            return
        self.export_button.state(['!disabled'])
        process, target, uniform, dose, exposures, masks = self.result
        draw_column(self.column, mode, material, process)
        extent = [0, target.shape[1]*process.pitch, 0, target.shape[0]*process.pitch]
        panels = [
            (target, 'Target', 'gray', 1), (uniform, 'Uniform dose', 'magma', process.cap),
            (masks[0], 'Uniform development', 'gray', 1),
            (masks[1] ^ target.astype(bool), 'Optimized mismatch', 'Reds', 1),
            (dose, 'Optimized dose', 'magma', process.cap),
            (masks[1], 'Optimized development', 'gray', 1),
        ]
        for ax, (data, title, cmap, maximum) in zip(self.maps, panels):
            ax.clear()
            ax.imshow(data, origin='lower', extent=extent, cmap=cmap, vmin=0, vmax=maximum)
            ax.set(title=title, xlabel='x (nm)', ylabel='y (nm)')
        scores = [metrics(mask, target, process.pitch)['IoU'] for mask in masks]
        self.status.set(f'IoU   uniform {scores[0]:.3f}   optimized {scores[1]:.3f}'
                        f'    |    Synthetic {material} preset    |    Dose normalized to threshold')
        self.canvas.draw_idle()

    def export(self):
        path = filedialog.asksaveasfilename(defaultextension='.npz', filetypes=[('NumPy archive','*.npz')])
        if path and self.result is not None:
            p, target, uniform, dose, exposures, masks = self.result
            try:
                np.savez_compressed(path, pixel_nm=p.pitch, target=target, uniform_dose=uniform,
                                    optimized_dose=dose, uniform_exposure=exposures[0],
                                    optimized_exposure=exposures[1], uniform_mask=masks[0],
                                    optimized_mask=masks[1])
            except OSError as exc:
                messagebox.showerror('Export failed', str(exc))


if __name__ == '__main__':
    Desktop().mainloop()
