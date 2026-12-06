"""Tablero (prototipo) – presencia de tiendas Walmart y ventas por estado, EE. UU.
Ejecutar:  streamlit run app.py
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from scipy import stats

st.set_page_config(page_title="Tiendas Walmart y ventas por estado", page_icon="🛒",
                   layout="wide", initial_sidebar_state="collapsed")
D = Path(__file__).parent / "data"

# ───────────────────────── paleta (tomada de la imagen; categóricos validados en modo oscuro) ─────────────────────────
BG, CARD, BORDER = "#0B1A1D", "#11272C", "#1F3C42"
TEXT, MUTED, GRID = "#ECE6DF", "#9FB0A8", "#1E383E"
ACCENT = "#DB9F75"                                  # durazno de la paleta: acentos, selección, hover
NODATA = "#2B4A51"
GRUPOS = ["Baja presencia", "Media presencia", "Alta presencia"]
GCOL = {"Baja presencia": "#8F5A3A", "Media presencia": "#C98457", "Alta presencia": "#F0BE95"}   # ordinal, un solo matiz
CAT = ["#E07B3C", "#2FA89E", "#7B6FD0", "#8FA832"]  # categórica (orden fijo)
SEQ = [[0, "#7A4E36"], [0.25, "#9A603F"], [0.5, "#BC7A4E"], [0.75, "#DB9A6C"], [1, "#F3CDA9"]]   # magnitud (mapa)
FONT = "Inter, 'Source Sans 3', 'Source Sans Pro', system-ui, sans-serif"
METRICAS = {"Ventas": ("ventas", "$"), "Ganancia": ("ganancia", "$"), "Ventas por tienda": ("ventas_por_tienda", "$"),
            "Registros": ("registros", ""), "Tiendas": ("n_tiendas", "")}
TIPOS = ["Supercenter", "Neighborhood Market", "Store", "Pharmacy", "Pickup Point", "Gas Station"]

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
html, body, [class*="css"], .stApp {{ font-family: {FONT}; }}
.stApp {{ background: {BG}; }}
#MainMenu, footer, header[data-testid="stHeader"] {{ visibility: hidden; height: 0; }}
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"] {{ display: none; }}
.block-container {{ max-width: 1560px; padding: 1.4rem 2rem 2rem; }}
h1, h2, h3 {{ letter-spacing: -0.01em; }}
div[data-testid="stVerticalBlockBorderWrapper"] {{ background: {CARD}; border: 1px solid {BORDER}; border-radius: 16px; }}
.hero-t {{ font-size: 1.85rem; font-weight: 700; color: {TEXT}; line-height: 1.15; margin: 0 }}
.hero-s {{ color: {MUTED}; font-size: .95rem; margin: .25rem 0 .6rem }}
.badge {{ display:inline-block; padding: 3px 10px; margin: 0 6px 4px 0; border-radius: 999px; font-size: .74rem; font-weight: 600;
          border: 1px solid {BORDER}; color: {ACCENT}; background: rgba(219,159,117,.08); }}
.badge.mut {{ color: {MUTED}; background: transparent; }}
.chip {{ display:inline-block; padding: 2px 10px; margin: 0 6px 4px 0; border-radius: 999px; font-size: .78rem; color: {TEXT}; background: {CARD}; border: 1px solid {BORDER}; }}
.chips-l {{ color: {MUTED}; font-size: .78rem; margin-right: 8px; }}
.kpi {{ background: {CARD}; border: 1px solid {BORDER}; border-radius: 16px; padding: 14px 16px 12px; height: 118px; position: relative; overflow: hidden; }}
.kpi .l {{ color: {MUTED}; font-size: .76rem; font-weight: 500; letter-spacing: .02em; }}
.kpi .v {{ color: {TEXT}; font-size: 1.75rem; font-weight: 700; line-height: 1.15; margin-top: 2px; }}
.kpi .v small {{ font-size: .9rem; font-weight: 500; color: {MUTED}; margin-left: 3px; }}
.kpi .s {{ color: {MUTED}; font-size: .72rem; margin-top: 4px; }}
.kpi svg {{ position:absolute; right:14px; top:14px; }}
.kpi.hl {{ border-color: {ACCENT}; background: linear-gradient(135deg, rgba(219,159,117,.14), {CARD} 60%); }}
.kpi.hl .pair {{ display:flex; gap: 18px; align-items: flex-end; margin-top: 2px; }}
.kpi.hl .pair .v {{ font-size: 1.55rem; }}
.kpi.hl .neg {{ color: #5FC9BE; }}
.sec {{ color: {TEXT}; font-weight: 600; font-size: 1.02rem; margin: 0 0 2px; }}
.sec-s {{ color: {MUTED}; font-size: .8rem; margin: 0 0 6px; }}
.detail-h {{ font-size: 1.35rem; font-weight: 700; color: {TEXT}; }}
.dk {{ background: {BG}; border: 1px solid {BORDER}; border-radius: 12px; padding: 10px 12px; }}
.dk .l {{ color: {MUTED}; font-size: .72rem; }} .dk .v {{ color: {TEXT}; font-size: 1.15rem; font-weight: 650; }} .dk .s {{ color: {MUTED}; font-size: .7rem; }}
.foot {{ color: {MUTED}; font-size: .74rem; margin-top: 14px; border-top: 1px solid {BORDER}; padding-top: 10px; }}
button[kind="secondary"], button[kind="tertiary"] {{ border-radius: 999px !important; }}
div[data-testid="stPopover"] > div > button {{ border-radius: 999px; border: 1px solid {BORDER}; background: {CARD}; }}
div[data-testid="stTabs"] button[role="tab"] {{ font-weight: 600; }}
button[data-variant="pills"] {{ border: 1px solid {BORDER}; background: transparent; color: {MUTED}; border-radius: 999px; }}
button[data-variant="pills"][aria-pressed="true"] {{ background: rgba(219,159,117,.20); border-color: {ACCENT}; color: {TEXT}; font-weight: 600; }}
button[data-variant="segmented_control"][aria-checked="true"] {{ background: rgba(219,159,117,.20); border-color: {ACCENT}; color: {ACCENT}; }}
</style>
""", unsafe_allow_html=True)


