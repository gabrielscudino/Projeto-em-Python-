"""Página interativa do Gradiente Conjugado."""
import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from ed_core import T_EXP, C_EXP, LIMITES, objetivo, modelo_CB
from cg_core import PONTOS_INICIAIS, executar_cg

YELLOW="#e3ad00"; GREEN="#17804c"; BLUE="#2563eb"; PURPLE="#8b5cf6"
st.markdown('''<style>.block-container{padding-top:2rem;max-width:1500px} [data-testid="stMetric"]{border:1px solid #dedede;border-radius:10px;padding:12px}</style>''',unsafe_allow_html=True)
st.caption("UFES · OTIMIZAÇÃO NÃO LINEAR · SAPONIFICAÇÃO")
st.title("Laboratório de Gradiente Conjugado")
st.write("Acompanhe a trajetória real do método CG do SciPy sobre a mesma função objetivo da Evolução Diferencial.")

@st.cache_data(show_spinner=False,max_entries=24)
def run(k0,n0,analitico,gtol,maxiter):
    return executar_cg(k0,n0,analitico,gtol,maxiter)

@st.cache_data(show_spinner=False)
def surface():
    xs=np.linspace(*LIMITES[0],80); ys=np.linspace(*LIMITES[1],60)
    z=np.array([[np.log10(max(objetivo([x,y]),1e-300)) for x in xs] for y in ys])
    return xs,ys,z

def fmt(x,d=6): return f"{x:.{d}f}".replace(".",",")
def vec(x): return "("+ "; ".join(fmt(v,5) for v in x)+")"

with st.sidebar:
    st.header("Configuração")
    choice=st.selectbox("Ponto inicial",range(4),format_func=lambda i:f"k₀ = {PONTOS_INICIAIS[i][0]:g} | n₀ = {PONTOS_INICIAIS[i][1]:g}")
    k0,n0=PONTOS_INICIAIS[choice]
    grad=st.radio("Tipo de gradiente",["Analítico (notebook original)","Numérico (sem jac)"])
    analytic=grad.startswith("Analítico")
    with st.expander("Critérios de parada"):
        exponent=st.slider("Expoente da tolerância: 10⁻ᵖ",3,10,8)
        maxiter=st.number_input("Máximo de iterações",1,500,500)
    gtol=10.0**(-exponent)
    auto=st.toggle("Reproduzir automaticamente",value=False,key="cg_auto")
    speed=st.select_slider("Velocidade",["Lenta","Normal","Rápida"],value="Normal",key="cg_speed")
    zoom=st.checkbox("Aproximar trajetória",value=False,key="cg_zoom")
    st.caption("O CG não impõe limites. A caixa amarela/cinza é a região de referência usada na ED.")
    st.divider()
    st.markdown("**Desenvolvido por**")
    st.markdown("Andresa Gonçalves Zape  \nGabriel Scudino Freitas  \nLeticia Scaramussa Souza  \nWeverton Gonçalves Ewald")
    st.caption("Grupo 2 · Engenharia Química · UFES, Campus Alegre")

config=(k0,n0,analytic,gtol,int(maxiter))
r=run(*config); last=len(r["pontos"])-1
if st.session_state.get("cg_config")!=config:
    st.session_state.cg_config=config
    st.session_state.cg_step=0
    st.session_state.cg_seek=0

def move(delta):
    st.session_state.cg_step=min(last,max(0,st.session_state.cg_step+delta))
def reset(): st.session_state.cg_step=0
def finish(): st.session_state.cg_step=last
def seek(): st.session_state.cg_step=st.session_state.cg_seek

def layout(fig,h=380):
    fig.update_layout(height=h,margin=dict(l=48,r=15,t=15,b=55),legend=dict(orientation="h",y=-.23,x=0))
    return fig

def arrow(fig,a,b,color):
    fig.add_annotation(x=b[0],y=b[1],ax=a[0],ay=a[1],xref="x",yref="y",axref="x",ayref="y",text="",showarrow=True,arrowhead=3,arrowwidth=2.5,arrowcolor=color)

