import numpy as np
from cg_core import executar_cg, PONTOS_INICIAIS

for k,n in PONTOS_INICIAIS:
    for analytic in (True,False):
        r=executar_cg(k,n,analytic)
        assert len(r["aval_j"])==r["nfev"]
        assert len(r["pontos"])==r["nit"]+1
        assert np.all(np.diff(r["historico"])<=0)
        assert abs(r["fun"]-88.969328888)<1e-5
        assert abs(np.exp(r["x"][0])-.0556502)<1e-5
        assert abs(r["x"][1]-1.90747)<1e-4
        print(k,n,analytic,r["nfev"],r["fun"],r["message"])