# ───────────────────────── datos ─────────────────────────
@st.cache_data
def cargar():
    est = pd.read_csv(D / "estados.csv")
    cubo = pd.read_csv(D / "cubo.csv")
    geo = json.loads((D / "us_states.geojson").read_text(encoding="utf-8"))

    def rd(c):
        return [rd(x) for x in c] if isinstance(c[0], list) else [round(c[0], 2), round(c[1], 2)]
    for f in geo["features"]:
        f["geometry"]["coordinates"] = rd(f["geometry"]["coordinates"])
    return est, cubo, geo


est, cubo, GEO = cargar()
REGIONES = sorted(r for r in est.region.unique() if r != "Sin ventas")
ANIOS = sorted(int(a) for a in cubo.anio.unique())
CATS = sorted(cubo.product_category.unique())
SEGS = sorted(cubo.customer_segment.unique())
FILTROS = {"f_reg": REGIONES, "f_gru": GRUPOS, "f_anio": ANIOS, "f_cat": CATS, "f_seg": SEGS}
st.session_state.setdefault("map_ver", 0)
st.session_state.setdefault("sel_state", "—")
st.session_state.setdefault("map_last", None)


def usd(v, d=0):
    return f"${v:,.{d}f}"


def pfmt(p):
    return "p < 0.001" if p < 0.001 else f"p = {p:.3f}"


def partial_spearman(x, y, z):
    rx, ry, rz = (stats.rankdata(a) for a in (x, y, z))
    res = lambda a: a - np.polyval(np.polyfit(rz, a, 1), rz)
    r = np.corrcoef(res(rx), res(ry))[0, 1]
    df = len(x) - 3
    t = r * np.sqrt(df / (1 - r ** 2))
    return r, 2 * stats.t.sf(abs(t), df)


def reset_filters():
    for k, v in FILTROS.items():
        st.session_state[k] = list(v)


def clear_sel():
    st.session_state.sel_state = "—"
    st.session_state.map_ver += 1


def lay(fig, h=360, legend=True, ml=8, mr=8, mt=30, mb=8):
    fig.update_layout(
        template=None, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", height=h,
        font=dict(family=FONT, color=MUTED, size=12), margin=dict(l=ml, r=mr, t=mt, b=mb),
        hoverlabel=dict(bgcolor=BG, bordercolor=ACCENT, font=dict(family=FONT, color=TEXT, size=12)),
        showlegend=legend, legend=dict(orientation="h", y=1.02, yanchor="bottom", x=0, font=dict(color=MUTED, size=11), bgcolor="rgba(0,0,0,0)", traceorder="normal"))
    fig.update_xaxes(gridcolor=GRID, zeroline=False, linecolor=GRID, tickfont=dict(color=MUTED), title_font=dict(color=MUTED), automargin=True)
    fig.update_yaxes(gridcolor=GRID, zeroline=False, linecolor=GRID, tickfont=dict(color=MUTED), title_font=dict(color=MUTED), automargin=True)
    return fig


CFG = {"displayModeBar": False}


def head(t, s=""):
    st.markdown(f'<div class="sec">{t}</div>' + (f'<div class="sec-s">{s}</div>' if s else ""), unsafe_allow_html=True)


CFG_MAP = {"displayModeBar": False, "scrollZoom": False}
if st.get_option("server.enableStaticServing"):      # contornos del mapa servidos desde ./static (funciona sin internet)
    CFG_MAP["topojsonURL"] = "/app/static/"          # si no está activo, Plotly los baja de su CDN (requiere internet)


def logticks(ser, prefix=""):
    lo, hi = np.floor(np.log10(ser.min())), np.ceil(np.log10(ser.max()))
    vals = [m * 10 ** k for k in np.arange(lo, hi + 1) for m in (1, 3)]
    vals = [v for v in vals if ser.min() / 1.6 <= v <= ser.max() * 1.6]
    fmt = lambda v: prefix + (f"{v / 1e6:g}M" if v >= 1e6 else f"{v / 1e3:g}k" if v >= 1e3 else f"{v:g}")
    return dict(type="log", tickmode="array", tickvals=vals, ticktext=[fmt(v) for v in vals], minor=dict(showgrid=False))


def pick(opts, key, default):
    """Devuelve la opción elegida (o la por defecto si se deselecciona)."""
    v = st.session_state.get(key)
    return v if v else default


# ───────────────────────── encabezado ─────────────────────────
c1, c2 = st.columns([5, 1.5])
with c1:
    st.markdown('<div class="hero-t">Tiendas Walmart y ventas por estado</div>'
                '<div class="hero-s">Estados Unidos · proyecto integrador de Big Data y Ciencia de Datos · prototipo (MVP)</div>'
                '<span class="badge">MVP</span><span class="badge">Fechas de venta simuladas · 2022-2025</span>'
                '<span class="badge mut">Origen de las ventas no acreditado</span><span class="badge mut">Tiendas: listado de nov. 2018</span>',
                unsafe_allow_html=True)
