"""Exercise the native GUI on a real or virtual display, without user interaction."""
from pathlib import Path
import sys
import time
from tempfile import TemporaryDirectory
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from desktop import Desktop, SOURCES
import twinlitho_workflows as tl

app=Desktop()
def wait():
    deadline=time.monotonic()+30
    while time.monotonic()<deadline:
        app.update(); time.sleep(.025)
        if not app.busy and app.result is not None: return app.result
    raise RuntimeError(app.status.get())
try:
    initial=wait(); assert initial['workflow']=='inverse'
    with TemporaryDirectory() as d:
        p=Path(d)/'result.json'; tl.save_json(p,initial)
        assert app.load(p); app.run(); forward=wait()
        assert np.array_equal(initial['developed'],forward['developed'])
        app.workflow.set('Digital twin-driven lithography'); app.mode_changed(); app.run(); drive=wait()
        assert drive['recipe']['virtual_only'] and drive['recipe']['commands']
        assert len(app.scan_table.get_children())==len(drive['recipe']['commands'])
        tl.save_csv(Path(d)/'recipe.csv',drive['recipe'])
        assert (Path(d)/'recipe.csv').read_text().startswith('index,x_nm,y_nm')
        for tab in range(3): app.tabs.select(tab); app.update()
        app.source.set(SOURCES[3]); app.run(); again=wait(); assert np.array_equal(drive['planned_dose'],again['planned_dose'])
        app.vars['gain'].set('0.9'); assert app.result is None and str(app.export_button['state'])=='disabled'
    print('Native GUI: inverse, import, forward, drive, last dose, scan table, export data and stale-result protection passed.')
finally:
    app.close()
