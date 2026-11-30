# Laboratório de Otimização Não Linear — Grupo 2 / UFES
import streamlit as st

st.set_page_config(page_title="Laboratório de Otimização Não Linear", page_icon="📈", layout="wide")
pagina = st.navigation([
    st.Page("ed_page.py", title="Evolução Diferencial", icon="📈", default=True),
    st.Page("cg_page.py", title="Gradiente Conjugado", icon="📉"),
], position="sidebar")
pagina.run()