with c2:
    with st.popover("ℹ️ Cómo leer este tablero", width="stretch"):
        st.markdown(
            "**Las fechas son simuladas.** Las ventas originales son de 2012-2015 y se desplazaron +10 años.  \n"
            "**El archivo de ventas es de terceros** y no está acreditado como información de Walmart.  \n"
            "**Las tiendas** son del listado de noviembre de 2018.  \n"
            "**Asociación no es causalidad.** Los resultados describen este conjunto de datos, no a Walmart.  \n"
            "**Unidad: estado.** No se puede bajar a ciudades ni tiendas.")

# ───────────────────────── barra de filtros (una sola fila sobre el contenido) ─────────────────────────
def lbl(name, key, total):
    n = len(st.session_state.get(key) or total)
    return f"{name} · todas" if n == len(total) else f"{name} · {n}/{len(total)}"


fb = st.columns([1, 1, 1, 1, 1, 1, 1.4])
with fb[0]:
    with st.popover(lbl("Región", "f_reg", REGIONES), width="stretch"):
        st.pills("Región", REGIONES, selection_mode="multi", default=REGIONES, key="f_reg", label_visibility="collapsed")
with fb[1]:
    with st.popover(lbl("Presencia", "f_gru", GRUPOS), width="stretch"):
        st.pills("Nivel de presencia", GRUPOS, selection_mode="multi", default=GRUPOS, key="f_gru", label_visibility="collapsed")
with fb[2]:
    with st.popover(lbl("Año", "f_anio", ANIOS), width="stretch"):
        st.caption("Años simulados (+10 sobre 2012-2015)")
        st.pills("Año", ANIOS, selection_mode="multi", default=ANIOS, key="f_anio", label_visibility="collapsed")
with fb[3]:
    with st.popover(lbl("Categoría", "f_cat", CATS), width="stretch"):
        st.pills("Categoría de producto", CATS, selection_mode="multi", default=CATS, key="f_cat", label_visibility="collapsed")
with fb[4]:
    with st.popover(lbl("Segmento", "f_seg", SEGS), width="stretch"):
        st.pills("Segmento de cliente", SEGS, selection_mode="multi", default=SEGS, key="f_seg", label_visibility="collapsed")
with fb[5]:
    st.button("↺ Restablecer", on_click=reset_filters, width="stretch")

f_reg = st.session_state.f_reg or REGIONES
f_gru = st.session_state.f_gru or GRUPOS
f_anio = st.session_state.f_anio or ANIOS
f_cat = st.session_state.f_cat or CATS
f_seg = st.session_state.f_seg or SEGS

# ───────────────────────── datos filtrados ─────────────────────────
c = cubo[cubo.anio.isin(f_anio) & cubo.product_category.isin(f_cat) & cubo.customer_segment.isin(f_seg)]
agg = c.groupby("state_abbr").agg(ventas=("ventas", "sum"), ganancia=("ganancia", "sum"), registros=("registros", "sum")).reset_index()
df = est.merge(agg, on="state_abbr", how="left").fillna({"ventas": 0, "ganancia": 0, "registros": 0})
todo = len(f_reg) == len(REGIONES) and len(f_gru) == len(GRUPOS)
sin = df.grupo == "Sin ventas"
df["en_filtro"] = np.where(sin, todo, df.region.isin(f_reg) & df.grupo.isin(f_gru))
df["ventas_por_tienda"] = df.ventas / df.n_tiendas
df["tiendas_x100k"] = df.n_tiendas / df.poblacion_2020 * 1e5
df["ventas_x_hab"] = df.ventas / df.poblacion_2020
act = df[df.en_filtro & (df.registros > 0)].copy()
n = len(act)
det = df.set_index("state_abbr")

chips = [f"{len(f_reg)} región(es)", f"{len(f_gru)} nivel(es)", f"{len(f_anio)} año(s)", f"{len(f_cat)} categoría(s)", f"{len(f_seg)} segmento(s)"]
st.markdown('<span class="chips-l">Filtros activos</span>' + "".join(f'<span class="chip">{x}</span>' for x in chips)
            + f'<span class="chip" style="border-color:{ACCENT};color:{ACCENT}">→ {n} estados con ventas</span>', unsafe_allow_html=True)
if n < 10:
    st.info(f"Con estos filtros quedan solo {n} estados: las correlaciones son poco confiables.")

# ───────────────────────── indicadores ─────────────────────────
tot_v, tot_g = act.ventas.sum(), act.ganancia.sum()
tiendas_f = int(df[df.en_filtro].n_tiendas.sum())
anual = c.merge(df[["state_abbr", "en_filtro"]], on="state_abbr")
anual = anual[anual.en_filtro].groupby("anio").ventas.sum().reindex(ANIOS).fillna(0)


def spark(vals, labels):
    m = max(vals) or 1
    bars = "".join(f'<rect x="{i * 17}" y="{26 - 26 * v / m:.1f}" width="12" height="{26 * v / m:.1f}" rx="2" fill="{ACCENT}" opacity="{0.45 + 0.55 * (v / m):.2f}"/>'
                   for i, v in enumerate(vals))
    return f'<svg width="{len(vals) * 17}" height="30" viewBox="0 0 {len(vals) * 17} 30"><title>Ventas por año: {labels}</title>{bars}</svg>'


def kpi(l, v, s="", extra="", cls=""):
    return f'<div class="kpi {cls}"><div class="l">{l}</div><div class="v">{v}</div><div class="s">{s}</div>{extra}</div>'


if n >= 5:
    rho, p_rho = stats.spearmanr(act.n_tiendas, act.ventas)
    rp, p_rp = partial_spearman(act.n_tiendas, act.ventas, act.poblacion_2020)
else:
    rho = rp = p_rho = p_rp = float("nan")

