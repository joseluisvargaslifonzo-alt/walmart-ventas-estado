"""Datos y método: de dónde salen las cifras, cómo se calculan y qué significan."""
import pandas as pd
import streamlit as st

from common import cargar, h2, resumen, tabla_estados, tabla_html

est, cubo = cargar()
S = resumen()
df = tabla_estados(est, cubo)

st.markdown('<div class="page-h sm">Datos y método</div>'
            '<div class="sub">De dónde salen las cifras, cómo se calculan y qué significa cada término. '
            'Todo lo que aparece en el tablero se puede rastrear hasta esta página.</div>', unsafe_allow_html=True)

t1, t2, t3, t4 = st.tabs(["Datos", "Método", "Glosario", "Límites y fuentes"])

# ───────────────────────── datos ─────────────────────────
with t1:
    h2("Tres fuentes, una fila por estado", "El análisis cruza el listado de tiendas, un archivo de ventas y la población del Censo 2020.")
    src = pd.DataFrame([
        ("Listado de tiendas Walmart", "Nombre y ubicación de cada tienda", f"{S['tiendas_total']:,} tiendas", "Noviembre de 2018 (según el nombre del archivo)", "Presencia de tiendas por estado"),
        ("Ventas minoristas de terceros", "Estado, categoría, segmento, monto y ganancia", f"{S['registros']:,} registros, 5,496 pedidos",
         "Originales 2012-2015; 2022-2025 tras un desplazamiento simulado", "Actividad de ventas por estado"),
        ("Censo 2020 (U.S. Census Bureau)", "Población residente", "52 jurisdicciones", "2020", "Control por tamaño del estado")],
        columns=["Fuente", "Contenido", "Tamaño", "Periodo", "Uso"])
    tabla_html(src, primera=True)
    st.markdown('<div class="note" style="margin-top:.8rem">El archivo de ventas no trae documentación que lo acredite como información de Walmart. '
                'Se usa como una muestra de actividad comercial y por eso los resultados describen este conjunto de datos, no a la empresa ni a sus clientes.</div>',
                unsafe_allow_html=True)
    h2("Qué se hizo con las fechas", "Es la decisión que más conviene entender.")
    st.markdown(
        '<div class="prose">Las fechas originales de las ventas van de 2012 a 2015, y el listado de tiendas es de 2018. Para que ambas fuentes cayeran en el periodo del proyecto, '
        'las fechas de orden y de envío se desplazaron <b>diez años</b> (2022 a 2025). El desplazamiento no cambia ningún monto, cantidad, estado ni código postal, '
        'y ninguna de las pruebas usa la fecha. Solo la lectura por año depende de ella, y por eso se presenta como descripción del archivo y no como evolución real de las ventas.</div>',
        unsafe_allow_html=True)
    h2("Conciliación", "Antes de analizar se comprobó que la preparación no perdiera ni cambiara nada.")
    conc = pd.DataFrame([("Tiendas", "4,654", f"{S['tiendas_total']:,} ({S['tiendas_48']:,} en estados con ventas)", "Ninguna tienda perdida"),
                         ("Registros de venta", "8,399", f"{S['registros']:,}", "0"),
                         ("Monto de ventas", "USD 14,915,600.82", f"USD {S['ventas']:,.2f}", "0"),
                         ("Jurisdicciones", "52 con tienda", "48 con ventas entran a las pruebas", "4 sin ventas, declaradas")],
                        columns=["Elemento", "Antes", "Después", "Diferencia"])
    tabla_html(conc, primera=True)

    h2("Base por estado", "Las 52 jurisdicciones con las cifras que usa el análisis. Las ventas son del archivo con fechas simuladas.")
    t = df.sort_values(["ventas", "n_tiendas"], ascending=False)[["state_name", "state_abbr", "region_es", "grupo", "n_tiendas", "poblacion_2020", "registros", "ventas",
                                                                  "ganancia", "ventas_por_tienda", "tiendas_x100k"]].copy()
    t["tiendas_x100k"] = t.tiendas_x100k.round(2)
    t.columns = ["Estado", "Sigla", "Región", "Nivel de presencia", "Tiendas", "Población 2020", "Registros", "Ventas (USD)", "Ganancia (USD)",
                 "Ventas por tienda (USD)", "Tiendas por 100 mil hab."]
    st.dataframe(t, width="stretch", hide_index=True, height=420, column_config={
        "Tiendas": st.column_config.NumberColumn(format="localized"), "Población 2020": st.column_config.NumberColumn(format="localized"),
        "Registros": st.column_config.NumberColumn(format="localized"),
        "Ventas (USD)": st.column_config.ProgressColumn(format="dollar", min_value=0, max_value=float(t["Ventas (USD)"].max())),
        "Ganancia (USD)": st.column_config.NumberColumn(format="dollar"), "Ventas por tienda (USD)": st.column_config.NumberColumn(format="dollar")})
    st.download_button("Descargar la base por estado (CSV)", t.to_csv(index=False).encode("utf-8"), "base_por_estado.csv", "text/csv", icon=":material/download:")

