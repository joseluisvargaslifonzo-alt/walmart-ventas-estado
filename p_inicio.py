"""Inicio: una pregunta, un mapa para tocar y tres gráficos que cuentan la respuesta."""
import streamlit as st

from common import (CAT, CFG, CFG_MAP, MUTED, TEXT, cargar, compacto, fig_dispersion, fig_mapa, fig_rho, h2, musd, pick, resumen,
                    tabla_estados, usd)

est, cubo = cargar()
S = resumen()
df = tabla_estados(est, cubo)
df["visible"] = df.registros > 0
con_ventas = df[df.registros > 0]
det = df.set_index("state_abbr")

st.session_state.setdefault("hero_ver", 0)
st.session_state.setdefault("hero_sel", None)
st.session_state.setdefault("hero_last", None)


def quitar():
    st.session_state.hero_sel = None
    st.session_state.hero_last = None
    st.session_state.hero_ver += 1


# ───────────────────────── portada ─────────────────────────
st.markdown(
    '<div class="page-h">¿Más tiendas Walmart significa más ventas?</div>'
    '<div class="lead">Sí, los estados con más tiendas venden más. Pero solo porque son más grandes.</div>'
    '<span class="badge">Fechas de venta simuladas</span><span class="badge mut">Origen de las ventas sin confirmar</span>',
    unsafe_allow_html=True)
st.write("")

# ───────────────────────── mapa para tocar ─────────────────────────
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
    fig = fig_mapa(d, col, nombre, fv, sel_abbr=st.session_state.hero_sel, h=430)
    evt = st.plotly_chart(fig, theme=None, key=f"hero_mapa_{st.session_state.hero_ver}", on_select="rerun", selection_mode="points",
                          config=CFG_MAP, width="stretch")
    pts = (evt.selection.points if evt and evt.selection else []) or []
    loc = pts[0].get("location") if pts else None
    if loc and loc != st.session_state.hero_last:
        st.session_state.hero_last = loc
        st.session_state.hero_sel = loc if loc in det.index else None
        st.rerun()
    if op == "Ventas":
        st.markdown('<div class="cap">Gris: sin ventas en los datos.</div>', unsafe_allow_html=True)


def lista(t, fmt):
    filas = "".join(f'<div style="display:flex;justify-content:space-between;border-top:1px solid #1F3C42;padding:6px 0;font-size:.92rem">'
                    f'<span style="color:{TEXT}">{r.state_name}</span><span style="color:{MUTED};font-variant-numeric:tabular-nums">{fmt(r)}</span></div>'
                    for r in t.itertuples())
    return f'<div style="margin-top:12px">{filas}<div style="border-top:1px solid #1F3C42"></div></div>'


with cr:
    sel = st.session_state.hero_sel
    if sel:
        r = det.loc[sel]
        rk = int((df.n_tiendas > r.n_tiendas).sum() + 1)
        ventas = usd(r.ventas) if r.registros > 0 else "Sin ventas en los datos"
        st.markdown(
            f'<div class="find-h" style="font-size:1.7rem">{r.state_name}</div><span class="badge">{r.grupo}</span>'
            f'<div class="fl">Tiendas</div><div class="fv">{int(r.n_tiendas):,}<small>puesto {rk} de {len(df)}</small></div>'
            f'<div class="fl">Habitantes (2020)</div><div class="fv">{r.poblacion_2020 / 1e6:,.1f} M<small>{r.tiendas_x100k:.2f} tiendas por 100 mil</small></div>'
            f'<div class="fl">Ventas</div><div class="fv">{ventas}</div>', unsafe_allow_html=True)
        st.write("")
        b1, b2 = st.columns(2)
        b1.button("Quitar", icon=":material/close:", on_click=quitar, width="stretch")
        if b2.button("Explorar", icon=":material/map:", width="stretch"):
            st.session_state.sel_state = r.state_name
            st.switch_page("p_explorar.py")
    else:
        st.markdown('<div style="color:#DB9F75;font-size:.85rem;font-weight:600;margin-bottom:6px">Toca un estado del mapa</div>', unsafe_allow_html=True)
        if op == "Tiendas":
            t = est.nlargest(5, "n_tiendas")
            titulo, frase, fmt = "Las que más tienen", "Los tres primeros son también los más poblados.", lambda r: f"{r.n_tiendas:,} tiendas"
        elif op == "Tiendas por habitante":
            t = df.nlargest(5, "tiendas_x100k")
            ca = df[df.state_abbr == "CA"].iloc[0]
            titulo = "Por habitante, otros ganan"
            frase = f"California baja al puesto {int((df.tiendas_x100k > ca.tiendas_x100k).sum() + 1)} de {len(df)}."
            fmt = lambda r: f"{r.tiendas_x100k:.2f} por 100 mil"
        else:
            t = con_ventas.nlargest(5, "ventas")
            titulo, frase, fmt = "Las que más venden", f'Cinco estados reúnen el {S["top5_pct"]:.0f} % de las ventas.', lambda r: musd(r.ventas)
        st.markdown(f'<div class="find-h" style="font-size:1.45rem">{titulo}</div><div class="find-t">{frase}</div>' + lista(t, fmt), unsafe_allow_html=True)