k = st.columns([1, 1, 1, 1, 1, 1, 1.9])
k[0].markdown(kpi("Estados con ventas", f"{n}<small>de 52</small>", "jurisdicciones con tienda"), unsafe_allow_html=True)
k[1].markdown(kpi("Tiendas", f"{tiendas_f:,}", "listado de nov. 2018"), unsafe_allow_html=True)
k[2].markdown(kpi("Registros de venta", f"{int(act.registros.sum()):,}", "líneas del archivo"), unsafe_allow_html=True)
k[3].markdown(kpi("Ventas", f"${tot_v / 1e6:,.2f}<small>M</small>", "USD, fechas simuladas",
                  spark(list(anual.values), ", ".join(f"{a}: ${v / 1e6:.2f} M" for a, v in anual.items()))), unsafe_allow_html=True)
k[4].markdown(kpi("Ganancia", f"${tot_g / 1e6:,.2f}<small>M</small>", f"margen {tot_g / tot_v * 100:.1f} %" if tot_v else ""), unsafe_allow_html=True)
k[5].markdown(kpi("Ventas por tienda", f"${tot_v / act.n_tiendas.sum():,.0f}" if n else "–", "estados con ventas"), unsafe_allow_html=True)
if n >= 5:
    hl = (f'<div class="l">Asociación tiendas–ventas (Spearman)</div><div class="pair">'
          f'<div><div class="v">ρ {rho:.2f}</div><div class="s">bruto</div></div>'
          f'<div style="color:{MUTED};padding-bottom:6px">→</div>'
          f'<div><div class="v neg">ρ {rp:.2f}</div><div class="s">controlando población</div></div></div>')
    k[6].markdown(f'<div class="kpi hl">{hl}</div>', unsafe_allow_html=True)
else:
    k[6].markdown(kpi("Asociación tiendas–ventas", "–", "faltan estados", cls="hl"), unsafe_allow_html=True)

st.write("")

# ───────────────────────── mapa + ranking ─────────────────────────
colm, colr = st.columns([1.55, 1])
with colm:
    with st.container(border=True):
        h1, h2 = st.columns([0.8, 2])
        h1.markdown('<div class="sec">Mapa por estado</div><div class="sec-s">Haz clic en un estado para ver su detalle</div>', unsafe_allow_html=True)
        with h2:
            mname = pick(None, "met", "Ventas")
            st.segmented_control("Métrica", list(METRICAS), default="Ventas", key="met", label_visibility="collapsed")
            st.segmented_control("Colorear por", ["Magnitud", "Nivel de presencia"], default="Magnitud", key="modo", label_visibility="collapsed")
        mname = pick(None, "met", "Ventas")
        modo = pick(None, "modo", "Magnitud")
        col, pre = METRICAS[mname]

        pas = df[df.en_filtro].copy()
        pas["visible"] = pas.registros > 0
        ex = df[~df.state_abbr.isin(pas[pas.visible].state_abbr)]

        def cd(d):
            return np.stack([d.state_name, d.grupo, d.n_tiendas, d.ventas, d.ventas_por_tienda], axis=1)

        HT = ("<b>%{customdata[0]}</b><br>%{customdata[1]}<br>Tiendas: %{customdata[2]:,}"
              "<br>Ventas: $%{customdata[3]:,.0f}<br>Ventas por tienda: $%{customdata[4]:,.0f}<extra></extra>")
        fig = go.Figure()
        ex_no = ex[ex.state_abbr != "PR"]
        fig.add_trace(go.Choropleth(geojson=GEO, featureidkey="id", locations=ex_no.state_abbr, z=[0] * len(ex_no),
                                    colorscale=[[0, NODATA], [1, NODATA]], showscale=False, marker_line_color=BG, marker_line_width=0.8,
                                    customdata=np.stack([ex_no.state_name, ex_no.grupo, ex_no.n_tiendas], axis=1),
                                    hovertemplate="<b>%{customdata[0]}</b><br>Sin ventas con estos filtros<br>Tiendas: %{customdata[2]:,}<extra></extra>",
                                    name="Sin ventas / fuera del filtro", showlegend=(modo == "Nivel de presencia")))
        v = pas[pas.visible]
        if modo == "Magnitud":
            fig.add_trace(go.Choropleth(geojson=GEO, featureidkey="id", locations=v.state_abbr, z=v[col], colorscale=SEQ,
                                        marker_line_color=BG, marker_line_width=0.8, customdata=cd(v), hovertemplate=HT,
                                        colorbar=dict(orientation="h", thickness=8, len=0.5, x=0.5, y=-0.02, yanchor="top",
                                                      tickprefix=pre, tickformat="~s", tickfont=dict(color=MUTED, size=11),
                                                      title=dict(text=mname, side="top", font=dict(color=MUTED, size=11)), outlinewidth=0),
                                        showlegend=False))
        else:
            for g in GRUPOS:
                vg = v[v.grupo == g]
                if len(vg):
                    fig.add_trace(go.Choropleth(geojson=GEO, featureidkey="id", locations=vg.state_abbr, z=[1] * len(vg),
                                                colorscale=[[0, GCOL[g]], [1, GCOL[g]]], showscale=False, marker_line_color=BG,
                                                marker_line_width=0.8, customdata=cd(vg), hovertemplate=HT, name=g, showlegend=True))
        sel = st.session_state.sel_state
        selab = df[df.state_name == sel].state_abbr.tolist() if sel != "—" else []
        if selab and selab[0] != "PR":
            fig.add_trace(go.Choropleth(geojson=GEO, featureidkey="id", locations=selab, z=[1],
                                        colorscale=[[0, "rgba(0,0,0,0)"], [1, "rgba(0,0,0,0)"]], showscale=False,
                                        marker_line_color=TEXT, marker_line_width=2.6, hoverinfo="skip", showlegend=False))
        fig.update_geos(scope="usa", projection_type="albers usa", showlakes=False, showland=False, showcoastlines=False,
                        showframe=False, bgcolor="rgba(0,0,0,0)")
        lay(fig, h=500, mt=0, mb=0)
        fig.update_layout(legend=dict(orientation="h", y=0.02, x=0, font=dict(color=MUTED, size=11)))
        evt = st.plotly_chart(fig, theme=None, key=f"mapa_{st.session_state.map_ver}", on_select="rerun",
                              selection_mode="points", config=CFG_MAP, width="stretch")
        pts = (evt.selection.points if evt and evt.selection else []) or []
        loc = pts[0].get("location") if pts else None
        if loc and loc != st.session_state.map_last:
            st.session_state.map_last = loc
            st.session_state.sel_state = det.loc[loc, "state_name"] if loc in det.index else "—"
            st.rerun()
        st.caption("Gris oscuro: sin ventas con los filtros actuales. Puerto Rico (18 tiendas, sin ventas) no se dibuja en el mapa; está en el ranking y la tabla.")

