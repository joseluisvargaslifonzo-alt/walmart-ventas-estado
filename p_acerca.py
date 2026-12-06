"""Acerca de: el proyecto, el equipo y cómo citarlo."""
import streamlit as st

from common import REPO_URL, h2

st.markdown('<div class="page-h sm">Acerca del proyecto</div>'
            '<div class="lead" style="font-size:1.3rem">Un estudio de curso que pregunta si la cantidad de tiendas Walmart de un estado se asocia con sus ventas, '
            'y que muestra cuánto de esa asociación es solo el tamaño del estado.</div>'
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
        '<div class="prose" style="color:#9FB0A8">Es un trabajo académico. No es un producto de Walmart ni tiene relación con la empresa: Walmart es una marca de sus propietarios, '
        'y aquí se usa solo para identificar el listado de tiendas que se analiza. '
        'Las ventas provienen de un archivo de terceros cuyo origen no está acreditado y cuyas fechas se simularon, así que las cifras describen ese archivo y no a la empresa. '
        'No sirve para decidir dónde abrir tiendas.</div>', unsafe_allow_html=True)

h2("Código y datos")
st.markdown('<div class="prose" style="color:#9FB0A8">Este tablero está hecho con Streamlit y Plotly. El código y los datos que usa están en un repositorio público de GitHub, '
            'de modo que cualquier cifra se puede reproducir.</div>', unsafe_allow_html=True)
st.write("")
st.link_button("Ver el código en GitHub", REPO_URL, icon=":material/code:")

h2("Cómo citar")
st.code("Vargas Lifonzo, J. L., y Puente Cabello, K. E. (2026). Tiendas Walmart y ventas por estado [Tablero interactivo]. "
        "Proyecto integrador, Big Data y Ciencia de Datos. https://walmart-ventas-estado-edu.streamlit.app",
        language=None, wrap_lines=True)
