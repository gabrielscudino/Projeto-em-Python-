"""Modelo cinético e DE/rand/1/bin do notebook Grupo 2, com rastreamento."""
import numpy as np

T_EXP = np.array([0,10,20,30,40,60,80,100,120,150,180,210,240,300,360,420,480,540,600,660,720,840,960,1080,1200,1320,1440,1560,1680,1800,2100,2400,2700,3000], dtype=float)
LAMBDA_EXP = np.array([9.55,8.58,8.4,8.14,7.97,7.65,7.37,7.13,6.9,6.62,6.37,6.15,5.95,5.64,5.38,5.18,5.0,4.85,4.72,4.61,4.51,4.35,4.22,4.1,4.02,3.95,3.88,3.82,3.78,3.73,3.63,3.56,3.52,3.47])
C0 = .045
T = 19.1 + 273.15
L0 = 1000*.195*(1+.0184*(T-294))*C0
LINF = 1000*.070*(1+.0284*(T-294))*C0
C_EXP = C0*(1-(L0-LAMBDA_EXP)/(L0-LINF))
LIMITES = np.array([[np.log(1e-4),np.log(1.)],[1.05,3.]])
SEMENTES = [2026,2027,2028,2029,2030]

def modelo_CB(t,k,n,C0=C0):
    t=np.asarray(t,dtype=float)
    if abs(n-1.) < 1e-8:
        return C0*np.exp(-k*t)
    base=np.maximum(C0**(1-n)+(n-1)*k*t,1e-300)
    return base**(1./(1-n))

def objetivo(z):
    lnk,n=z
    r=1000*(C_EXP-modelo_CB(T_EXP,np.exp(lnk),n))
    return float(np.sum(r**2))

def simular(seed=2026, NP=20, F=.7, CR=.9, geracoes=149):
    """Mesmas operações e ordem dos sorteios do notebook; atualiza a população imediatamente."""
    assert NP>=4 and geracoes>=1
    rng=np.random.default_rng(seed)
    lo,hi=LIMITES[:,0],LIMITES[:,1]
    pop=rng.uniform(lo,hi,(NP,2))
    vals=np.array([objetivo(x) for x in pop])
    history=list(np.minimum.accumulate(vals))
    pops=[pop.copy()]; scores=[vals.copy()]; events=[]
    best_i=int(np.argmin(vals)); best_x=pop[best_i].copy(); best_f=float(vals[best_i]); best_points=[best_x.copy()]
    for q in range(NP*geracoes):
        i=q%NP
        a,b,c=rng.choice(np.delete(np.arange(NP),i),3,replace=False)
        raw=pop[a]+F*(pop[b]-pop[c]); v=np.clip(raw,lo,hi)
        mask=rng.random(2)<CR
        mask[rng.integers(2)]=True
        u=np.where(mask,v,pop[i]); fu=objetivo(u)
        accepted=bool(fu<=vals[i])
        events.append(dict(i=i,a=int(a),b=int(b),c=int(c),raw=raw,v=v,mask=mask,u=u,fu=fu,oldj=float(vals[i]),accepted=accepted))
        if accepted:
            pop[i],vals[i]=u,fu
            if fu<best_f: best_f,best_x=fu,u.copy()
        best_points.append(best_x.copy())
        history.append(best_f)
        pops.append(pop.copy()); scores.append(vals.copy())
    return dict(pops=np.asarray(pops),scores=np.asarray(scores),events=events,history=np.asarray(history),best_points=np.asarray(best_points),NP=NP,F=F,CR=CR,seed=seed)