with colr:
    with st.container(border=True):
        st.markdown(f'<div class="sec">Los 10 mayores · {mname.lower()}</div><div class="sec-s">Color = nivel de presencia de tiendas</div>', unsafe_allow_html=True)
        top = act.sort_values(col, ascending=False).head(10).iloc[::-1]
        fr = go.Figure()
        for g in GRUPOS:
            t = top[top.grupo == g]
            if len(t):
                fr.add_trace(go.Bar(x=t[col], y=t.state_name, orientation="h", name=g, marker=dict(color=GCOL[g], cornerradius=4,
                                    line=dict(color=[TEXT if s == st.session_state.sel_state else CARD for s in t.state_name],
                                              width=[2 if s == st.session_state.sel_state else 2 for s in t.state_name])),
                                    text=[f"{pre}{x:,.0f}" for x in t[col]], textposition="outside", cliponaxis=False,
                                    textfont=dict(color=TEXT, size=11),
                                    customdata=np.stack([t.n_tiendas, t.ventas, t.ventas_por_tienda], axis=1),
                                    hovertemplate="<b>%{y}</b><br>" + mname + ": " + pre + "%{x:,.0f}<br>Tiendas: %{customdata[0]:,}<extra>" + g + "</extra>"))
        lay(fr, h=545, mt=4, mr=60, mb=34)
        fr.update_layout(barmode="stack", legend=dict(orientation="h", y=-0.01, yanchor="top", x=0))
        fr.update_yaxes(categoryorder="array", categoryarray=list(top.state_name), gridcolor="rgba(0,0,0,0)", tickfont=dict(color=TEXT, size=12))
        fr.update_xaxes(showgrid=True, showticklabels=False, zeroline=False)
        st.plotly_chart(fr, theme=None, key="rank", config=CFG, width="stretch")

# ───────────────────────── detalle del estado ─────────────────────────
with st.container(border=True):
    d1, d2, d3 = st.columns([2.2, 1.2, 0.9])
    nombres = ["—"] + sorted(df.state_name)
    d3.selectbox("Estado", nombres, key="sel_state", label_visibility="collapsed")
    sel = st.session_state.sel_state
    if sel == "—":
        d1.markdown('<div class="sec">Detalle por estado</div><div class="sec-s">Haz clic en un estado del mapa o elígelo en la lista.</div>', unsafe_allow_html=True)
    else:
        r = df[df.state_name == sel].iloc[0]
        rk_v = int((act.ventas > r.ventas).sum() + 1) if r.registros > 0 and r.state_abbr in set(act.state_abbr) else None
        rk_t = int((df.n_tiendas > r.n_tiendas).sum() + 1)
        d1.markdown(f'<span class="detail-h">{sel}</span> <span class="badge" style="margin-left:8px">{r.grupo}</span>'
                    f'<span class="badge mut">Región {r.region}</span>', unsafe_allow_html=True)
        d2.button("✕ Quitar selección", on_click=clear_sel)
        cc = st.columns(6)
        vals = [("Tiendas", f"{int(r.n_tiendas):,}", f"puesto {rk_t} de 52"), ("Población 2020", f"{r.poblacion_2020 / 1e6:,.2f} M", f"{r.tiendas_x100k:.2f} tiendas por 100 mil hab."),
                ("Ventas", usd(r.ventas), f"puesto {rk_v} de {n}" if rk_v else "sin ventas con estos filtros"),
                ("Ventas por tienda", usd(r.ventas_por_tienda) if r.registros > 0 else "–", "ventas / tiendas"),
                ("Registros", f"{int(r.registros):,}", "líneas de venta"), ("Ganancia", usd(r.ganancia), "USD")]
        for cx, (l, vv, ss) in zip(cc, vals):
            cx.markdown(f'<div class="dk"><div class="l">{l}</div><div class="v">{vv}</div><div class="s">{ss}</div></div>', unsafe_allow_html=True)
        g1, g2, g3 = st.columns(3)
        tp = [(t, int(r[t])) for t in TIPOS if r[t] > 0]
        ft = go.Figure(go.Bar(x=[x[1] for x in tp][::-1], y=[x[0] for x in tp][::-1], orientation="h",
                              marker=dict(color=CAT[1], cornerradius=4), text=[x[1] for x in tp][::-1], textposition="outside",
                              textfont=dict(color=TEXT, size=11), cliponaxis=False, hovertemplate="%{y}: %{x:,}<extra></extra>"))
        lay(ft, h=210, legend=False, mt=4, mr=30); ft.update_yaxes(tickfont=dict(color=TEXT, size=11), gridcolor="rgba(0,0,0,0)")
        ft.update_xaxes(showticklabels=False)
        with g1:
            head("Tipos de tienda")
        g1.plotly_chart(ft, theme=None, key="det_t", config=CFG, width="stretch")
        cs = c[c.state_abbr == r.state_abbr]
        if len(cs):
            fs = go.Figure()
            for i, (dim, nm) in enumerate((("product_category", "Categoría"), ("customer_segment", "Segmento"))):
                gg = cs.groupby(dim).ventas.sum(); gg = gg / gg.sum() * 100
                for j, (kname, vv) in enumerate(gg.items()):
                    corto = kname.replace("Office Supplies", "Oficina").replace("Furniture", "Muebles").replace("Technology", "Tecnología")\
                                 .replace("Small Business", "Peq. empresa").replace("Home Office", "Home Off.").replace("Corporate", "Corporat.")
                    fs.add_trace(go.Bar(x=[vv], y=[nm], orientation="h", name=kname, marker=dict(color=CAT[j % 4], line=dict(color=CARD, width=2)),
                                        text=[f"{corto}<br>{vv:.0f}%" if vv >= 14 else (f"{vv:.0f}%" if vv >= 7 else "")], textposition="inside", insidetextanchor="middle",
                                        textfont=dict(color="#0B1A1D", size=10),
                                        hovertemplate=f"<b>{kname}</b>: {vv:.1f}%<extra></extra>", showlegend=False))
            lay(fs, h=210, legend=False, mt=4); fs.update_layout(barmode="stack")
            fs.update_xaxes(range=[0, 100], showticklabels=False); fs.update_yaxes(tickfont=dict(color=TEXT, size=11))
            with g2:
                head("Participación del monto en el estado", "Pasa el cursor por cada tramo para ver su nombre")
            g2.plotly_chart(fs, theme=None, key="det_s", config=CFG, width="stretch")
            ya = cs.groupby("anio").ventas.sum().reindex(ANIOS).fillna(0)
            fa = go.Figure(go.Bar(x=[str(a) for a in ya.index], y=ya.values, marker=dict(color=ACCENT, cornerradius=4),
                                  hovertemplate="%{x}: $%{y:,.0f}<extra></extra>"))
            lay(fa, h=210, legend=False, mt=4); fa.update_yaxes(tickprefix="$", tickformat="~s")
            with g3:
                head("Ventas por año (simulado)")
            g3.plotly_chart(fa, theme=None, key="det_a", config=CFG, width="stretch")
        else:
            g2.info("Este estado no tiene registros de venta con los filtros actuales.")