# ───────────────────────── la trampa en tres gráficos ─────────────────────────
h2("La trampa, en tres gráficos")
g1, g2, g3 = st.columns(3, gap="large")
with g1:
    st.markdown('<div class="story-h">Más tiendas, más ventas</div>', unsafe_allow_html=True)
    st.plotly_chart(fig_dispersion(con_ventas, "n_tiendas", "ventas", "Tiendas", "Ventas", rho=S["rho"], por_grupo=False, color=CAT[0], grande=True, h=280),
                    theme=None, key="story1", config=CFG, width="stretch")
with g2:
    st.markdown('<div class="story-h">Pero también, más habitantes</div>', unsafe_allow_html=True)
    st.plotly_chart(fig_dispersion(con_ventas, "poblacion_2020", "n_tiendas", "Habitantes", "Tiendas", por_grupo=False, color="#CFC3B5", h=280),
                    theme=None, key="story2", config=CFG, width="stretch")
with g3:
    st.markdown('<div class="story-h">Al igualar el tamaño, la relación desaparece</div>', unsafe_allow_html=True)
    st.plotly_chart(fig_rho(S, h=280, por_habitante=False), theme=None, key="story3", config=CFG, width="stretch")
st.markdown('<div class="cap">Cada punto es un estado.</div>', unsafe_allow_html=True)

# ───────────────────────── datos y límites ─────────────────────────
h2("Los datos")
st.markdown(
    '<div class="facts">'
    f'<div class="fact"><div class="v">{S["tiendas_total"]:,}</div><div class="l">tiendas</div></div>'
    f'<div class="fact"><div class="v">{S["n"]} de {S["jurisdicciones"]}</div><div class="l">estados con ventas</div></div>'
    f'<div class="fact"><div class="v">{S["registros"]:,}</div><div class="l">ventas registradas</div></div>'
    f'<div class="fact"><div class="v">{musd(S["ventas"])}</div><div class="l">en ventas</div></div>'
    '</div>', unsafe_allow_html=True)
st.write("")
with st.expander("Qué no podemos decir"):
    st.markdown(
        '<div class="lim">'
        '<div><div class="t">Las fechas son simuladas</div><div class="d">Movimos las ventas diez años. Los años no son reales.</div></div>'
        '<div><div class="t">El origen no está confirmado</div><div class="d">No consta que las ventas sean de Walmart.</div></div>'
        '<div><div class="t">Un estado no es una ciudad</div><div class="d">No sirve para hablar de ciudades ni de tiendas sueltas.</div></div>'
        '<div><div class="t">Relación no es causa</div><div class="d">Aquí, la población mueve a las dos cosas.</div></div>'
        '</div>', unsafe_allow_html=True)

# ───────────────────────── para seguir ─────────────────────────
h2("Ahora explora tú")
n1, n2, n3 = st.columns(3, gap="medium")
with n1:
    st.page_link("p_explorar.py", label="Explorar los estados", icon=":material/map:")
with n2:
    st.page_link("p_analisis.py", label="Ver el análisis", icon=":material/insights:")
with n3:
    st.page_link("p_metodo.py", label="Datos y método", icon=":material/menu_book:")
