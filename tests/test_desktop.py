from dataclasses import replace
import numpy as np
import pytest
from desktop import calculate, unpack, SOURCES
import twinlitho_workflows as tl

def test_transfer():
    r=calculate('inverse',tl.Settings(steps=2)); s,t,d=unpack(r)
    f=calculate('forward',s,SOURCES[2],(s,t,d))
    assert np.array_equal(f['developed'],r['developed'])
    new=replace(s,threshold_uC_cm2=600)
    g=calculate('forward',new,SOURCES[2],(s,t,d))
    assert np.allclose(np.array(g['planned_dose'])*600,d*300)
    with pytest.raises(ValueError): calculate('forward',replace(s,threshold_uC_cm2=1),SOURCES[2],(s,t,d))

def test_sources():
    s=tl.Settings(steps=2)
    for workflow in ('forward','drive'):
        r=calculate(workflow,s,SOURCES[1]); assert np.allclose(r['planned_dose'],tl.Model(s).inverse(tl.layout(s.family,s.seed)))
    with pytest.raises(ValueError): calculate('drive',s,SOURCES[2])
