import numpy as np
from twinlitho_workflows import *
def test_modes(tmp_path):
    s=Settings(steps=3); r=run('inverse',s); save_json(tmp_path/'r.json',r); ss,t,d=load_result(tmp_path/'r.json'); assert ss==s
    f=run('forward',ss,t,d); assert np.array_equal(f['developed'],r['developed'])
    g=run('drive',ss,t,d); assert g['recipe']['virtual_only']; assert np.max(g['delivered_dose'])<=CAP+1e-9
    for c in g['recipe']['commands']:
        assert .01<=c['dwell_us']<=100 and abs(c['dwell_us']/.01-round(c['dwell_us']/.01))<1e-8

def test_units():
    d=np.zeros((80,80)); d[0,0]=500/300; r=recipe(d,Settings(),Instrument(tick=.001)); assert abs(r['commands'][0]['dwell_us']-.125)<1e-9

def test_shift_adjoint():
    rng=np.random.default_rng(42); a=rng.random((80,80)); b=rng.random((80,80)); assert np.isclose(np.sum(shift(a,2,-1,1.2)*b),np.sum(a*shift(b,-2,1,1.2)))

def test_empty(): assert score(np.zeros((80,80)),np.zeros((80,80)),np.zeros((80,80)))==[1,1,None,0]