def pathplot(q):
    xs,ys,z=surface()
    p=r["pontos"][:q+1]
    fig=go.Figure(go.Contour(x=xs,y=ys,z=z,colorscale=[[0,"#fff4c0"],[.5,"#c2c9cb"],[1,"#59676e"]],opacity=.62,contours=dict(coloring="heatmap",showlines=False),colorbar=dict(title="log₁₀ J",len=.75)))
    fig.add_trace(go.Scatter(x=p[:,0],y=p[:,1],mode="lines+markers",name="Iteradas aceitas",line=dict(color=BLUE,width=2),marker=dict(size=8),customdata=np.column_stack([np.arange(len(p)),r["js"][:q+1]]),hovertemplate="Iteração %{customdata[0]:.0f}<br>ln(k)=%{x:.6f}<br>n=%{y:.6f}<br>J=%{customdata[1]:.6f}<extra></extra>"))
    fig.add_trace(go.Scatter(x=[p[0,0]],y=[p[0,1]],mode="markers",name="Ponto inicial",marker=dict(color=YELLOW,size=12,symbol="diamond")))
    fig.add_trace(go.Scatter(x=[p[-1,0]],y=[p[-1,1]],mode="markers",name="Ponto atual",marker=dict(color=GREEN,size=14,symbol="star")))
    if q: arrow(fig,p[-2],p[-1],BLUE)
    g=r["gs"][q]
    norm=np.linalg.norm(g)
    if np.isfinite(norm) and norm>1e-10:
        # Comprimento normalizado para mostrar somente a direção de máxima descida.
        tip=p[-1]-.35*g/norm
        arrow(fig,p[-1],tip,PURPLE)
        fig.add_trace(go.Scatter(x=[p[-1,0],tip[0]],y=[p[-1,1],tip[1]],mode="lines",name="−∇J (normalizado)",line=dict(color=PURPLE,dash="dash",width=2)))
    lo=np.minimum(LIMITES[:,0],p.min(axis=0)); hi=np.maximum(LIMITES[:,1],p.max(axis=0))
    if zoom:
        pzoom=p[max(0,q-5):]; lo=pzoom.min(axis=0);hi=pzoom.max(axis=0)
        pad=np.maximum(.2*(hi-lo),[.02,.02]);lo-=pad;hi+=pad
    fig.update_xaxes(title="ln(k)",range=[lo[0],hi[0]]);fig.update_yaxes(title="n",range=[lo[1],hi[1]])
    return layout(fig,440)

interval={"Lenta":2.5,"Normal":1.5,"Rápida":1.0}[speed] if auto and st.session_state.cg_step<last else None

@st.fragment(run_every=interval)
def laboratorio():
    if interval is not None:
        move(1)
        if st.session_state.cg_step>=last: st.rerun()
    q=st.session_state.cg_step; z=r["pontos"][q]; g=r["gs"][q]
    nav=st.columns(4)
    nav[0].button("Reiniciar",on_click=reset,use_container_width=True)
    nav[1].button("← Iteração",on_click=move,args=(-1,),disabled=q==0,use_container_width=True)
    nav[2].button("Próxima iteração →",on_click=move,args=(1,),disabled=q==last,type="primary",use_container_width=True)
    nav[3].button("Ir ao resultado",on_click=finish,use_container_width=True)
    if last>0:
        st.session_state.cg_seek=q
        st.slider("Iteração aceita",0,last,key="cg_seek",on_change=seek)
    count=int(r["indices"][q]) if q<last else r["nfev"]
    st.progress(q/max(last,1) if last else 1.0,text=f"{q} de {last} iterações aceitas · {count} avaliações de J registradas")
    m=st.columns(5)
    for col,label,val in zip(m,["Iteração","Avaliações de J","J atual","k atual","n atual"],[q,count,fmt(r["js"][q]),fmt(np.exp(z[0]),8),fmt(z[1],7)]): col.metric(label,val)
    left,right=st.columns([1.2,1])
    with left:
        st.subheader("Trajetória no espaço de busca")
        st.plotly_chart(pathplot(q),use_container_width=True,key="cg_path")
        st.caption("Seta azul: deslocamento aceito. Seta roxa: direção de máxima descida normalizada (não necessariamente a direção conjugada).")
    with right:
        st.subheader("O que está acontecendo?")
        if q==0:
            st.markdown("**1 · Ponto inicial e gradiente**")
            st.write("Partimos de um único vetor z₀, ao contrário da população da Evolução Diferencial.")
            st.write("Ponto inicial:",vec(z))
            st.latex(r"d_0=-\nabla J(z_0)")
        else:
            st.markdown("**2 · Direção conjugada e busca linear**")
            st.latex(r"d_i=-g_i+\beta_i d_{i-1}")
            st.latex(r"\beta_i^{PR+}=\max\left(0,\frac{g_i^T(g_i-g_{i-1})}{g_{i-1}^Tg_{i-1}}\right)")
            delta=z-r["pontos"][q-1]
            st.latex(r"z_i=z_{i-1}+\alpha_{i-1}d_{i-1}")
            st.write("Deslocamento real aceito:",vec(delta))
            st.caption("O SciPy faz a busca linear internamente. O gráfico mostra a trajetória observada, não valores inventados de α ou β.")
        st.write("Gradiente no ponto atual:",vec(g))
        st.metric("Norma do gradiente (∞)",f"{np.linalg.norm(g,ord=np.inf):.3e}")
        st.caption("Gradiente exibido calculado à parte para fins didáticos; não altera nfev do solver.")
        if q==last:
            if r["success"]: st.success("SciPy sinalizou convergência.")
            else: st.warning("SciPy terminou sem sinalizar sucesso. Confira a mensagem e a precisão do ajuste.")
            st.write(r["message"])
            st.write(f"Total: {r['nit']} iterações, {r['nfev']} avaliações de J e {r['njev']} avaliações de gradiente.")
    c1,c2=st.columns(2)
    with c1:
        st.subheader("Convergência de J")
        h=r["historico"][:count]
        fig=go.Figure(go.Scatter(x=np.arange(1,len(h)+1),y=h,mode="lines",line=dict(color=YELLOW,shape="hv",width=2.5),name="Melhor J acumulado"))
        fig.update_xaxes(title="Avaliações de J");fig.update_yaxes(title="Melhor J",type="log")
        st.plotly_chart(layout(fig,330),use_container_width=True,key="cg_conv")
    with c2:
        st.subheader("Concentração: experimento × modelo")
        t=np.linspace(0,3000,350)
        fig=go.Figure();fig.add_trace(go.Scatter(x=T_EXP,y=C_EXP,mode="markers",name="Experimental",marker=dict(color="#444",size=6)))
        fig.add_trace(go.Scatter(x=t,y=modelo_CB(t,np.exp(z[0]),z[1]),name="Modelo atual",line=dict(color=GREEN,width=2.5)))
        fig.update_xaxes(title="Tempo (s)");fig.update_yaxes(title="NaOH (mol/L)")
        st.plotly_chart(layout(fig,330),use_container_width=True,key="cg_fit")
    with st.expander("Tabela das iterações aceitas"):
        p=r["pontos"][:q+1]
        df=pd.DataFrame({"Iteração":np.arange(q+1),"ln(k)":p[:,0],"k":np.exp(p[:,0]),"n":p[:,1],"J":r["js"][:q+1],"Norma ∞":np.linalg.norm(r["gs"][:q+1],ord=np.inf,axis=1)})
        st.dataframe(df,hide_index=True,use_container_width=True)
        st.download_button("Exportar trajetória CSV",df.to_csv(index=False).encode("utf-8"),"trajetoria_cg.csv","text/csv")
    with st.expander("Avaliações de J — incluindo a busca linear"):
        p=r["aval_z"][:count]
        st.dataframe(pd.DataFrame({"Avaliação":np.arange(1,len(p)+1),"ln(k)":p[:,0],"n":p[:,1],"J":r["aval_j"][:count],"Melhor J":r["historico"][:count]}),hide_index=True,use_container_width=True)

