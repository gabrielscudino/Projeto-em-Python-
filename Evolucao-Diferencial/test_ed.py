"""Testes de referência executáveis sem Streamlit."""
import numpy as np
from ed_core import simular, SEMENTES, LIMITES

for seed in SEMENTES:
    r=simular(seed)
    z=r['best_points'][-1]
    h=r['history']
    assert len(h)==3000
    assert len(r['events'])==2980
    assert np.all(np.diff(h)<=0)
    assert np.all(r['pops']>=LIMITES[:,0])
    assert np.all(r['pops']<=LIMITES[:,1])
    assert np.isclose(h[-1],88.969328888,rtol=0,atol=1e-6)
    assert np.isclose(np.exp(z[0]),0.05565023,rtol=0,atol=1e-6)
    assert np.isclose(z[1],1.9074698,rtol=0,atol=1e-5)
    print(f'{seed}: k={np.exp(z[0]):.8f}; n={z[1]:.7f}; J={h[-1]:.9f}; avaliações={len(h)}')
print('Cinco sementes verificadas.')
