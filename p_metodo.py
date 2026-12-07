"""Datos y método: de dónde salen las cifras, cómo se calculan y qué significan."""
import unicodedata

import pandas as pd
import streamlit as st

from common import cargar, h2, resumen, tabla_estados, tabla_html

est, cubo = cargar()
S = resumen()
df = tabla_estados(est, cubo)

st.markdown('<div class="page-h sm">Datos y método</div>'
            '<div class="sub">De dónde salen las cifras, cómo las calculamos y qué significa cada término.</div>', unsafe_allow_html=True)

t1, t2, t3, t4 = st.tabs(["Datos", "Cómo se hizo", "Glosario", "Límites y fuentes"])

# ───────────────────────── datos ─────────────────────────
with t1:
    h2("Tres fuentes, una fila por estado", "Cruzamos el listado de tiendas, un archivo de ventas y la población del Censo 2020.")
    src = pd.DataFrame([
        ("Listado de tiendas Walmart", "Nombre y ubicación de cada tienda", f"{S['tiendas_total']:,} tiendas", "Noviembre de 2018"),
        ("Ventas minoristas de terceros", "Estado, categoría, tipo de cliente, monto y ganancia", f"{S['registros']:,} ventas en 5,496 pedidos", "2012-2015 (movidas a 2022-2025)"),
        ("Censo 2020 de EE. UU.", "Habitantes de cada estado", "52 estados y territorios", "2020")],
        columns=["Fuente", "Qué contiene", "Tamaño", "Fechas"])
    tabla_html(src, primera=True)

    h2("Qué hicimos con las fechas")
    st.markdown('<div class="prose">Las ventas son de 2012 a 2015. Movimos las fechas <b>diez años</b>, a 2022-2025, para que coincidan con el periodo del proyecto. '
                'No cambia ningún monto ni estado.</div>', unsafe_allow_html=True)

    st.write("")
    with st.expander("Ver la comprobación de que no se perdió nada"):
        conc = pd.DataFrame([("Tiendas", "4,654", f"{S['tiendas_total']:,}", "0"),
                             ("Ventas registradas", "8,399", f"{S['registros']:,}", "0"),
                             ("Monto de ventas", "USD 14,915,600.82", f"USD {S['ventas']:,.2f}", "0"),
                             ("Estados y territorios", "52 con tienda", "48 con ventas entran al análisis", "4 sin ventas, declarados")],
                            columns=["Qué se contó", "Antes de preparar", "Después", "Diferencia"])
        tabla_html(conc, primera=True)
        st.caption(f"{S['tiendas_48']:,} de las {S['tiendas_total']:,} tiendas están en estados con ventas.")

    h2("Los datos por estado")
    t = df.sort_values(["ventas", "n_tiendas"], ascending=False)[["state_name", "state_abbr", "region_es", "grupo", "n_tiendas", "poblacion_2020", "registros", "ventas",
                                                                  "ganancia", "ventas_por_tienda", "tiendas_x100k"]].copy()
    t["tiendas_x100k"] = t.tiendas_x100k.round(2)
    t.columns = ["Estado", "Sigla", "Región", "Presencia de tiendas", "Tiendas", "Habitantes (2020)", "Número de ventas", "Ventas (USD)", "Ganancia (USD)",
                 "Ventas por tienda (USD)", "Tiendas por 100 mil hab."]
    st.dataframe(t, width="stretch", hide_index=True, height=420, column_config={
        "Tiendas": st.column_config.NumberColumn(format="localized"), "Habitantes (2020)": st.column_config.NumberColumn(format="localized"),
        "Número de ventas": st.column_config.NumberColumn(format="localized"),
        "Ventas (USD)": st.column_config.ProgressColumn(format="dollar", min_value=0, max_value=float(t["Ventas (USD)"].max())),
        "Ganancia (USD)": st.column_config.NumberColumn(format="dollar"), "Ventas por tienda (USD)": st.column_config.NumberColumn(format="dollar")})
    st.download_button("Descargar la tabla (CSV)", t.to_csv(index=False).encode("utf-8"), "base_por_estado.csv", "text/csv", icon=":material/download:")