st.write("")
tab1, tab2, tab3, tab4, tab5 = st.tabs(["Asociación", "Categoría y segmento", "Evolución anual", "Tabla", "Notas metodológicas"])

# ───────────────────────── asociación ─────────────────────────
with tab1:
    if n < 5:
        st.info("Hay muy pocos estados con estos filtros para calcular asociaciones.")
    else:
        rpt, p_pt = stats.spearmanr(act.poblacion_2020, act.n_tiendas)
        rpv, p_pv = stats.spearmanr(act.poblacion_2020, act.ventas)
        rpc, p_pc = stats.spearmanr(act.tiendas_x100k, act.ventas_x_hab)

        def scatter(xc, yc, xt, yt, title, rtxt, lab_by):
            f = go.Figure()
            for g in GRUPOS:
                a = act[act.grupo == g]
                if len(a):
                    f.add_trace(go.Scatter(x=a[xc], y=a[yc], mode="markers", name=g, customdata=np.stack([a.state_name, a.n_tiendas, a.ventas, a.poblacion_2020], axis=1),
                                           marker=dict(size=11, color=GCOL[g], line=dict(color=CARD, width=1.6)),
                                           hovertemplate="<b>%{customdata[0]}</b><br>Tiendas: %{customdata[1]:,}<br>Ventas: $%{customdata[2]:,.0f}<br>Población: %{customdata[3]:,}<extra>" + g + "</extra>"))
            lx, ly = np.log10(act[xc]), np.log10(act[yc])
            m, b0 = np.polyfit(lx, ly, 1)
            xs = np.linspace(lx.min(), lx.max(), 20)
            f.add_trace(go.Scatter(x=10 ** xs, y=10 ** (m * xs + b0), mode="lines", line=dict(color=MUTED, width=1.5, dash="dash"), hoverinfo="skip", showlegend=False))
            tp = act.sort_values(lab_by, ascending=False).head(5)
            f.add_trace(go.Scatter(x=tp[xc], y=tp[yc], mode="text", text=tp.state_abbr, textposition="top center", textfont=dict(color=TEXT, size=11), hoverinfo="skip", showlegend=False))
            lay(f, h=400, mt=30); f.update_xaxes(title=xt, **logticks(act[xc])); f.update_yaxes(title=yt, **logticks(act[yc], "$" if yc == "ventas" else ""))
            f.update_layout(annotations=[dict(x=0.02, y=0.96, xref="paper", yref="paper", xanchor="left", yanchor="top", text=rtxt, showarrow=False, align="left",
                                              font=dict(color=ACCENT, size=13), bgcolor=BG, bordercolor=BORDER, borderpad=6)])
            return f
        a1, a2 = st.columns(2)
        with a1:
            with st.container(border=True):
                head("Más tiendas, más ventas", "Cada punto es un estado; ambos ejes en escala logarítmica")
                st.plotly_chart(scatter("n_tiendas", "ventas", "Tiendas", "Ventas (USD)", "",
                                        f"ρ = {rho:.2f} · {pfmt(p_rho)}", "ventas"), theme=None, key="sc1", config=CFG, width="stretch")
        with a2:
            with st.container(border=True):
                head("Los estados grandes tienen más tiendas", "La población se asocia con las tiendas y con las ventas")
                st.plotly_chart(scatter("poblacion_2020", "n_tiendas", "Población 2020", "Tiendas", "",
                                        f"ρ = {rpt:.2f} · {pfmt(p_pt)}", "poblacion_2020"), theme=None, key="sc2", config=CFG, width="stretch")
        b1, b2 = st.columns([1.15, 1])
        with b1:
            with st.container(border=True):
                lab = ["Tiendas–ventas<br>(bruto)", "Tiendas–ventas<br>(controlando población)", "Tiendas por 100 mil hab.–<br>ventas por habitante"]
                vals = [rho, rp, rpc]
                cols_ = [CAT[0], CAT[1], CAT[1]]
                fb_ = go.Figure()
                for nm_, cc_, idx in (("Sin control de tamaño", CAT[0], [0]), ("Controlando el tamaño del estado", CAT[1], [1, 2])):
                    fb_.add_trace(go.Bar(y=[lab[i] for i in idx], x=[vals[i] for i in idx], orientation="h", name=nm_, marker=dict(color=cc_, cornerradius=4),
                                         text=[f"ρ {vals[i]:.2f}" for i in idx], textposition="outside", cliponaxis=False, textfont=dict(color=TEXT, size=12),
                                         hovertemplate="%{y}: ρ = %{x:.3f}<extra></extra>"))
                lay(fb_, h=300, mt=30, mr=50, ml=8); fb_.update_xaxes(range=[-1, 1], title="Correlación de Spearman (ρ)", zeroline=True, zerolinecolor=MUTED)
                fb_.update_yaxes(autorange="reversed", tickfont=dict(color=TEXT, size=11), gridcolor="rgba(0,0,0,0)")
                fb_.update_layout(barmode="overlay")
                head("Lo que desaparece al controlar la población", "Correlación de Spearman entre tiendas y ventas")
                st.plotly_chart(fb_, theme=None, key="bars_rho", config=CFG, width="stretch")
        with b2:
            with st.container(border=True):
                st.markdown('<div class="sec">Cómo leerlo</div>', unsafe_allow_html=True)
                if abs(rp) < 0.3:
                    lectura = (f"Entre estos **{n} estados**, más tiendas se asocia con más ventas (ρ = {rho:.2f}). Pero la población se asocia con ambas "
                               f"(ρ = {rpt:.2f} con tiendas y {rpv:.2f} con ventas). Al descontarla, la asociación queda en **ρ = {rp:.2f}** ({pfmt(p_rp)}) y en la "
                               f"relación per cápita en ρ = {rpc:.2f}. **Lo que se ve es el tamaño de los estados, no un efecto de las tiendas.**")
                else:
                    lectura = (f"Entre estos **{n} estados**, más tiendas se asocia con más ventas (ρ = {rho:.2f}), y la asociación se mantiene en parte al descontar la "
                               f"población (ρ = {rp:.2f}, {pfmt(p_rp)}). Con pocos estados filtrados conviene leerlo con cautela.")
                st.markdown(lectura)
                st.caption(f"Spearman parcial con {n - 3} grados de libertad. Asociación, no causalidad. Los datos son de un archivo de terceros con fechas simuladas.")

