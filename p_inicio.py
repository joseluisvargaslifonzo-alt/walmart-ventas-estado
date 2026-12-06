"""Inicio: la pregunta, la respuesta y lo que hay que saber antes de usar el tablero."""
import streamlit as st

from common import CFG, CFG_MAP, MUTED, TEXT, cargar, compacto, fig_mapa, fig_rho, h2, musd, pick, resumen, sgn, tabla_estados

est, cubo = cargar()
S = resumen()
df = tabla_estados(est, cubo)
df["visible"] = df.registros > 0

# ───────────────────────── portada ─────────────────────────
st.markdown(
    '<div class="page-h">¿Más tiendas Walmart significa más ventas?</div>'
    f'<div class="lead">Entre los estados de EE. UU., sí: la correlación es <b>{S["rho"]:.2f}</b>. '
    f'Pero casi todo se explica por el tamaño del estado, y al descontar la población la relación desaparece (<b>ρ = {sgn(S["rp"])}</b>).</div>'
    f'<div class="sub">Análisis de {S["jurisdicciones"]} jurisdicciones con tienda Walmart, {S["n"]} de ellas con ventas registradas. '
    'Proyecto integrador de Big Data y Ciencia de Datos.</div>'
    '<span class="badge">Fechas de venta simuladas, 2022-2025</span>'
    '<span class="badge mut">Origen de las ventas no acreditado</span>'
    '<span class="badge mut">Tiendas: listado de noviembre de 2018</span>',
    unsafe_allow_html=True)
st.write("")

# ───────────────────────── mapa principal ─────────────────────────
OPC = {"Tiendas": ("n_tiendas", "Tiendas por estado", lambda v: f"{v:,.0f}"),
       "Tiendas por 100 mil habitantes": ("tiendas_x100k", "Tiendas por 100 mil hab.", lambda v: f"{v:.2f}"),
       "Ventas": ("ventas", "Ventas por estado (USD)", lambda v: compacto(v, "$"))}
st.markdown('<div class="sec-s" style="margin-bottom:2px">Colorear los estados según</div>', unsafe_allow_html=True)
st.pills("Mapa", list(OPC), default="Tiendas", key="hero_met", label_visibility="collapsed")
op = pick("hero_met", "Tiendas")
col, nombre, fv = OPC[op]
d = df.copy()
if op != "Ventas":
    d["visible"] = True

cm, cr = st.columns([1.9, 1], gap="large")
with cm:
    st.plotly_chart(fig_mapa(d, col, nombre, fv, h=430), theme=None, key="hero_mapa", config=CFG_MAP, width="stretch")
    st.markdown(f'<div class="cap"><b>{nombre}</b>, en cinco clases de igual tamaño, de menor a mayor. Pasa el cursor por un estado para ver sus cifras. '
                'Gris: sin ventas en el archivo. Puerto Rico (18 tiendas, sin ventas) no se dibuja.</div>', unsafe_allow_html=True)


def lista(t, fmt):
    filas = "".join(f'<div style="display:flex;justify-content:space-between;border-top:1px solid #1F3C42;padding:6px 0;font-size:.92rem">'
                    f'<span style="color:{TEXT}">{r.state_name}</span><span style="color:{MUTED};font-variant-numeric:tabular-nums">{fmt(r)}</span></div>'
                    for r in t.itertuples())
    return f'<div style="margin-top:12px">{filas}<div style="border-top:1px solid #1F3C42"></div></div>'


def tarjeta(titulo, texto, extra=""):
    return (f'<div class="find-h" style="font-size:1.45rem">{titulo}</div><div class="find-t">{texto}</div>{extra}')


with cr:
    pop_top = set(est.nlargest(3, "poblacion_2020").state_name)
    if op == "Tiendas":
        t = est.nlargest(5, "n_tiendas").merge(df[["state_abbr", "tiendas_x100k"]])
        top3 = list(t.state_name[:3])
        mismo = set(top3) == pop_top
        st.markdown(tarjeta(
            "Las tiendas se concentran donde hay más gente",
            f'{top3[0]}, {top3[1]} y {top3[2]} tienen más tiendas que ningún otro estado'
            + (" y son, también, los tres más poblados." if mismo else ".")
            + " Un mapa de cantidades casi siempre es un mapa de población.",
            lista(t, lambda r: f"{r.n_tiendas:,} tiendas")), unsafe_allow_html=True)
    elif op == "Tiendas por 100 mil habitantes":
        t = df.nlargest(5, "tiendas_x100k")
        ca = df[df.state_abbr == "CA"].iloc[0]
        rk = int((df.tiendas_x100k > ca.tiendas_x100k).sum() + 1)
        st.markdown(tarjeta(
            "Por habitante, el orden cambia",
            f'{t.state_name.iloc[0]}, {t.state_name.iloc[1]} y {t.state_name.iloc[2]} encabezan la lista. '
            f'California, con más tiendas que casi todos, queda en el puesto {rk} de {len(df)} ({ca.tiendas_x100k:.2f} por 100 mil habitantes).',
            lista(t, lambda r: f"{r.tiendas_x100k:.2f} por 100 mil")), unsafe_allow_html=True)
    else:
        t = df[df.visible].nlargest(5, "ventas")
        st.markdown(tarjeta(
            "Las ventas siguen el mismo patrón",
            f'Los cinco estados con más ventas reúnen {S["top5_pct"]:.1f} % del monto del archivo, y casi todos son estados grandes. '
            'Los estados sin color no tienen ventas en el archivo.',
            lista(t, lambda r: musd(r.ventas))), unsafe_allow_html=True)