# ───────────────────────── método ─────────────────────────
with t2:
    h2("Una pregunta, dos hipótesis y un control", "El análisis sigue las seis fases de CRISP-DM, adaptadas a un estudio de asociación.")
    st.markdown(
        '<div class="lim">'
        '<div><div class="t">Hipótesis a</div><div class="d">¿Los estados con más tiendas tienen más ventas? Se mide con la correlación de Spearman entre el número de tiendas y las ventas de cada estado, con α = 0.05.</div></div>'
        '<div><div class="t">Hipótesis b</div><div class="d">¿Las ventas son distintas entre estados de presencia baja, media y alta? Se contrasta con Kruskal-Wallis y comparaciones por pares con corrección de Bonferroni.</div></div>'
        '<div><div class="t">Control por población</div><div class="d">¿La asociación sobrevive si se descuenta el tamaño del estado? Se calcula el Spearman parcial y la relación por habitante.</div></div>'
        '</div>', unsafe_allow_html=True)
    h2("Fases del trabajo")
    fases = pd.DataFrame([
        ("Comprensión del negocio", "Pregunta, objetivos con indicadores verificables, definiciones y criterios de éxito."),
        ("Comprensión de los datos", "Fuentes, estructura de cada archivo, cobertura por estado y exploración de las variables."),
        ("Preparación de los datos", "Cruce por estado, desplazamiento declarado de las fechas, población del Censo 2020 y conciliación con diferencia cero."),
        ("Modelado adaptado", "Spearman, Kruskal-Wallis con pares, Spearman parcial y chi-cuadrado. No hay modelo predictivo: es un estudio de asociación."),
        ("Evaluación", "Tamaños de efecto, intervalos de confianza y pruebas de robustez (Kendall, excluir un estado a la vez)."),
        ("Despliegue", "Este tablero publicado y el informe final.")], columns=["Fase", "Qué se hizo"])
    tabla_html(fases, primera=True)
    h2("Por qué estas pruebas")
    st.markdown(
        f'<div class="prose">Ni las ventas ni las tiendas por estado se parecen a una campana: Shapiro-Wilk da W = {S["shapiro_v"]:.2f} para las ventas y W = {S["shapiro_t"]:.2f} para las tiendas. '
        f'Pocos estados concentran mucho (los cinco con más ventas reúnen {S["top5_pct"]:.1f} % del monto), así que Pearson y la prueba t dependerían de muy pocos puntos. '
        'Spearman compara rangos y Kruskal-Wallis hace lo mismo con tres grupos, sin exigir una línea recta ni una distribución normal.<br><br>'
        'El Spearman parcial se calcula sobre los rangos: se quita de cada variable la parte que explica la población (una recta ajustada a los rangos) y se correlacionan los residuos. '
        'La prueba usa n − 3 grados de libertad. La relación por habitante se calcula aparte, como tiendas por 100 mil habitantes frente a ventas por habitante.</div>', unsafe_allow_html=True)

