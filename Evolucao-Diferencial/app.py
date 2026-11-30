# Projeto acadêmico: UFES — Campus Alegre | Engenharia Química
# Disciplina: Otimização Não Linear | Grupo 2
# Andresa Gonçalves Zape
# Gabriel Scudino Freitas
# Leticia Scaramussa Souza
# Weverton Gonçalves Ewald
# Simulador interativo adaptado do notebook do grupo com auxílio do ChatGPT.

import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from ed_core import T_EXP, C_EXP, LIMITES, SEMENTES, modelo_CB, objetivo, simular

st.set_page_config(page_title='Laboratório de Evolução Diferencial',page_icon='📈',layout='wide')
YELLOW='#e3ad00'; GREEN='#17804c'; BLUE='#2563eb'; PURPLE='#8b5cf6'; TEAL='#078b80'
st.markdown('''<style>.block-container{padding-top:2rem;max-width:1500px} [data-testid="stMetric"]{border:1px solid #dedede;border-radius:10px;padding:12px} </style>''',unsafe_allow_html=True)
st.caption('UFES  ·  OTIMIZAÇÃO NÃO LINEAR  ·  SAPONIFICAÇÃO')
st.title('Laboratório de Evolução Diferencial')
st.write('Acompanhe a busca pelos parâmetros cinéticos da reação, usando os 34 dados experimentais do Grupo 2.')


@st.cache_data(show_spinner=False)
def run(seed,NP,F,CR,geracoes): return simular(seed,NP,F,CR,geracoes)

@st.cache_data(show_spinner=False)
def surface():
    xs=np.linspace(*LIMITES[0],80); ys=np.linspace(*LIMITES[1],60)
    z=np.array([[np.log10(objetivo([x,y])) for x in xs] for y in ys])
    return xs,ys,z

def fmt(v,d=6): return f'{v:.{d}f}'.replace('.',',')
def vec(v): return '('+'; '.join(fmt(x,5) for x in v)+')'

with st.sidebar:
    st.header('Configuração')
    seed=st.selectbox('Semente',SEMENTES)
    st.caption('Cada semente determina uma sequência reproduzível de sorteios.')
    with st.expander('Parâmetros do algoritmo'):
        NP=st.number_input('População (NP)',min_value=4,max_value=60,value=20,step=1)
        F=st.slider('Fator de mutação (F)',0.0,2.0,.7,.05)
        CR=st.slider('Taxa de cruzamento (CR)',0.0,1.0,.9,.05)
        geracoes=st.number_input('Gerações após inicialização',min_value=1,max_value=250,value=149,step=1)
    total=int(NP)*(1+int(geracoes))
    st.write(f'**Orçamento: {total:,} avaliações de J**'.replace(',','.'))
    auto=st.toggle('Reproduzir automaticamente',value=False)
    mode=st.radio('Avanço automático',['Etapa por etapa','Por avaliação','Por geração'],index=0)
    speed=st.select_slider('Velocidade',['Lenta','Normal','Rápida'],value='Normal')
    st.caption('Atualização dos gráficos: 2,5 s / 1,5 s / 1 s. Para percorrer a busca mais rapidamente, selecione Por geração.')
    zoom=st.checkbox('Aproximar região da população',value=False)
    st.caption('A versão padrão reproduz a configuração manual do notebook. Alterar os parâmetros cria novos experimentos.')
    st.divider()
    st.markdown('**Desenvolvido por**')
    st.markdown('Andresa Gonçalves Zape  \nGabriel Scudino Freitas  \nLeticia Scaramussa Souza  \nWeverton Gonçalves Ewald')
    st.caption('Grupo 2 · Engenharia Química · UFES, Campus Alegre')

NP=int(NP); geracoes=int(geracoes)
config=(seed,NP,F,CR,geracoes)
trace=run(*config); N=len(trace['events']); maxstep=4*N
if st.session_state.get('ed_config')!=config:
    st.session_state.ed_config=config
    st.session_state.ed_step=0
    st.session_state.ed_seek=0

def advance(delta=1):
    st.session_state.ed_step=min(maxstep,max(0,st.session_state.ed_step+delta))