laboratorio()

with st.expander("Comparar os quatro pontos iniciais",expanded=False):
    if st.button("Executar os quatro pontos iniciais"):
        rows=[]; fig=go.Figure()
        for k,n in PONTOS_INICIAIS:
            tr=run(k,n,analytic,gtol,int(maxiter))
            rows.append({"k₀":k,"n₀":n,"k*":np.exp(tr["x"][0]),"n*":tr["x"][1],"J*":tr["fun"],"Iterações":tr["nit"],"Avaliações de J":tr["nfev"],"Sucesso":tr["success"]})
            h=tr["historico"]
            fig.add_trace(go.Scatter(x=np.arange(1,len(h)+1),y=h,name=f"k₀={k:g}; n₀={n:g}",mode="lines"))
        st.session_state.cg_comparison=(config[2:],pd.DataFrame(rows),fig)
    if "cg_comparison" in st.session_state:
        pars,df,fig=st.session_state.cg_comparison
        if pars==config[2:]:
            st.dataframe(df,hide_index=True,use_container_width=True)
            fig.update_xaxes(title="Avaliações de J");fig.update_yaxes(title="Melhor J",type="log")
            st.plotly_chart(layout(fig),use_container_width=True)
            st.download_button("Exportar comparação CSV",df.to_csv(index=False).encode("utf-8"),"resultados_cg.csv","text/csv")
        else: st.info("Configuração alterada. Execute novamente a comparação.")

with st.expander("Código SciPy e modelo matemático"):
    st.code("res = minimize(objetivo, z0, method='CG',"+("\n               jac=gradiente," if analytic else "")+"\n               options={'gtol': "+str(gtol)+", 'maxiter': "+str(maxiter)+"})",language="python")
    st.write("Sem jac, o SciPy estima o gradiente por diferenças finitas, o que normalmente aumenta as avaliações de J. A tabela do trabalho original foi produzida com gradiente analítico.")
    st.latex(r"C_B(t)=[C_0^{1-n}+(n-1)kt]^{1/(1-n)}")
    st.latex(r"J(z)=\sum_{i=1}^{34}[1000(C_{B,i}^{exp}-C_B(t_i;k,n))]^2")
    st.caption("GTOL usa por padrão a norma infinito do gradiente no SciPy CG; maxiter limita iterações, não avaliações.")