# ───────────────────────── cómo se hizo ─────────────────────────
with t2:
    h2("Tres preguntas")
    st.markdown(
        '<div class="lim">'
        '<div><div class="t">¿Los estados con más tiendas venden más?</div><div class="d">Comparamos el orden por tiendas con el orden por ventas.</div></div>'
        '<div><div class="t">¿Cambian las ventas entre grupos de estados?</div><div class="d">Tres grupos de 16 estados: pocas, medias y muchas tiendas.</div></div>'
        '<div><div class="t">¿Pasa solo porque son estados más grandes?</div><div class="d">Repetimos todo quitando el efecto de la población.</div></div>'
        '</div>', unsafe_allow_html=True)

    h2("Pasos del trabajo", "Seguimos el método estándar CRISP-DM.")
    fases = pd.DataFrame([
        ("Entender el problema", "La pregunta y los objetivos."),
        ("Conocer los datos", "Fuentes, estructura y cobertura."),
        ("Preparar los datos", "Unir por estado, mover fechas, sumar población."),
        ("Analizar", "Pruebas estadísticas. No hay modelo de predicción."),
        ("Evaluar", "Tamaño de los efectos y pruebas de solidez."),
        ("Publicar", "Este sitio y el informe final.")], columns=["Paso", "Qué hicimos"])
    tabla_html(fases, primera=True)

    st.write("")
    with st.expander("Por qué usamos estas pruebas"):
        st.markdown(
            f"Las ventas y las tiendas no se reparten de forma pareja entre los estados: pocos concentran mucho "
            f"(los cinco con más ventas reúnen el {S['top5_pct']:.1f} % del total). Con datos así, las pruebas clásicas (Pearson, prueba t) "
            f"dependerían de muy pocos estados. Por eso usamos pruebas que comparan posiciones y no valores exactos: Spearman para la relación "
            f"y Kruskal-Wallis para comparar grupos. No exigen una línea recta ni una distribución normal. "
            f"(La prueba de normalidad de Shapiro-Wilk confirma que no la hay: W = {S['shapiro_v']:.2f} en ventas y {S['shapiro_t']:.2f} en tiendas.)\n\n"
            "Para quitar el efecto de la población, calculamos el Spearman parcial: de cada variable se descuenta la parte que explica la población "
            "y se comparan los restos. También medimos la relación por habitante, con tiendas por 100 mil habitantes frente a ventas por habitante.")

# ───────────────────────── glosario ─────────────────────────
CLAVE = [
    ("Correlación (ρ de Spearman)", "Un número de −1 a 1 que dice si dos cosas suben juntas. 1: siempre. 0: no hay relación. −1: una sube y la otra baja."),
    ("Sin el efecto de la población", "La misma relación, comparando como si todos los estados tuvieran los mismos habitantes. Se llama Spearman parcial."),
    ("Valor p", "Qué tan probable es ver un resultado así si en realidad no hubiera relación. Menos de 0.05: poco probable que sea casualidad."),
    ("Margen de error (IC 95 %)", "El rango donde estaría el resultado real. Cuanto más angosto, más confiable."),
    ("Presencia de tiendas", "Grupos de estados por número de tiendas: baja (6 a 46), media (47 a 114) y alta (115 a 508). Cada uno tiene 16 estados."),
    ("Estado típico (mediana)", "El valor del medio al ordenar los estados. No lo mueven los casos extremos, a diferencia del promedio."),
]
MAS = [
    ("Tamaño del efecto (V de Cramér, η²)", "Qué tan grande es una diferencia. Puede ser clara y a la vez muy pequeña."),
    ("Kruskal-Wallis, Mann-Whitney y Bonferroni", "Pruebas para comparar grupos. Kruskal-Wallis compara tres o más, Mann-Whitney compara dos y Bonferroni ajusta por hacer varias comparaciones."),
    ("Chi-cuadrado (χ²)", "Prueba si dos clasificaciones están asociadas, como grupo de presencia y categoría de producto."),
    ("Escala de 10 en 10", "En algunos gráficos cada marca vale diez veces la anterior, para que Texas y los estados pequeños quepan juntos."),
    ("Correlación no es causa", "Que dos cosas vayan juntas no prueba que una provoque la otra. Aquí, la población mueve a ambas."),
    ("Ventas por tienda", "Ventas del estado divididas entre su número de tiendas."),
    ("Tiendas por 100 mil habitantes", "Tiendas divididas entre habitantes (Censo 2020), por 100,000. Permite comparar estados de distinto tamaño."),
    ("Número de ventas", "Cada línea del archivo de ventas: un producto dentro de un pedido. Hay 8,399 en 5,496 pedidos."),
    ("Fechas simuladas", "Movimos las fechas de las ventas diez años: 2012-2015 aparece como 2022-2025."),
    ("Región", "Las cuatro regiones del archivo de ventas: Centro, Este, Sur y Oeste. No coinciden con las del Censo."),
    ("Nombres del archivo original", "Muebles (Furniture), Suministros de oficina (Office Supplies), Tecnología (Technology). Consumidor (Consumer), Corporativo (Corporate), "
                                     "Oficina en casa (Home Office), Pequeña empresa (Small Business)."),
]


