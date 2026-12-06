"""Inicio: la pregunta, la respuesta y lo que hay que saber antes de explorar el sitio."""
import streamlit as st

from common import CFG, CFG_MAP, MUTED, TEXT, cargar, compacto, fig_mapa, fig_rho, fuerza, h2, musd, pick, resumen, sgn, tabla_estados

est, cubo = cargar()
S = resumen()
df = tabla_estados(est, cubo)
df["visible"] = df.registros > 0

# ───────────────────────── portada ─────────────────────────
st.markdown(
    '<div class="page-h">¿Más tiendas Walmart significa más ventas?</div>'
    '<div class="lead">En los datos, sí: los estados con más tiendas también venden más. '
    'Pero pasa porque son estados más grandes. Si comparamos estados del mismo tamaño, la relación desaparece.</div>'
    f'<div class="sub">Comparamos {S["jurisdicciones"]} estados y territorios de EE. UU. con tiendas Walmart. {S["n"]} de ellos tienen ventas en nuestros datos.</div>'
    '<span class="badge">Fechas de venta simuladas (2022-2025)</span>'
    '<span class="badge mut">Origen de las ventas no confirmado</span>'
    '<span class="badge mut">Tiendas: listado de noviembre de 2018</span>',
    unsafe_allow_html=True)
st.write("")

