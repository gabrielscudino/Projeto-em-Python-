"""Gradiente Conjugado de Polak-Ribière via SciPy; registra o caminho e cada avaliação."""
import numpy as np
from scipy.optimize import minimize, approx_fprime
from ed_core import C0, C_EXP, T_EXP, modelo_CB, objetivo

PONTOS_INICIAIS = [(0.01, 2.0), (0.001, 1.5), (0.5, 2.8), (0.1, 1.2)]

def gradiente(z):
    """Expressão analítica do notebook acadêmico (região regular n != 1)."""
    lnk, n = z
    if abs(n-1) < 1e-6:
        return approx_fprime(np.asarray(z), objetivo, 1e-7)
    k = np.exp(lnk)
    CB = modelo_CB(T_EXP, k, n)
    B = np.maximum(C0**(1-n)+(n-1)*k*T_EXP, 1e-300)
    dC_dlnk = -k*T_EXP*CB/B
    dC_dn = CB*(np.log(B)/(1-n)**2 + (k*T_EXP-C0**(1-n)*np.log(C0))/((1-n)*B))
    r = 1000*(C_EXP-CB)
    return np.array([-2*np.sum(r*1000*dC_dlnk), -2*np.sum(r*1000*dC_dn)])

def executar_cg(k0=0.01, n0=2.0, analitico=True, gtol=1e-8, maxiter=500):
    """A trajetória contém iteradas aceitas; avaliações de busca linear são registradas à parte."""
    z0 = np.array([np.log(k0), n0], dtype=float)
    aval_z, aval_j = [], []
    trajetoria, indices = [z0.copy()], [1]
    def contado(z):
        j = objetivo(z)
        aval_z.append(np.array(z, copy=True))
        aval_j.append(j)
        return j
    def callback(zk):
        trajetoria.append(np.array(zk, copy=True))
        indices.append(len(aval_j))
    with np.errstate(over="ignore", invalid="ignore", divide="ignore", under="ignore"):
        res = minimize(contado, z0, method="CG", jac=gradiente if analitico else None,
                       callback=callback, options={"gtol":gtol,"maxiter":maxiter})
        pontos = np.asarray(trajetoria)
        # Diagnósticos de visualização fora da contagem de avaliações do solver.
        js = np.array([objetivo(z) for z in pontos])
        gs = np.array([gradiente(z) if analitico else approx_fprime(z, objetivo, np.sqrt(np.finfo(float).eps)) for z in pontos])
    if len(indices)>1:
        indices[-1] = max(indices[-1], len(aval_j))
    return dict(pontos=pontos, indices=np.asarray(indices), js=js, gs=gs,
                aval_z=np.asarray(aval_z), aval_j=np.asarray(aval_j),
                historico=np.minimum.accumulate(np.where(np.isfinite(aval_j),aval_j,np.inf)),
                x=np.array(res.x), fun=float(res.fun), nit=int(res.nit),
                nfev=int(res.nfev), njev=int(res.njev), success=bool(res.success),
                message=str(res.message))
