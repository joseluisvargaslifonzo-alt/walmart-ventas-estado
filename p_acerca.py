"""Acerca de: el proyecto, el equipo y cómo citarlo."""
import streamlit as st

from common import REPO_URL, h2

st.markdown('<div class="page-h sm">Acerca del proyecto</div>'
            '<div class="lead" style="font-size:1.3rem">Un trabajo de curso que pregunta si los estados con más tiendas Walmart venden más, '
            'y muestra cuánto de esa relación es solo el tamaño del estado.</div>'
            '<div class="sub">Proyecto integrador del curso Big Data y Ciencia de Datos, Departamento de Tecnología Digital. Lima, Perú, 2026-II.</div>',
            unsafe_allow_html=True)

c1, c2 = st.columns([1, 1], gap="large")
with c1:
    h2("Equipo")
    st.markdown(
        '<div class="find"><div class="find-h">Vargas Lifonzo, José Luis</div><div class="find-t">Integrante</div></div>'
        '<div class="find"><div class="find-h">Puente Cabello, Kalheb Edgardo</div><div class="find-t">Integrante</div></div>'
        '<div class="find"><div class="find-h">Raúl López Amesquita</div><div class="find-t">Asesor</div></div>', unsafe_allow_html=True)
with c2:
    h2("Qué es y qué no es")
    st.markdown(
        '<div class="prose" style="color:#9FB0A8">Es un trabajo académico, sin relación con Walmart. Walmart es una marca de sus propietarios y aquí solo identifica '
        'el listado de tiendas que analizamos. Las ventas vienen de un archivo de terceros, con fechas simuladas. '
        'Por eso las cifras describen ese archivo, y el sitio no sirve para decidir dónde abrir tiendas.</div>', unsafe_allow_html=True)

h2("Código y datos")
st.markdown('<div class="prose" style="color:#9FB0A8">Este sitio está hecho con Streamlit y Plotly. El código y los datos están en un repositorio público de GitHub, '
            'para que cualquiera pueda repetir las cifras.</div>', unsafe_allow_html=True)
st.write("")
st.link_button("Ver el código en GitHub", REPO_URL, icon=":material/code:")

h2("Cómo citar")
st.code("Vargas Lifonzo, J. L., y Puente Cabello, K. E. (2026). Tiendas Walmart y ventas por estado [Aplicación web interactiva]. "
        "Proyecto integrador, Big Data y Ciencia de Datos. https://walmart-ventas-estado-edu.streamlit.app",
        language=None, wrap_lines=True)