def next_eval(): st.session_state.ed_step=min(maxstep,(st.session_state.ed_step//4+1)*4)
def next_gen(): st.session_state.ed_step=min(maxstep,(st.session_state.ed_step//(4*NP)+1)*4*NP)
def reset(): st.session_state.ed_step=0
def finish(): st.session_state.ed_step=maxstep
def seek(): st.session_state.ed_step=4*st.session_state.ed_seek

def point(fig,z,name,color,symbol='circle',size=12):
    fig.add_trace(go.Scatter(x=[z[0]],y=[z[1]],mode='markers',name=name,marker=dict(color=color,size=size,symbol=symbol,line=dict(color='white',width=1)),hovertemplate=name+'<br>ln(k)=%{x:.6f}<br>n=%{y:.6f}<extra></extra>'))

def arrow(fig,a,b,color):
    fig.add_annotation(x=b[0],y=b[1],ax=a[0],ay=a[1],xref='x',yref='y',axref='x',ayref='y',text='',showarrow=True,arrowhead=3,arrowwidth=2,arrowcolor=color)

def layout(fig,h=380):
    fig.update_layout(height=h,margin=dict(l=45,r=15,t=16,b=45),legend=dict(orientation='h',y=-.24,x=0),hovermode='closest')
    return fig

def population_plot(P,V,e,phase,best):
    xs,ys,z=surface()
    fig=go.Figure(go.Contour(x=xs,y=ys,z=z,colorscale=[[0,'#fff4c0'],[.5,'#c2c9cb'],[1,'#59676e']],opacity=.62,contours=dict(coloring='heatmap',showlines=False),colorbar=dict(title='log₁₀ J',len=.75),hovertemplate='ln(k)=%{x:.4f}<br>n=%{y:.4f}<br>log₁₀ J=%{z:.3f}<extra></extra>'))
    fig.add_trace(go.Scatter(x=P[:,0],y=P[:,1],mode='markers',name='População',customdata=np.column_stack([np.arange(1,NP+1),np.exp(P[:,0]),V]),marker=dict(color=YELLOW,size=9,line=dict(color='white',width=1)),hovertemplate='Indivíduo %{customdata[0]:.0f}<br>ln(k)=%{x:.6f}<br>k=%{customdata[1]:.6f}<br>n=%{y:.6f}<br>J=%{customdata[2]:.6f}<extra></extra>'))
    point(fig,best,'Melhor encontrado',GREEN,'star',16)
    extras=[]
    if e is not None and phase:
        a,b,c,i=e['a'],e['b'],e['c'],e['i']
        point(fig,P[i],f'Atual x{i+1}',BLUE,'diamond')
        for key,j in [('a',a),('b',b),('c',c)]: point(fig,P[j],f'x_{key} ({j+1})','#64748b','square',10)
        arrow(fig,P[c],P[b],'#64748b'); arrow(fig,P[a],e['v'],PURPLE)
        point(fig,e['v'],'Mutante v',PURPLE,'triangle-up',13);extras.append(e['v'])
        if phase>=2: point(fig,e['u'],'Candidato u',TEAL,'x',15);extras.append(e['u'])
    xr=LIMITES[0].tolist(); yr=LIMITES[1].tolist()
    if zoom:
        pts=np.vstack([P,*extras]); low=pts.min(axis=0); high=pts.max(axis=0); pad=np.maximum((high-low)*.18,[.0005,.0005]); xr=[max(xr[0],low[0]-pad[0]),min(xr[1],high[0]+pad[0])]; yr=[max(yr[0],low[1]-pad[1]),min(yr[1],high[1]+pad[1])]
    fig.update_xaxes(title='ln(k)',range=xr);fig.update_yaxes(title='n',range=yr)
    return layout(fig,420)

interval={'Lenta':2.5,'Normal':1.5,'Rápida':1.0}[speed] if auto and st.session_state.ed_step < maxstep else None

@st.fragment(run_every=interval)
def laboratorio():
    if auto and interval is not None:
        if mode=='Etapa por etapa': advance()
        elif mode=='Por avaliação': next_eval()
        else: next_gen()
    # Encerra as atualizações automáticas quando o orçamento é atingido.
    if interval is not None and st.session_state.ed_step >= maxstep:
        st.rerun()
    step=st.session_state.ed_step; q,phase=divmod(step,4)
    P=trace['pops'][q]; V=trace['scores'][q]; best=trace['best_points'][q]; bestj=float(trace['history'][NP+q-1]); e=trace['events'][q] if q<N else None
    buttons=st.columns(6)
    buttons[0].button('Reiniciar',on_click=reset,use_container_width=True)
    buttons[1].button('← Etapa',on_click=advance,args=(-1,),disabled=step==0,use_container_width=True)
    buttons[2].button('Próxima etapa →',on_click=advance,disabled=q==N,type='primary',use_container_width=True)
    buttons[3].button('Próx. avaliação',on_click=next_eval,disabled=q==N,use_container_width=True)
    buttons[4].button('Próx. geração',on_click=next_gen,disabled=q==N,use_container_width=True)
    buttons[5].button('Ir ao resultado',on_click=finish,use_container_width=True)
    st.session_state.ed_seek=q
    st.slider('Candidatos avaliados após a inicialização',0,N,key='ed_seek',on_change=seek)
    st.progress((NP+q)/total,text=f'{NP+q} de {total} avaliações registradas · {q//NP} de {geracoes} gerações completas')
    m=st.columns(4)
    for col,label,value in zip(m,['Avaliações de J','Melhor J acumulado','Melhor k','Melhor n'],[str(NP+q),fmt(bestj,6),fmt(np.exp(best[0]),8),fmt(best[1],7)]): col.metric(label,value)
    left,right=st.columns([1.2,1])
    with left:
        st.subheader('População no espaço de busca')
        st.plotly_chart(population_plot(P,V,e,phase,best),use_container_width=True,key='space')
        st.caption('O fundo é um mapa de log₁₀ J calculado à parte; não entra no orçamento de avaliações do método.')
    with right:
        st.subheader('O que está acontecendo?')
        if q==N:
            st.success('Execução concluída. Orçamento de avaliações atingido.')
            st.latex(r'z^*=(\ln k^*,n^*)'); st.write('Melhor vetor:',vec(best))
        elif phase==0:
            st.markdown('**1 · Inicialização / população atual**')
            st.write(f'A população contém {NP} pares (ln k, n). Cada indivíduo já possui seu valor de J. O próximo indivíduo a evoluir é o número {e["i"]+1}.')
            st.code('pop = rng.uniform(lo, hi, (NP, 2))\nvals = np.array([func(x) for x in pop])',language='python')
        elif phase==1:
            st.markdown('**2 · Mutação**'); st.latex(r'v=x_a+F(x_b-x_c)')
            st.write(f'Indivíduos sorteados: a={e["a"]+1}, b={e["b"]+1}, c={e["c"]+1}.')
            for name,j in [('xₐ',e['a']),('xᵦ',e['b']),('x꜀',e['c'])]: st.write(f'{name} = {vec(P[j])}')
            st.write('Mutante antes dos limites:',vec(e['raw'])); st.write('Mutante após np.clip:',vec(e['v']))
            st.code('v = np.clip(pop[a] + F*(pop[b]-pop[c]), lo, hi)',language='python')
        elif phase==2:
            st.markdown('**3 · Cruzamento**'); st.write(f'CR = {CR:.0%}. Pelo menos uma coordenada é herdada do mutante.')
            st.dataframe(pd.DataFrame({'Coordenada':['ln(k)','n'],'Original':P[e['i']],'Mutante':e['v'],'Origem':['Mutante' if x else 'Original' for x in e['mask']],'Candidato u':e['u']}),hide_index=True,use_container_width=True)
            st.code('mask = rng.random(2) < CR\nmask[rng.integers(2)] = True\nu = np.where(mask, v, pop[i])',language='python')
        else:
            st.markdown('**4 · Seleção**'); a,bcol=st.columns(2); a.metric('J do original',fmt(e['oldj'])); bcol.metric('J do candidato',fmt(e['fu']))
            if e['accepted']: st.success('Candidato aceito: J novo ≤ J anterior.')
            else: st.warning('Candidato rejeitado: J novo > J anterior.')
            st.code('fu = func(u)\nif fu <= vals[i]:\n    pop[i], vals[i] = u, fu',language='python')
            st.caption('A avaliação exibida é uma prévia; clique em próxima etapa para registrá-la no contador e atualizar a população.')
    c1,c2=st.columns(2)
    with c1:
        st.subheader('Convergência de J')
        hist=trace['history'][:NP+q]; fig=go.Figure(go.Scatter(x=np.arange(1,len(hist)+1),y=hist,mode='lines',line=dict(color=YELLOW,shape='hv',width=2.5),name='Melhor J'))
        fig.update_xaxes(title='Avaliações de J');fig.update_yaxes(title='Melhor J acumulado',type='log'); st.plotly_chart(layout(fig,330),use_container_width=True,key='conv')
    with c2:
        st.subheader('Concentração: experimento × modelo')
        t=np.linspace(0,3000,350); fig=go.Figure();fig.add_trace(go.Scatter(x=T_EXP,y=C_EXP,mode='markers',name='Experimental',marker=dict(color='#444',size=6)));fig.add_trace(go.Scatter(x=t,y=modelo_CB(t,np.exp(best[0]),best[1]),name='Melhor modelo',line=dict(color=GREEN,width=2.5)))
        if e is not None and phase>=2: fig.add_trace(go.Scatter(x=t,y=modelo_CB(t,np.exp(e['u'][0]),e['u'][1]),name='Candidato u',line=dict(color=TEAL,dash='dash')))
        fig.update_xaxes(title='Tempo (s)');fig.update_yaxes(title='NaOH (mol/L)');st.plotly_chart(layout(fig,330),use_container_width=True,key='fit')
    with st.expander('Tabela da população atual',expanded=False):
        df=pd.DataFrame({'Indivíduo':np.arange(1,NP+1),'ln(k)':P[:,0],'k':np.exp(P[:,0]),'n':P[:,1],'J':V})
        st.dataframe(df,hide_index=True,use_container_width=True);st.download_button('Exportar população CSV',df.to_csv(index=False).encode('utf-8'),'populacao.csv','text/csv')

laboratorio()
with st.expander('Comparar as cinco sementes do projeto',expanded=False):
    if st.button('Executar cinco sementes com os parâmetros atuais'):
        rows=[];fig=go.Figure()
        for s in SEMENTES:
            tr=run(s,NP,F,CR,geracoes); z=tr['best_points'][-1];h=tr['history'];rows.append({'Semente':s,'k*':np.exp(z[0]),'n*':z[1],'J*':h[-1],'Avaliações':len(h)})
            fig.add_trace(go.Scatter(x=np.arange(1,len(h)+1),y=h,name=str(s),mode='lines'))
        df=pd.DataFrame(rows);st.session_state.ed_comparison=(config[1:],df,fig)
    if 'ed_comparison' in st.session_state:
        params,df,fig=st.session_state.ed_comparison
        if params==config[1:]:
            st.dataframe(df,hide_index=True,use_container_width=True,column_config={'k*':st.column_config.NumberColumn(format='%.8f'),'n*':st.column_config.NumberColumn(format='%.7f'),'J*':st.column_config.NumberColumn(format='%.9f')});fig.update_yaxes(type='log',title='Melhor J');fig.update_xaxes(title='Avaliações');st.plotly_chart(layout(fig),use_container_width=True);st.download_button('Baixar resultados CSV',df.to_csv(index=False).encode('utf-8'),'resultados_ed.csv','text/csv')
        else: st.info('Os parâmetros mudaram. Execute a comparação novamente.')
with st.expander('Modelo matemático e origem dos dados'):
    st.latex(r'C_B(t)=[C_0^{1-n}+(n-1)kt]^{1/(1-n)}');st.latex(r'J(z)=\sum_{i=1}^{34}[1000(C_{B,i}^{exp}-C_B(t_i;k,n))]^2');st.write('C₀ = 0,045 mol/L; T = 19,1 °C. Dados, calibração e DE/rand/1/bin extraídos do notebook Trabalho_Final_Otimizacao_Grupo2.ipynb. O algoritmo é executado em Python, com rastreamento de cada candidato. Não utiliza o SciPy para a evolução, preservando a lógica manual do trabalho.')