# ───────────────────────── mapa principal ─────────────────────────
OPC = {"Tiendas": ("n_tiendas", "Tiendas por estado", lambda v: f"{v:,.0f}"),
       "Tiendas por habitante": ("tiendas_x100k", "Tiendas por cada 100 mil habitantes", lambda v: f"{v:.2f}"),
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
    st.markdown('<div class="cap">Cinco colores, de menos a más, con la misma cantidad de estados en cada uno. '
                'Pasa el cursor por un estado para ver sus cifras. Gris: sin ventas en los datos.</div>', unsafe_allow_html=True)


def lista(t, fmt):
    filas = "".join(f'<div style="display:flex;justify-content:space-between;border-top:1px solid #1F3C42;padding:6px 0;font-size:.92rem">'
                    f'<span style="color:{TEXT}">{r.state_name}</span><span style="color:{MUTED};font-variant-numeric:tabular-nums">{fmt(r)}</span></div>'
                    for r in t.itertuples())
    return f'<div style="margin-top:12px">{filas}<div style="border-top:1px solid #1F3C42"></div></div>'


def tarjeta(titulo, texto, extra=""):
    return f'<div class="find-h" style="font-size:1.45rem">{titulo}</div><div class="find-t">{texto}</div>{extra}'


with cr:
    pop_top = set(est.nlargest(3, "poblacion_2020").state_name)
    if op == "Tiendas":
        t = est.nlargest(5, "n_tiendas")
        top3 = list(t.state_name[:3])
        st.markdown(tarjeta(
            "Más gente, más tiendas",
            f'{top3[0]}, {top3[1]} y {top3[2]} tienen más tiendas que ningún otro estado'
            + (" y son también los tres más poblados." if set(top3) == pop_top else "."),
            lista(t, lambda r: f"{r.n_tiendas:,} tiendas")), unsafe_allow_html=True)
    elif op == "Tiendas por habitante":
        t = df.nlargest(5, "tiendas_x100k")
        ca = df[df.state_abbr == "CA"].iloc[0]
        rk = int((df.tiendas_x100k > ca.tiendas_x100k).sum() + 1)
        st.markdown(tarjeta(
            "Por habitante, el mapa cambia",
            f'{t.state_name.iloc[0]}, {t.state_name.iloc[1]} y {t.state_name.iloc[2]} tienen más tiendas por persona. '
            f'California, con tantas tiendas, baja al puesto {rk} de {len(df)}.',
            lista(t, lambda r: f"{r.tiendas_x100k:.2f} por 100 mil")), unsafe_allow_html=True)
    else:
        t = df[df.visible].nlargest(5, "ventas")
        mx_pob = int(est.set_index("state_abbr").poblacion_2020.rank(ascending=False).loc[t.state_abbr].max())
        st.markdown(tarjeta(
            "Las ventas siguen el mismo patrón",
            f'Cinco estados reúnen el {S["top5_pct"]:.0f} % de las ventas, y los cinco están entre los {mx_pob} más poblados.',
            lista(t, lambda r: musd(r.ventas))), unsafe_allow_html=True)

# ───────────────────────── hallazgos ─────────────────────────
h2("Qué encontramos")
c1, c2 = st.columns([1, 1.05], gap="large")
with c1:
    st.markdown(
        '<div class="find"><div class="find-h">Los estados con más tiendas venden más</div>'
        f'<div class="find-t">La relación es {fuerza(S["rho"])}: <b>{S["rho"]:.2f}</b> en una escala de −1 a 1, donde 0 significa ninguna relación.</div></div>'
        '<div class="find"><div class="find-h">Pero también tienen más habitantes</div>'
        '<div class="find-t">Los estados más poblados tienen más tiendas y más ventas. El tamaño del estado explica las dos cosas.</div></div>'
        '<div class="find"><div class="find-h">Al igualar el tamaño, la relación desaparece</div>'
        f'<div class="find-t">Sin el efecto de la población, la relación baja a <b>{sgn(S["rp"])}</b>, casi cero. '
        'Tener más tiendas, por sí solo, no se asocia con vender más.</div></div>',
        unsafe_allow_html=True)
with c2:
    with st.container(border=True):
        st.markdown('<div class="sec">La relación desaparece al descontar la población</div>'
                    '<div class="sec-s">Fuerza de la relación entre tiendas y ventas</div>', unsafe_allow_html=True)
        st.plotly_chart(fig_rho(S, h=300), theme=None, key="inicio_rho", config=CFG, width="stretch")

# ───────────────────────── datos ─────────────────────────
h2("Los datos")
st.markdown(
    '<div class="facts">'
    f'<div class="fact"><div class="v">{S["tiendas_total"]:,}</div><div class="l">tiendas Walmart (listado de noviembre de 2018)</div></div>'
    f'<div class="fact"><div class="v">{S["n"]} de {S["jurisdicciones"]}</div><div class="l">estados con ventas en los datos</div></div>'
    f'<div class="fact"><div class="v">{S["registros"]:,}</div><div class="l">ventas registradas</div></div>'
    f'<div class="fact"><div class="v">{musd(S["ventas"])}</div><div class="l">en ventas, con fechas simuladas</div></div>'
    '</div>', unsafe_allow_html=True)

# ───────────────────────── límites ─────────────────────────
h2("Qué no podemos decir", "Conviene tenerlo presente antes de citar una cifra.")
st.markdown(
    '<div class="lim">'
    '<div><div class="t">Las fechas son simuladas</div><div class="d">Las ventas originales son de 2012 a 2015 y movimos las fechas diez años. Los años no son reales.</div></div>'
    '<div><div class="t">No sabemos de dónde vienen las ventas</div><div class="d">El archivo es de terceros y no consta que sea de Walmart. Los resultados describen estos datos, no a la empresa.</div></div>'
    '<div><div class="t">El estado es una unidad muy grande</div><div class="d">Con estos datos no se puede decir nada de ciudades ni de tiendas en particular.</div></div>'
    '<div><div class="t">Relación no es causa</div><div class="d">Que dos cosas vayan juntas no prueba que una provoque la otra. Aquí, la población mueve a las dos.</div></div>'
    '</div>', unsafe_allow_html=True)

# ───────────────────────── para seguir ─────────────────────────
h2("Para seguir")
n1, n2, n3 = st.columns(3, gap="medium")
with n1:
    st.page_link("p_explorar.py", label="Explorar los estados", icon=":material/map:")
    st.caption("Filtra y compara estados en el mapa.")
with n2:
    st.page_link("p_analisis.py", label="Ver el análisis", icon=":material/insights:")
    st.caption("Los gráficos y pruebas con más detalle.")
with n3:
    st.page_link("p_metodo.py", label="Datos y método", icon=":material/menu_book:")
    st.caption("De dónde salen los datos y qué significa cada término.")