# ───────────────────────── categoría y segmento ─────────────────────────
with tab2:
    sub = c.merge(df[["state_abbr", "grupo", "en_filtro"]], on="state_abbr")
    sub = sub[sub.en_filtro & sub.grupo.isin(GRUPOS)]
    if sub.empty:
        st.info("No hay datos con estos filtros.")
    else:
        medida = st.segmented_control("Medir por", ["Monto de ventas", "Número de registros"], default="Monto de ventas", key="medida") or "Monto de ventas"
        vcol = "ventas" if medida == "Monto de ventas" else "registros"
        t1, t2 = st.columns(2)
        for colw, dim, titulo, opts in ((t1, "product_category", "Categoría de producto", CATS), (t2, "customer_segment", "Segmento de cliente", SEGS)):
            g = sub.groupby(["grupo", dim])[vcol].sum().reset_index()
            g["pct"] = g[vcol] / g.groupby("grupo")[vcol].transform("sum") * 100
            f = go.Figure()
            for j, o in enumerate(opts):
                gg = g[g[dim] == o].set_index("grupo").reindex(GRUPOS).fillna(0)
                f.add_trace(go.Bar(y=GRUPOS, x=gg.pct, orientation="h", name=o, marker=dict(color=CAT[j], line=dict(color=CARD, width=2.5)),
                                   text=[f"{x:.0f}%" if x >= 7 else "" for x in gg.pct], textposition="inside", insidetextanchor="middle",
                                   textfont=dict(color="#0B1A1D", size=12),
                                   hovertemplate="<b>" + o + "</b><br>%{y}: %{x:.1f}%<extra></extra>"))
            lay(f, h=330, mt=30); f.update_layout(barmode="stack")
            f.update_xaxes(range=[0, 100], ticksuffix="%", gridcolor="rgba(0,0,0,0)"); f.update_yaxes(autorange="reversed", tickfont=dict(color=TEXT, size=12), gridcolor="rgba(0,0,0,0)")
            with colw:
                with st.container(border=True):
                    head(f"{titulo} por nivel de presencia", "Porcentaje dentro de cada nivel")
                    st.plotly_chart(f, theme=None, key=f"cs_{dim}", config=CFG, width="stretch")
        st.caption("Porcentaje dentro de cada nivel de presencia. Describen el archivo de ventas, no a los clientes de Walmart.")