def norm(x):
    return "".join(c for c in unicodedata.normalize("NFD", x.lower()) if unicodedata.category(c) != "Mn")


def glosario(items):
    st.markdown('<dl class="gl">' + "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in items) + "</dl>", unsafe_allow_html=True)


with t3:
    q = st.text_input("Buscar un término", placeholder="Busca un término: valor p, mediana, correlación…", icon=":material/search:", label_visibility="collapsed", key="glo_q")
    if q and q.strip():
        hits = [(a, b) for a, b in CLAVE + MAS if norm(q.strip()) in norm(a + " " + b)]
        if hits:
            glosario(hits)
        else:
            st.info("No hay términos con esa palabra. Prueba con otra.")
    else:
        glosario(CLAVE)
        with st.expander(f"Ver los otros {len(MAS)} términos"):
            glosario(MAS)

# ───────────────────────── límites y fuentes ─────────────────────────
with t4:
    h2("Límites del análisis")
    st.markdown(
        '<div class="lim">'
        '<div><div class="t">Fechas simuladas</div><div class="d">Los años no son reales. Las pruebas no usan la fecha.</div></div>'
        '<div><div class="t">Origen de las ventas</div><div class="d">No consta que sean de Walmart. No valen para sus tiendas ni clientes.</div></div>'
        '<div><div class="t">Fuentes de épocas distintas</div><div class="d">Tiendas de 2018 y ventas de 2022-2025 (simuladas). Suponemos que la red no cambió mucho.</div></div>'
        '<div><div class="t">Pocos estados</div><div class="d">48 estados, 16 por grupo: cuesta ver diferencias moderadas. DC, Hawái, Alaska y Puerto Rico no tienen ventas.</div></div>'
        '<div><div class="t">Ventas según el archivo</div><div class="d">Dependen de cuántas ventas trae el archivo, no de lo vendido de verdad.</div></div>'
        '<div><div class="t">Relación no es causa</div><div class="d">No estimamos qué pasaría al abrir una tienda. La pestaña «Dónde abrir una tienda» solo prioriza estados para estudiar.</div></div>'
        '</div>', unsafe_allow_html=True)
    st.write("")
    with st.expander("Fuentes y bibliografía"):
        st.markdown(
            '<div class="prose">'
            'U.S. Census Bureau. (2021). <i>2020 Census apportionment results</i> [Table 2. Resident population for the 50 states, the District of Columbia, and Puerto Rico: 2020 Census]. '
            '<a href="https://www.census.gov/data/tables/2020/dec/2020-apportionment-data.html" target="_blank">census.gov</a><br><br>'
            'Spearman, C. (1904). The proof and measurement of association between two things. <i>The American Journal of Psychology, 15</i>(1), 72-101. '
            '<a href="https://doi.org/10.2307/1412159" target="_blank">doi.org/10.2307/1412159</a><br><br>'
            'Kruskal, W. H., y Wallis, W. A. (1952). Use of ranks in one-criterion variance analysis. <i>Journal of the American Statistical Association, 47</i>(260), 583-621.<br><br>'
            'Contornos de los estados: archivo GeoJSON público y simplificado.'
            '</div>', unsafe_allow_html=True)