# ───────────────────────── hallazgos ─────────────────────────
h2("Qué encontramos", "Tres resultados, en el orden en que conviene leerlos.")
c1, c2 = st.columns([1, 1.05], gap="large")
with c1:
    st.markdown(
        f'<div class="find"><div class="find-h">Hay una asociación: ρ = {S["rho"]:.2f}</div>'
        f'<div class="find-t">Los estados con más tiendas también tienen más ventas en el archivo. '
        f'ρ (rho) compara el orden de los {S["n"]} estados en dos listas: 1 es el mismo orden y 0, ninguna relación.</div></div>'
        f'<div class="find"><div class="find-h">Pero la población explica las dos cosas</div>'
        f'<div class="find-t">Los estados más poblados tienen más tiendas (ρ = {S["rho_pt"]:.2f}) y más ventas (ρ = {S["rho_pv"]:.2f}). '
        'Un estado grande tiene más tiendas y más ventas a la vez, sin que una cause la otra.</div></div>'
        f'<div class="find"><div class="find-h">Al descontar la población, no queda asociación</div>'
        f'<div class="find-t">El Spearman parcial es <b>ρ = {sgn(S["rp"], 3)}</b> ({"p = " + format(S["p_rp"], ".2f")}). Por habitante, la relación tampoco aparece '
        f'(ρ = {S["rho_pc"]:.2f}, p = {S["p_pc"]:.2f}). Con estos datos, a igual población, tener más tiendas no se asocia con vender más.</div></div>',
        unsafe_allow_html=True)
with c2:
    with st.container(border=True):
        st.markdown('<div class="sec">La asociación desaparece al descontar la población</div>'
                    '<div class="sec-s">Correlación de Spearman entre tiendas y ventas, 48 estados</div>', unsafe_allow_html=True)
        st.plotly_chart(fig_rho(S, h=300), theme=None, key="inicio_rho", config=CFG, width="stretch")

# ───────────────────────── datos ─────────────────────────
h2("Los datos detrás del análisis", "Se cruzaron dos fuentes por estado: el listado de tiendas y un archivo de ventas minoristas.")
st.markdown(
    '<div class="facts">'
    f'<div class="fact"><div class="v">{S["tiendas_total"]:,}</div><div class="l">tiendas Walmart en el listado de noviembre de 2018</div></div>'
    f'<div class="fact"><div class="v">{S["jurisdicciones"]} y {S["n"]}</div><div class="l">jurisdicciones con tienda y estados con ventas</div></div>'
    f'<div class="fact"><div class="v">{S["registros"]:,}</div><div class="l">registros de venta en el archivo</div></div>'
    f'<div class="fact"><div class="v">{musd(S["ventas"]).replace(" M", " M")}</div><div class="l">en ventas, con fechas simuladas de 2022 a 2025</div></div>'
    f'<div class="fact"><div class="v">{S["tiendas_48"] / S["tiendas_total"] * 100:.1f} %</div><div class="l">de las tiendas están en estados con ventas</div></div>'
    '</div>', unsafe_allow_html=True)

# ───────────────────────── límites ─────────────────────────
h2("Lo que este tablero no puede decir", "Léelos antes de citar una cifra.")
st.markdown(
    '<div class="lim">'
    '<div><div class="t">Las fechas de venta son simuladas</div><div class="d">Las ventas originales son de 2012 a 2015. Se desplazaron diez años para ubicarlas en 2022-2025. '
    'Los años describen el archivo, no ventas reales de esos años.</div></div>'
    '<div><div class="t">El origen de las ventas no está acreditado</div><div class="d">El archivo es de terceros y no consta que sea información de Walmart. '
    'Los resultados describen este conjunto de datos, no a la empresa.</div></div>'
    f'<div><div class="t">El estado es una unidad gruesa</div><div class="d">Con {S["n"]} estados no se puede decir nada de ciudades, códigos postales ni tiendas individuales.</div></div>'
    '<div><div class="t">Asociación no es causalidad</div><div class="d">Que dos cosas vayan juntas no prueba que una cause la otra. '
    'Aquí la población mueve a las dos.</div></div>'
    '</div>', unsafe_allow_html=True)

# ───────────────────────── para seguir ─────────────────────────
h2("Para seguir")
n1, n2, n3 = st.columns(3, gap="medium")
with n1:
    st.page_link("p_explorar.py", label="Explorar los estados", icon=":material/map:")
    st.caption("Filtra por región, año, categoría y segmento, y compara estados en el mapa.")
with n2:
    st.page_link("p_analisis.py", label="Ver el análisis completo", icon=":material/insights:")
    st.caption("Pruebas estadísticas, niveles de presencia y lectura por categoría y año.")
with n3:
    st.page_link("p_metodo.py", label="Datos y método", icon=":material/menu_book:")
    st.caption("De dónde salen los datos, cómo se calcula cada número y un glosario.")