# ───────────────────────── glosario ─────────────────────────
with t3:
    GLOSARIO = [
        ('Nivel de presencia', 'Tercil de la cantidad de tiendas del estado: baja (6 a 46 tiendas), media (47 a 114) o alta (115 a 508). Cada nivel tiene 16 estados con ventas.'),
        ('ρ (rho) de Spearman', 'Mide qué tan parecido es el orden de los estados en dos listas, por ejemplo tiendas y ventas. Va de −1 a 1: 1 es el mismo orden, 0 es ninguna relación y −1 es el orden inverso.'),
        ('Spearman parcial', 'La misma correlación después de quitar la parte que explica una tercera variable, aquí la población. Responde si dos cosas siguen relacionadas a igual tamaño del estado.'),
        ('Valor p', 'Probabilidad de ver un resultado tan fuerte como el observado si en realidad no hubiera relación. Se considera significativo si es menor que 0.05. No mide qué tan grande ni qué tan importante es la relación.'),
        ('IC 95 %', 'Intervalo de confianza: rango de valores razonables para el verdadero ρ. Aquí se obtiene por remuestreo, con 5,000 réplicas y semilla 42.'),
        ('Kruskal-Wallis (H) y η²<sub>H</sub>', 'Prueba que compara tres o más grupos sin suponer distribución normal. H resume la diferencia entre los grupos y η²<sub>H</sub> es el tamaño del efecto, de 0 a 1.'),
        ('Mann-Whitney y Bonferroni', 'Mann-Whitney compara dos grupos. Bonferroni multiplica el valor p por el número de comparaciones para no declarar diferencias por azar.'),
        ('Chi-cuadrado y V de Cramér', 'Prueba si dos variables de categorías, como nivel de presencia y categoría de producto, están asociadas. V de Cramér es el tamaño del efecto: cerca de 0 es una asociación mínima.'),
        ('Ventas por tienda', 'Ventas totales del estado en el archivo divididas entre su número de tiendas.'),
        ('Tiendas por 100 mil habitantes', 'Número de tiendas del estado dividido entre su población del Censo 2020, multiplicado por 100,000. Permite comparar estados de distinto tamaño.'),
        ('Registro de venta', 'Una línea del archivo de ventas: un producto dentro de un pedido. Hay 8,399 registros en 5,496 pedidos.'),
        ('Fechas simuladas', 'Las fechas de orden y de envío se desplazaron +10 años respecto del archivo original (2012-2015 pasa a 2022-2025).'),
        ('Región', 'Las cuatro regiones del archivo de ventas: Centro, Este, Sur y Oeste (Central, East, South y West en el original). No coinciden con las regiones del Censo.'),
        ('Nombres del archivo original', 'Categorías: Muebles (Furniture), Suministros de oficina (Office Supplies), Tecnología (Technology). Segmentos: Consumidor (Consumer), Corporativo (Corporate), Oficina en casa (Home Office), Pequeña empresa (Small Business). Formatos de tienda: Supercenter, Neighborhood Market y Store se muestran con su nombre original.'),
    ]
    st.markdown('<dl class="gl">' + "".join(f"<div><dt>{t}</dt><dd>{d}</dd></div>" for t, d in GLOSARIO) + "</dl>", unsafe_allow_html=True)

# ───────────────────────── límites y fuentes ─────────────────────────
with t4:
    h2("Límites del análisis", "Lo que hay que tener presente al citar una cifra.")
    st.markdown(
        '<div class="lim">'
        '<div><div class="t">Fechas simuladas</div><div class="d">Los datos reales son de 2012 a 2015. Ninguna prueba depende de la fecha, pero la lectura por año no describe ventas reales de 2022 a 2025.</div></div>'
        '<div><div class="t">Origen del archivo de ventas</div><div class="d">No está acreditado como información de Walmart. Los resultados no se generalizan a las tiendas ni a sus clientes.</div></div>'
        '<div><div class="t">Periodos distintos entre fuentes</div><div class="d">Las tiendas son de noviembre de 2018 y las ventas, tras el ajuste, de 2022 a 2025. Se supone que la red de tiendas no cambió de forma drástica, pero no se pudo verificar.</div></div>'
        '<div><div class="t">Pocas unidades</div><div class="d">Son 48 estados, con 16 por nivel, así que las pruebas tienen poca potencia para detectar diferencias moderadas. DC, Hawái, Alaska y Puerto Rico no tienen ventas en el archivo.</div></div>'
        '<div><div class="t">Las ventas dependen de la muestra</div><div class="d">Las ventas por estado dependen de cuántos registros trae el archivo, no de las ventas reales de los estados.</div></div>'
        '<div><div class="t">Asociación, no causalidad</div><div class="d">El análisis no estima el efecto de abrir una tienda ni recomienda dónde abrirla.</div></div>'
        '</div>', unsafe_allow_html=True)
    h2("Fuentes")
    st.markdown(
        '<div class="prose">'
        'U.S. Census Bureau. (2021). <i>2020 Census apportionment results</i> [Table 2. Resident population for the 50 states, the District of Columbia, and Puerto Rico: 2020 Census]. '
        '<a href="https://www.census.gov/data/tables/2020/dec/2020-apportionment-data.html" target="_blank">census.gov</a><br><br>'
        'Spearman, C. (1904). The proof and measurement of association between two things. <i>The American Journal of Psychology, 15</i>(1), 72-101. '
        '<a href="https://doi.org/10.2307/1412159" target="_blank">doi.org/10.2307/1412159</a><br><br>'
        'Kruskal, W. H., y Wallis, W. A. (1952). Use of ranks in one-criterion variance analysis. <i>Journal of the American Statistical Association, 47</i>(260), 583-621.<br><br>'
        'Contornos de los estados: archivo GeoJSON público y simplificado; la forma de Alaska y Hawái sigue la proyección Albers USA de Plotly.'
        '</div>', unsafe_allow_html=True)