# ───────────────────────── evolución anual ─────────────────────────
with tab3:
    sub = c.merge(df[["state_abbr", "grupo", "en_filtro"]], on="state_abbr")
    sub = sub[sub.en_filtro & sub.grupo.isin(GRUPOS)]
    if sub.empty:
        st.info("No hay datos con estos filtros.")
    else:
        g = sub.groupby(["anio", "grupo"]).ventas.sum().reset_index()
        e1, e2 = st.columns([1.4, 1])
        with e1:
            with st.container(border=True):
                f = go.Figure()
                for gname in GRUPOS:
                    a = g[g.grupo == gname].set_index("anio").reindex(ANIOS).ventas.fillna(0)
                    f.add_trace(go.Scatter(x=[str(x) for x in ANIOS], y=a.values, mode="lines+markers", name=gname, line=dict(color=GCOL[gname], width=2.5),
                                           marker=dict(size=9, color=GCOL[gname], line=dict(color=CARD, width=2)),
                                           hovertemplate="%{x}: $%{y:,.0f}<extra>" + gname + "</extra>"))
                lay(f, h=370, mt=30); f.update_yaxes(tickprefix="$", tickformat="~s", rangemode="tozero"); f.update_xaxes(type="category")
                f.update_layout(hovermode="x unified")
                head("Ventas por año y nivel de presencia", "Años simulados (+10 sobre 2012-2015)")
                st.plotly_chart(f, theme=None, key="ev1", config=CFG, width="stretch")
        with e2:
            with st.container(border=True):
                tt = g.groupby("anio").ventas.sum().reindex(ANIOS).fillna(0)
                f2 = go.Figure(go.Bar(x=[str(x) for x in ANIOS], y=tt.values, marker=dict(color=ACCENT, cornerradius=5), text=[f"${v / 1e6:.2f} M" for v in tt.values],
                                      textposition="outside", textfont=dict(color=TEXT, size=12), cliponaxis=False, hovertemplate="%{x}: $%{y:,.0f}<extra></extra>"))
                lay(f2, h=370, legend=False, mt=30); f2.update_yaxes(tickprefix="$", tickformat="~s", rangemode="tozero")
                head("Ventas totales por año", "Con los filtros actuales")
                st.plotly_chart(f2, theme=None, key="ev2", config=CFG, width="stretch")
        st.caption("Los años son el desplazamiento +10 sobre 2012-2015: describen el archivo, no ventas reales de 2022-2025.")

# ───────────────────────── tabla ─────────────────────────
with tab4:
    t = df[df.en_filtro].sort_values("ventas", ascending=False)[["state_name", "state_abbr", "region", "grupo", "n_tiendas", "poblacion_2020", "registros", "ventas", "ganancia", "ventas_por_tienda"]]
    t.columns = ["Estado", "Sigla", "Región", "Nivel de presencia", "Tiendas", "Población 2020", "Registros", "Ventas (USD)", "Ganancia (USD)", "Ventas por tienda (USD)"]
    st.dataframe(t, width="stretch", hide_index=True, height=520, column_config={
        "Tiendas": st.column_config.NumberColumn(format="localized"), "Población 2020": st.column_config.NumberColumn(format="localized"),
        "Registros": st.column_config.NumberColumn(format="localized"),
        "Ventas (USD)": st.column_config.ProgressColumn(format="dollar", min_value=0, max_value=float(max(t["Ventas (USD)"].max(), 1))),
        "Ganancia (USD)": st.column_config.NumberColumn(format="dollar"), "Ventas por tienda (USD)": st.column_config.NumberColumn(format="dollar")})
    st.download_button("⬇ Descargar tabla (CSV)", t.to_csv(index=False).encode("utf-8"), "estados_filtrados.csv", "text/csv")

# ───────────────────────── notas ─────────────────────────
with tab5:
    st.markdown("""
**Qué es esto.** Prototipo (MVP) del producto del proyecto integrador. Reproduce los resultados del informe y agrega el Spearman parcial junto al bruto.

**Datos.** Listado de 4,654 tiendas (noviembre de 2018) · archivo de ventas minoristas de terceros (8,399 registros) · población del Censo 2020.
Unidad de análisis: estado (52 jurisdicciones con tienda; 48 con ventas; Distrito de Columbia, Hawái, Alaska y Puerto Rico no tienen ventas en el archivo).

**Cómo se calcula.** *Spearman*: asociación por rangos entre cantidad de tiendas y ventas por estado. *Spearman parcial*: la misma asociación después de quitar la parte explicada por la población.
*Niveles de presencia*: terciles de la cantidad de tiendas (16 estados con ventas en cada nivel, con los filtros por defecto).

**Límites.** Fechas de venta simuladas (+10 años sobre 2012-2015) · origen del archivo de ventas no acreditado · solo 48 estados · asociación, no causalidad ·
el estado es una unidad gruesa (no se puede bajar a ciudades o tiendas).

**Con todos los filtros por defecto deben verse:** 48 estados con ventas, 4,654 tiendas, 8,399 registros, USD 14.92 M en ventas y ρ = 0.73 (bruto) frente a ρ = −0.09 (parcial).

**Fuentes.** Contornos de estados: archivo GeoJSON público y simplificado (proyectos folium y PublicaMundi); forma de Alaska y Hawái según la proyección Albers USA de Plotly. Población: U.S. Census Bureau (2021), Censo 2020.
""")

st.markdown('<div class="foot">Proyecto integrador · Big Data y Ciencia de Datos · Vargas Lifonzo, J. L. y Puente Cabello, K. E. · Asesor: Raúl López Amesquita · '
            'Prototipo con datos del proyecto (ventas con fechas simuladas 2022-2025; tiendas de nov. 2018).</div>', unsafe_allow_html=True)
