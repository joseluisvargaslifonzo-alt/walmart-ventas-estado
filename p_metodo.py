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
    st.markdown('<div class="note" style="margin-top:.8rem">No consta que el archivo de ventas sea de Walmart. '
                'Por eso los resultados describen estos datos, no a la empresa ni a sus clientes.</div>', unsafe_allow_html=True)

    h2("Qué hicimos con las fechas")
    st.markdown(
        '<div class="prose">Las ventas originales son de 2012 a 2015 y el listado de tiendas es de 2018. Para que ambos cayeran en el periodo del proyecto, '
        'movimos las fechas de las ventas <b>diez años</b>, a 2022-2025. No cambia ningún monto ni ningún estado, y las pruebas no usan la fecha. '
        'Solo la lectura año por año depende de ella, y por eso la presentamos como una descripción del archivo.</div>', unsafe_allow_html=True)

    st.write("")
    with st.expander("Ver la comprobación de que no se perdió nada"):
        conc = pd.DataFrame([("Tiendas", "4,654", f"{S['tiendas_total']:,}", "0"),
                             ("Ventas registradas", "8,399", f"{S['registros']:,}", "0"),
                             ("Monto de ventas", "USD 14,915,600.82", f"USD {S['ventas']:,.2f}", "0"),
                             ("Estados y territorios", "52 con tienda", "48 con ventas entran al análisis", "4 sin ventas, declarados")],
                            columns=["Qué se contó", "Antes de preparar", "Después", "Diferencia"])
        tabla_html(conc, primera=True)
        st.caption(f"{S['tiendas_48']:,} de las {S['tiendas_total']:,} tiendas están en estados con ventas.")

    h2("Los datos por estado", "Descarga la tabla si quieres revisar las cifras. Las ventas tienen fechas simuladas.")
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
    h2("Tres preguntas", "Cada una se responde con un tipo de comparación distinto.")
    st.markdown(
        '<div class="lim">'
        '<div><div class="t">¿Los estados con más tiendas venden más?</div><div class="d">Comparamos el orden de los estados por número de tiendas con su orden por ventas.</div></div>'
        '<div><div class="t">¿Cambian las ventas entre estados con pocas, medias o muchas tiendas?</div><div class="d">Armamos tres grupos de 16 estados y comparamos sus ventas.</div></div>'
        '<div><div class="t">¿Pasa solo porque son estados más grandes?</div><div class="d">Repetimos la comparación quitando el efecto de la población y midiendo por habitante.</div></div>'
        '</div>', unsafe_allow_html=True)

    h2("Pasos del trabajo", "Seguimos las seis fases de un método estándar para proyectos de datos (CRISP-DM).")
    fases = pd.DataFrame([
        ("Entender el problema", "Definimos la pregunta, los objetivos y cómo saber si se cumplen."),
        ("Conocer los datos", "Revisamos las fuentes, su estructura y qué estados cubren."),
        ("Preparar los datos", "Unimos las fuentes por estado, movimos las fechas, sumamos la población y comprobamos que no se perdiera nada."),
        ("Analizar", "Aplicamos las pruebas estadísticas. No hay modelo para predecir: es un estudio de relación."),
        ("Evaluar", "Medimos qué tan grande es cada efecto y comprobamos que el resultado aguante otras formas de medir."),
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
GLOSARIO = [
    ("Correlación (ρ de Spearman)", "Un número de −1 a 1 que dice si dos cosas suben juntas. Con 1, cuando una sube la otra siempre sube. Con 0, no hay relación. "
                                    "Con −1, cuando una sube la otra baja. Aquí lo usamos para tiendas y ventas."),
    ("Sin el efecto de la población (Spearman parcial)", "La misma relación, pero comparando como si todos los estados tuvieran los mismos habitantes. "
                                                          "Sirve para ver si la población está detrás del resultado."),
    ("Valor p", "Responde a esto: si en realidad no hubiera relación, ¿qué tan probable sería ver un resultado como el nuestro? "
                "Un valor chico (menos de 0.05) dice que es poco probable que sea casualidad. No dice qué tan grande ni qué tan importante es la relación."),
    ("Margen de error (IC 95 %)", "Un rango de valores razonables para el resultado real. Cuanto más angosto, más confiable es la cifra. "
                                  "Lo calculamos repitiendo el análisis 5,000 veces con muestras al azar de los mismos estados."),
    ("Tamaño del efecto (V de Cramér, η²)", "Qué tan grande es una diferencia, más allá de si es clara. Una diferencia puede ser clara y, a la vez, muy pequeña."),
    ("Presencia de tiendas (baja, media, alta)", "Grupos de estados según su número de tiendas: baja (6 a 46), media (47 a 114) y alta (115 a 508). Cada grupo tiene 16 estados."),
    ("Kruskal-Wallis, Mann-Whitney y Bonferroni", "Pruebas para comparar grupos. Kruskal-Wallis dice si hay diferencias entre tres grupos o más. Mann-Whitney compara dos. "
                                                  "Bonferroni ajusta el resultado cuando se hacen varias comparaciones, para no ver diferencias donde no las hay."),
    ("Chi-cuadrado (χ²)", "Prueba si dos clasificaciones están asociadas, por ejemplo el grupo de presencia y la categoría de producto."),
    ("Mediana (estado típico)", "El valor del medio cuando se ordenan los estados. Casi no la afectan los casos extremos, a diferencia del promedio."),
    ("Escala de 10 en 10", "En algunos gráficos cada marca del eje vale diez veces la anterior. Así caben en el mismo gráfico Texas y los estados más pequeños."),
    ("Correlación no es causa", "Que dos cosas vayan juntas no prueba que una provoque la otra. Aquí, la población mueve tanto a las tiendas como a las ventas."),
    ("Ventas por tienda", "Ventas totales del estado en el archivo divididas entre su número de tiendas."),
    ("Tiendas por 100 mil habitantes", "Tiendas del estado divididas entre sus habitantes (Censo 2020) y multiplicadas por 100,000. Permite comparar estados de distinto tamaño."),
    ("Número de ventas", "Cada línea del archivo de ventas: un producto dentro de un pedido. Hay 8,399 en 5,496 pedidos."),
    ("Fechas simuladas", "Movimos las fechas de las ventas diez años: lo que era 2012-2015 aparece como 2022-2025."),
    ("Región", "Las cuatro regiones del archivo de ventas: Centro, Este, Sur y Oeste. No coinciden con las regiones del Censo."),
    ("Nombres del archivo original", "Categorías: Muebles (Furniture), Suministros de oficina (Office Supplies), Tecnología (Technology). "
                                     "Tipos de cliente: Consumidor (Consumer), Corporativo (Corporate), Oficina en casa (Home Office), Pequeña empresa (Small Business). "
                                     "Los formatos de tienda (Supercenter, Neighborhood Market, Store) se muestran con su nombre original."),
]


def norm(x):
    return "".join(c for c in unicodedata.normalize("NFD", x.lower()) if unicodedata.category(c) != "Mn")


with t3:
    q = st.text_input("Buscar un término", placeholder="Por ejemplo: valor p, mediana, correlación", icon=":material/search:", label_visibility="collapsed", key="glo_q")
    hits = [(a, b) for a, b in GLOSARIO if norm(q.strip()) in norm(a + " " + b)] if q and q.strip() else GLOSARIO
    if hits:
        st.markdown('<dl class="gl">' + "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in hits) + "</dl>", unsafe_allow_html=True)
    else:
        st.info("No hay términos con esa palabra. Prueba con otra o borra la búsqueda.")

# ───────────────────────── límites y fuentes ─────────────────────────
with t4:
    h2("Límites del análisis", "Conviene tenerlos presentes antes de citar una cifra.")
    st.markdown(
        '<div class="lim">'
        '<div><div class="t">Fechas simuladas</div><div class="d">Los datos reales son de 2012 a 2015. Las pruebas no usan la fecha, pero la lectura por año no describe ventas reales de 2022 a 2025.</div></div>'
        '<div><div class="t">Origen de las ventas</div><div class="d">No consta que el archivo sea de Walmart. Los resultados no valen para las tiendas ni para sus clientes.</div></div>'
        '<div><div class="t">Fuentes de épocas distintas</div><div class="d">Las tiendas son de 2018 y las ventas, tras mover las fechas, de 2022 a 2025. Suponemos que la red de tiendas no cambió mucho, pero no pudimos comprobarlo.</div></div>'
        '<div><div class="t">Pocos estados</div><div class="d">Son 48 estados, 16 por grupo, así que cuesta detectar diferencias moderadas. DC, Hawái, Alaska y Puerto Rico no tienen ventas.</div></div>'
        '<div><div class="t">Las ventas dependen del archivo</div><div class="d">Las ventas de cada estado dependen de cuántas ventas trae el archivo, no de lo que se vendió de verdad.</div></div>'
        '<div><div class="t">Relación no es causa</div><div class="d">No estimamos qué pasaría al abrir una tienda ni recomendamos dónde abrirla.</div></div>'
        '</div>', unsafe_allow_html=True)
    h2("Fuentes")
    st.markdown(
        '<div class="prose">'
        'U.S. Census Bureau. (2021). <i>2020 Census apportionment results</i> [Table 2. Resident population for the 50 states, the District of Columbia, and Puerto Rico: 2020 Census]. '
        '<a href="https://www.census.gov/data/tables/2020/dec/2020-apportionment-data.html" target="_blank">census.gov</a><br><br>'
        'Spearman, C. (1904). The proof and measurement of association between two things. <i>The American Journal of Psychology, 15</i>(1), 72-101. '
        '<a href="https://doi.org/10.2307/1412159" target="_blank">doi.org/10.2307/1412159</a><br><br>'
        'Kruskal, W. H., y Wallis, W. A. (1952). Use of ranks in one-criterion variance analysis. <i>Journal of the American Statistical Association, 47</i>(260), 583-621.<br><br>'
        'Contornos de los estados: archivo GeoJSON público y simplificado. Alaska y Hawái se dibujan en la posición de la proyección Albers USA de Plotly.'
        '</div>', unsafe_allow_html=True)
