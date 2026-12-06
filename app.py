"""Tiendas Walmart y ventas por estado (EE. UU.): sitio del proyecto integrador.
Ejecutar desde esta carpeta:  streamlit run app.py
"""
import streamlit as st

st.set_page_config(page_title="Tiendas Walmart y ventas por estado", page_icon=":material/storefront:",
                   layout="wide", initial_sidebar_state="collapsed")

from common import css, pie_de_pagina  # noqa: E402  (set_page_config debe ir primero)

css()

paginas = [
    st.Page("p_inicio.py", title="Inicio", icon=":material/home:", default=True),
    st.Page("p_explorar.py", title="Explorar", icon=":material/map:", url_path="explorar"),
    st.Page("p_analisis.py", title="Análisis", icon=":material/insights:", url_path="analisis"),
    st.Page("p_metodo.py", title="Datos y método", icon=":material/menu_book:", url_path="datos-y-metodo"),
    st.Page("p_acerca.py", title="Acerca de", icon=":material/info:", url_path="acerca-de"),
]
st.navigation(paginas, position="top").run()
pie_de_pagina()
