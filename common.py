"""Código compartido por todas las páginas: datos, estadísticos, paleta, estilos y gráficos."""
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from scipy import stats

D = Path(__file__).parent / "data"
REPO_URL = "https://github.com/joseluisvargaslifonzo-alt/walmart-ventas-estado"

# ───────────────────────── paleta (validada sobre fondo oscuro) ─────────────────────────
BG, CARD, BORDER = "#0B1A1D", "#11272C", "#1F3C42"
TEXT, MUTED, GRID = "#ECE6DF", "#9FB0A8", "#1E383E"
ACCENT = "#DB9F75"
NODATA = "#2B4A51"
GRUPOS = ["Baja presencia", "Media presencia", "Alta presencia"]
GCOL = {"Baja presencia": "#8F5A3A", "Media presencia": "#C98457", "Alta presencia": "#F0BE95"}   # ordinal, un solo matiz
CAT = ["#E07B3C", "#2FA89E", "#7B6FD0", "#8FA832"]                                                 # categórica, orden fijo
SEQ = [[0, "#7A4E36"], [0.25, "#9A603F"], [0.5, "#BC7A4E"], [0.75, "#DB9A6C"], [1, "#F3CDA9"]]     # magnitud (mapa)
SANS = "'Public Sans', system-ui, -apple-system, 'Segoe UI', sans-serif"
SERIF = "Newsreader, Georgia, 'Times New Roman', serif"

# nombres para mostrar (los datos conservan los nombres en inglés del archivo original)
CAT_ES = {"Furniture": "Muebles", "Office Supplies": "Suministros de oficina", "Technology": "Tecnología"}
SEG_ES = {"Consumer": "Consumidor", "Corporate": "Corporativo", "Home Office": "Oficina en casa", "Small Business": "Pequeña empresa"}
REG_ES = {"Central": "Centro", "East": "Este", "South": "Sur", "West": "Oeste"}
TIPOS = {"Supercenter": "Supercenter", "Neighborhood Market": "Neighborhood Market", "Store": "Store (tienda estándar)",
         "Pharmacy": "Farmacia", "Pickup Point": "Punto de recogida", "Gas Station": "Estación de servicio"}

CFG = {"displayModeBar": False}
CFG_MAP = {"displayModeBar": False, "scrollZoom": False}
if os.environ.get("MAPA_LOCAL") == "1":           # modo sin internet: contornos del mapa desde ./static
    CFG_MAP["topojsonURL"] = "app/static/"         # por defecto Plotly los baja de su CDN (necesita internet)


# ───────────────────────── estilos ─────────────────────────
def css():
    st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Newsreader:opsz,wght@6..72,400;6..72,500;6..72,600&family=Public+Sans:wght@400;500;600;700&display=swap');
html, body, [class*="css"], .stApp, button, input, textarea {{ font-family: {SANS}; }}
.stApp {{ background: {BG}; color: {TEXT}; }}
#MainMenu, footer {{ visibility: hidden; height: 0; }}
header[data-testid="stHeader"] {{ background: {BG}; border-bottom: 1px solid {BORDER}; }}
.block-container {{ max-width: 1240px; padding: 5.2rem 2rem 3rem; }}
h1, h2, h3, h4 {{ font-family: {SERIF}; letter-spacing: -0.005em; color: {TEXT}; }}
header[data-testid="stHeader"]::before {{ content: "Walmart por estado"; font-family: {SERIF}; font-size: 1.25rem; font-weight: 500; color: {TEXT};
    padding: 0 1.4rem 0 1.5rem; margin-right: .4rem; border-right: 1px solid {BORDER}; display: flex; align-items: center; white-space: nowrap; }}
a {{ color: {ACCENT}; }}
:focus-visible {{ outline: 2px solid {ACCENT}; outline-offset: 2px; }}

/* títulos de página y texto editorial (div, no p: Streamlit sobrescribe los estilos de p) */
.page-h {{ font-family: {SERIF}; font-weight: 500; font-size: 2.9rem; line-height: 1.08; letter-spacing: -0.015em; color: {TEXT}; max-width: 24em; margin: 0 0 .9rem; }}
.page-h.sm {{ font-size: 2.2rem; }}
.lead {{ font-family: {SERIF}; font-size: 1.5rem; line-height: 1.38; color: {TEXT}; max-width: 33em; margin: 0 0 .7rem; font-weight: 400; }}
.lead b {{ font-weight: 600; }}
.sub {{ color: {MUTED}; font-size: .95rem; line-height: 1.55; max-width: 46em; margin: 0 0 1.4rem; }}
.h2 {{ font-family: {SERIF}; font-weight: 500; font-size: 1.65rem; line-height: 1.2; color: {TEXT}; margin: 2.6rem 0 .35rem; }}
.h2-s {{ color: {MUTED}; font-size: .93rem; line-height: 1.5; max-width: 46em; margin: 0 0 1rem; }}
.prose {{ font-size: .98rem; line-height: 1.65; color: {TEXT}; max-width: 62ch; }}
.sec {{ color: {TEXT}; font-weight: 600; font-size: 1rem; line-height: 1.3; margin: 0 0 2px; }}
.sec-s {{ color: {MUTED}; font-size: .8rem; line-height: 1.4; margin: 0 0 6px; }}
.cap {{ color: {MUTED}; font-size: .86rem; line-height: 1.5; margin: .35rem 0 0; max-width: 60em; }}
.cap b {{ color: {TEXT}; font-weight: 600; }}

/* hallazgos: lista con filetes, sin tarjetas */
.find {{ border-top: 1px solid {BORDER}; padding: 14px 0 16px; }}
.find:last-child {{ border-bottom: 1px solid {BORDER}; }}
.find-h {{ font-family: {SERIF}; font-size: 1.28rem; line-height: 1.25; font-weight: 500; color: {TEXT}; margin-bottom: 5px; }}
.find-t {{ color: {MUTED}; font-size: .93rem; line-height: 1.6; max-width: 52ch; }}
.find-t b {{ color: {TEXT}; font-weight: 600; }}

/* datos en una fila, separados por filetes */
.facts {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); border-top: 1px solid {BORDER}; border-bottom: 1px solid {BORDER}; }}
.fact {{ padding: 16px 18px 16px 0; }}
.fact + .fact {{ border-left: 1px solid {BORDER}; padding-left: 18px; }}
.fact .v {{ font-family: {SERIF}; font-size: 1.9rem; font-weight: 500; line-height: 1.1; color: {TEXT}; font-variant-numeric: lining-nums tabular-nums; }}
.fact .l {{ color: {MUTED}; font-size: .83rem; line-height: 1.4; margin-top: 4px; }}

/* límites del tablero */
.fl {{ color: {MUTED}; font-size: .8rem; margin-top: 14px; }}
.fv {{ font-family: {SERIF}; font-size: 1.75rem; line-height: 1.15; color: {TEXT}; font-variant-numeric: lining-nums tabular-nums; }}
.fv small {{ font-family: {SANS}; font-size: .8rem; color: {MUTED}; margin-left: 8px; }}
.story-h {{ font-family: {SERIF}; font-size: 1.3rem; line-height: 1.25; font-weight: 500; color: {TEXT}; min-height: 3.3rem; margin-bottom: 4px; }}
.lim {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 0 36px; }}
.lim > div {{ border-top: 1px solid {BORDER}; padding: 14px 0 16px; }}
.lim .t {{ font-weight: 600; font-size: .95rem; color: {TEXT}; margin-bottom: 4px; }}
.lim .d {{ color: {MUTED}; font-size: .9rem; line-height: 1.55; }}

/* indicadores de la página Explorar */
.kpis {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 0 22px; margin: 6px 0 4px; }}
.kpi {{ border-top: 2px solid {BORDER}; padding: 10px 0 10px; min-width: 0; }}
.kpi .l {{ color: {MUTED}; font-size: .8rem; line-height: 1.3; }}
.kpi .v {{ font-family: {SERIF}; color: {TEXT}; font-size: 1.85rem; font-weight: 500; line-height: 1.15; margin-top: 2px; font-variant-numeric: lining-nums tabular-nums; white-space: nowrap; }}
.kpi .v small {{ font-family: {SANS}; font-size: .85rem; font-weight: 500; color: {MUTED}; margin-left: 4px; }}
.kpi .s {{ color: {MUTED}; font-size: .76rem; margin-top: 2px; line-height: 1.35; }}
.kpi.hl {{ border-top-color: {ACCENT}; grid-column: 1 / -1; margin-top: 8px; }}
.kpi.hl .pair {{ display: flex; gap: 26px; align-items: flex-end; flex-wrap: wrap; }}
.kpi .neg {{ color: #5FC9BE; }}

.badge {{ display: inline-block; padding: 3px 10px; margin: 0 6px 6px 0; border-radius: 999px; font-size: .76rem; font-weight: 600;
          border: 1px solid {ACCENT}; color: {ACCENT}; background: rgba(219,159,117,.08); }}
.badge.mut {{ border-color: {BORDER}; color: {MUTED}; background: transparent; font-weight: 500; }}
.chip {{ display: inline-block; padding: 2px 10px; margin: 0 6px 4px 0; border-radius: 999px; font-size: .78rem; color: {TEXT}; background: {CARD}; border: 1px solid {BORDER}; }}
.dk {{ background: {BG}; border: 1px solid {BORDER}; border-radius: 10px; padding: 10px 12px; height: 100%; }}
.dk .l {{ color: {MUTED}; font-size: .74rem; }} .dk .v {{ color: {TEXT}; font-size: 1.15rem; font-weight: 650; }} .dk .s {{ color: {MUTED}; font-size: .72rem; line-height: 1.3; }}
.detail-h {{ font-family: {SERIF}; font-size: 1.7rem; font-weight: 500; color: {TEXT}; margin-right: 10px; }}
.note {{ border-left: 3px solid {ACCENT}; background: rgba(219,159,117,.07); padding: 10px 14px; border-radius: 0 8px 8px 0; color: {TEXT}; font-size: .92rem; line-height: 1.55; max-width: 62ch; }}
.gl {{ column-count: 2; column-gap: 56px; margin: 0; }} .gl > div {{ break-inside: avoid; padding: 12px 0 14px; border-top: 1px solid {BORDER}; }}
.gl dt {{ font-weight: 600; color: {TEXT}; }} .gl dd {{ margin: 3px 0 0; color: {MUTED}; line-height: 1.6; font-size: .93rem; }}
.foot {{ color: {MUTED}; font-size: .8rem; line-height: 1.6; margin-top: 3rem; border-top: 1px solid {BORDER}; padding-top: 14px; }}
.foot b {{ color: {TEXT}; font-weight: 600; }}

/* tablas pequeñas (HTML, sin recortes) */
.tbl-w {{ overflow-x: auto; margin: 4px 0 6px; }}
.tbl {{ width: 100%; border-collapse: collapse; font-size: .9rem; line-height: 1.45; }}
.tbl th {{ text-align: left; color: {MUTED}; font-weight: 500; font-size: .8rem; padding: 8px 14px 8px 0; border-bottom: 1px solid {BORDER}; white-space: nowrap; }}
.tbl td {{ color: {TEXT}; padding: 9px 14px 9px 0; border-bottom: 1px solid {BORDER}; vertical-align: top; font-variant-numeric: tabular-nums; }}
.tbl th.n, .tbl td.n {{ text-align: right; padding-right: 18px; white-space: nowrap; }}
.tbl tr:last-child td {{ border-bottom: none; }}
.tbl td.first {{ font-weight: 600; }}

/* componentes de Streamlit */
div[data-testid="stExpander"] details {{ border: 1px solid {BORDER}; border-radius: 12px; background: transparent; }}
div[data-testid="stExpander"] summary {{ font-weight: 600; color: {TEXT}; }}
div[data-testid="stVerticalBlockBorderWrapper"] {{ background: {CARD}; border: 1px solid {BORDER}; border-radius: 12px; }}
div[data-testid="stPopover"] > div > button {{ border-radius: 999px; border: 1px solid {BORDER}; background: {CARD}; }}
button[kind="secondary"], button[kind="tertiary"] {{ border-radius: 999px !important; }}
div[data-testid="stTabs"] button[role="tab"] {{ font-weight: 600; font-size: .95rem; }}
button[data-variant="pills"] {{ border: 1px solid {BORDER}; background: transparent; color: {MUTED}; border-radius: 999px; }}
button[data-variant="pills"][aria-pressed="true"] {{ background: rgba(219,159,117,.20); border-color: {ACCENT}; color: {TEXT}; font-weight: 600; }}
button[data-variant="segmented_control"][aria-checked="true"] {{ background: rgba(219,159,117,.20); border-color: {ACCENT}; color: {ACCENT}; }}
a[data-testid="stPageLink-NavLink"] {{ border: 1px solid {BORDER}; border-radius: 10px; background: {CARD}; padding: .55rem .8rem; }}

@media (max-width: 760px) {{
  header[data-testid="stHeader"]::before {{ font-size: 1.05rem; padding: 0 .8rem 0 .8rem; }}
  .block-container {{ padding: 4.4rem 1rem 2.5rem; }}
  .page-h {{ font-size: 2.05rem; }} .page-h.sm {{ font-size: 1.75rem; }}
  .lead {{ font-size: 1.2rem; }} .h2 {{ font-size: 1.4rem; margin-top: 2rem; }}
  .story-h {{ min-height: 0; margin-top: 1.2rem; }}
  .kpi .v {{ font-size: 1.6rem; }}
  .tbl {{ min-width: 560px; }} .gl {{ column-count: 1; }}
  .facts {{ grid-template-columns: 1fr 1fr; gap: 0 18px; border: none; }}
  .fact {{ padding: 12px 0; border-top: 1px solid {BORDER}; }} .fact + .fact {{ border-left: none; padding-left: 0; }} .fact .v {{ font-size: 1.5rem; }}
}}
@media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; transition: none !important; scroll-behavior: auto !important; }} }}
</style>
""", unsafe_allow_html=True)


def head(t, s=""):
    st.markdown(f'<div class="sec">{t}</div>' + (f'<div class="sec-s">{s}</div>' if s else ""), unsafe_allow_html=True)


def tabla_html(df, num=(), primera=False):
    """Tabla pequeña como HTML. num: columnas que se alinean a la derecha. primera: la primera columna en negrita."""
    import html as _h
    ths = "".join(f'<th class="{"n" if k in num else ""}">{_h.escape(str(k))}</th>' for k in df.columns)
    filas = ""
    for _, r in df.iterrows():
        tds = ""
        for i, k in enumerate(df.columns):
            cl = ("n " if k in num else "") + ("first" if (primera and i == 0) else "")
            tds += f'<td class="{cl.strip()}">{_h.escape(str(r[k]))}</td>'
        filas += f"<tr>{tds}</tr>"
    st.markdown(f'<div class="tbl-w"><table class="tbl"><thead><tr>{ths}</tr></thead><tbody>{filas}</tbody></table></div>', unsafe_allow_html=True)


def h2(t, s=""):
    st.markdown(f'<div class="h2">{t}</div>' + (f'<div class="h2-s">{s}</div>' if s else ""), unsafe_allow_html=True)


def pie_de_pagina():
    st.markdown('<div class="foot"><b>Tiendas Walmart y ventas por estado.</b> Trabajo académico, sin relación con Walmart. Las ventas tienen fechas simuladas.</div>',
                unsafe_allow_html=True)


# ───────────────────────── formato ─────────────────────────
def usd(v, d=0):
    return f"${v:,.{d}f}"


def musd(v):
    return f"${v / 1e6:,.2f} M"


def pfmt(p):
    return "p < 0.001" if p < 0.001 else f"p = {p:.3f}"


def sgn(v, d=2):
    """Número con signo menos tipográfico."""
    return f"{v:.{d}f}".replace("-", "−")


def pick(key, default):
    """Opción elegida en un control de una sola selección (o la de partida si se deselecciona)."""
    return st.session_state.get(key) or default


# ───────────────────────── datos ─────────────────────────
@st.cache_data
def cargar():
    est = pd.read_csv(D / "estados.csv")
    est["region_es"] = est.region.map(REG_ES).fillna("Sin ventas")
    cubo = pd.read_csv(D / "cubo.csv")
    return est, cubo


@st.cache_resource
def geo():
    """Contornos de estados (GeoJSON simplificado); se comparte entre sesiones sin copiarlo."""
    g = json.loads((D / "us_states.geojson").read_text(encoding="utf-8"))

    def rd(c):
        return [rd(x) for x in c] if isinstance(c[0], list) else [round(c[0], 2), round(c[1], 2)]
    for f in g["features"]:
        f["geometry"]["coordinates"] = rd(f["geometry"]["coordinates"])
    return g


def tabla_estados(est, cubo_f):
    """Una fila por jurisdicción con las ventas del cubo (ya filtrado) y los indicadores derivados."""
    agg = cubo_f.groupby("state_abbr").agg(ventas=("ventas", "sum"), ganancia=("ganancia", "sum"), registros=("registros", "sum")).reset_index()
    df = est.merge(agg, on="state_abbr", how="left").fillna({"ventas": 0, "ganancia": 0, "registros": 0})
    df["ventas_por_tienda"] = df.ventas / df.n_tiendas
    df["tiendas_x100k"] = df.n_tiendas / df.poblacion_2020 * 1e5
    df["ventas_x_hab"] = df.ventas / df.poblacion_2020
    return df


def partial_spearman(x, y, z):
    rx, ry, rz = (stats.rankdata(a) for a in (x, y, z))
    res = lambda a: a - np.polyval(np.polyfit(rz, a, 1), rz)
    r = np.corrcoef(res(rx), res(ry))[0, 1]
    df = len(x) - 3
    t = r * np.sqrt(df / (1 - r ** 2))
    return r, 2 * stats.t.sf(abs(t), df)


def boot_ci(x, y, reps=5000, seed=42):
    """IC 95 % percentil de Spearman por remuestreo (5,000 réplicas, semilla 42), vectorizado."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    n = len(x)
    idx = np.random.default_rng(seed).integers(0, n, (reps, n))
    rx, ry = stats.rankdata(x[idx], axis=1), stats.rankdata(y[idx], axis=1)
    rx, ry = rx - rx.mean(1, keepdims=True), ry - ry.mean(1, keepdims=True)
    r = (rx * ry).sum(1) / np.sqrt((rx ** 2).sum(1) * (ry ** 2).sum(1))
    return np.nanpercentile(r, [2.5, 97.5])


@st.cache_data
def resumen():
    """Todos los estadísticos del informe, calculados sobre los 48 estados con ventas (sin filtros)."""
    est, cubo = cargar()
    df = tabla_estados(est, cubo)
    a = df[df.registros > 0].copy()
    S = {"n": len(a), "tiendas_total": int(est.n_tiendas.sum()), "tiendas_48": int(a.n_tiendas.sum()), "registros": int(a.registros.sum()),
         "ventas": float(a.ventas.sum()), "ganancia": float(a.ganancia.sum()), "jurisdicciones": len(est)}
    S["rho"], S["p_rho"] = stats.spearmanr(a.n_tiendas, a.ventas)
    S["rho_ci"] = boot_ci(a.n_tiendas, a.ventas)
    S["tau"] = stats.kendalltau(a.n_tiendas, a.ventas)[0]
    S["pearson"] = stats.pearsonr(a.n_tiendas, a.ventas)[0]
    S["rho_gan"] = stats.spearmanr(a.n_tiendas, a.ganancia)[0]
    loo = [stats.spearmanr(a.n_tiendas.drop(i), a.ventas.drop(i))[0] for i in a.index]
    S["loo"] = (min(loo), max(loo))
    S["rho_vpt"], S["p_vpt"] = stats.spearmanr(a.n_tiendas, a.ventas_por_tienda)
    S["rho_vpt_ci"] = boot_ci(a.n_tiendas, a.ventas_por_tienda)
    S["rp"], S["p_rp"] = partial_spearman(a.n_tiendas, a.ventas, a.poblacion_2020)
    S["rho_pt"], S["p_pt"] = stats.spearmanr(a.poblacion_2020, a.n_tiendas)
    S["rho_pv"], S["p_pv"] = stats.spearmanr(a.poblacion_2020, a.ventas)
    S["rho_pc"], S["p_pc"] = stats.spearmanr(a.tiendas_x100k, a.ventas_x_hab)
    S["shapiro_v"], S["shapiro_t"] = stats.shapiro(a.ventas)[0], stats.shapiro(a.n_tiendas)[0]
    g = {k: a[a.grupo == k] for k in GRUPOS}
    S["kw_H"], S["kw_p"] = stats.kruskal(*[g[k].ventas for k in GRUPOS])
    S["eta2"] = (S["kw_H"] - 2) / (S["n"] - 3)
    S["kw_vpt_H"], S["kw_vpt_p"] = stats.kruskal(*[g[k].ventas_por_tienda for k in GRUPOS])
    S["grupos"] = pd.DataFrame({
        "estados": [len(g[k]) for k in GRUPOS], "min": [int(g[k].n_tiendas.min()) for k in GRUPOS], "max": [int(g[k].n_tiendas.max()) for k in GRUPOS],
        "tiendas": [int(g[k].n_tiendas.sum()) for k in GRUPOS], "ventas": [g[k].ventas.sum() for k in GRUPOS],
        "mediana": [g[k].ventas.median() for k in GRUPOS], "media": [g[k].ventas.mean() for k in GRUPOS],
        "mediana_vpt": [g[k].ventas_por_tienda.median() for k in GRUPOS], "registros": [int(g[k].registros.sum()) for k in GRUPOS]}, index=GRUPOS)
    pares = []
    for i, j in ((0, 1), (0, 2), (1, 2)):
        u, p = stats.mannwhitneyu(g[GRUPOS[i]].ventas, g[GRUPOS[j]].ventas, alternative="two-sided")
        pares.append((GRUPOS[i], GRUPOS[j], u, p, min(1.0, p * 3)))
    S["pares"] = pares
    sub = cubo.merge(est[["state_abbr", "grupo"]], on="state_abbr")
    sub = sub[sub.grupo.isin(GRUPOS)]
    for dim, k in (("product_category", "chi_cat"), ("customer_segment", "chi_seg")):
        ct = sub.pivot_table(index="grupo", columns=dim, values="registros", aggfunc="sum").reindex(GRUPOS)
        chi, p, dof, _ = stats.chi2_contingency(ct)
        S[k] = (chi, dof, p, float(np.sqrt(chi / (ct.values.sum() * (min(ct.shape) - 1)))))
    anual = {}
    for y, cy in cubo.groupby("anio"):
        s = cy.groupby("state_abbr").ventas.sum().reset_index().merge(est[["state_abbr", "n_tiendas"]])
        anual[int(y)] = (len(s), stats.spearmanr(s.n_tiendas, s.ventas)[0], float(s.ventas.sum()))
    S["anual"] = anual
    S["top5_pct"] = float(a.nlargest(5, "ventas").ventas.sum() / a.ventas.sum() * 100)
    return S


# ───────────────────────── gráficos ─────────────────────────
def lay(fig, h=360, legend=True, ml=8, mr=8, mt=30, mb=8):
    fig.update_layout(
        template=None, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", height=h,
        font=dict(family=SANS, color=MUTED, size=12), margin=dict(l=ml, r=mr, t=mt, b=mb),
        hoverlabel=dict(bgcolor=BG, bordercolor=ACCENT, font=dict(family=SANS, color=TEXT, size=12)),
        showlegend=legend, legend=dict(orientation="h", y=1.02, yanchor="bottom", x=0, font=dict(color=MUTED, size=11), bgcolor="rgba(0,0,0,0)", traceorder="normal"))
    fig.update_xaxes(gridcolor=GRID, zeroline=False, linecolor=GRID, tickfont=dict(color=MUTED), title_font=dict(color=MUTED), automargin=True)
    fig.update_yaxes(gridcolor=GRID, zeroline=False, linecolor=GRID, tickfont=dict(color=MUTED), title_font=dict(color=MUTED), automargin=True)
    return fig


def logticks(ser, prefix=""):
    lo, hi = np.floor(np.log10(ser.min())), np.ceil(np.log10(ser.max()))
    vals = [m * 10 ** k for k in np.arange(lo, hi + 1) for m in (1, 3)]
    vals = [v for v in vals if ser.min() / 1.6 <= v <= ser.max() * 1.6]
    fmt = lambda v: prefix + (f"{v / 1e6:g}M" if v >= 1e6 else f"{v / 1e3:g}k" if v >= 1e3 else f"{v:g}")
    return dict(type="log", tickmode="array", tickvals=vals, ticktext=[fmt(v) for v in vals], minor=dict(showgrid=False))


CLS_COL = ["#7A4E36", "#9A603F", "#BC7A4E", "#DB9A6C", "#F3CDA9"]   # cinco clases, de menor a mayor


def compacto(v, prefijo="", dec=0):
    """Número corto para leyendas: 1,250 -> 1.3k; 2,400,000 -> 2.4M."""
    a = abs(v)
    if a >= 1e6:
        t = f"{v / 1e6:.1f}M"
    elif a >= 1e4:
        t = f"{v / 1e3:.0f}k"
    elif a >= 1e3:
        t = f"{v / 1e3:.1f}k"
    else:
        t = f"{v:,.{dec}f}"
    return prefijo + t


def clases(serie, fmt_val, k=5):
    """Divide los estados en k clases de igual tamaño (quintiles). Devuelve [(índices, rótulo)] de menor a mayor."""
    s = serie.sort_values(kind="stable")
    out = []
    if len(s) == 0:
        return out
    for parte in np.array_split(s.index.to_numpy(), min(k, len(s))):
        if len(parte):
            lo, hi = serie.loc[parte].min(), serie.loc[parte].max()
            out.append((parte, f"{fmt_val(lo)} a {fmt_val(hi)}"))
    return out


def es_movil():
    try:
        ua = st.context.headers.get("User-Agent", "")
    except Exception:
        ua = ""
    return any(k in ua for k in ("Mobile", "Android", "iPhone", "iPad"))


def alto(h):
    """Altura del gráfico: en celulares el mapa ocupa menos alto, porque el ancho manda."""
    return int(h * 0.68) if es_movil() else h


def fig_mapa(d, col, nombre, fmt_val, modo="Magnitud", sel_abbr=None, h=480, leyenda_sin="Sin dato"):
    """Mapa coroplético por estado.
    d: tabla de estados con la columna booleana `visible` (False = se pinta gris). col: columna a colorear."""
    d = d.copy()
    d["v_txt"] = np.where(d.registros > 0, d.ventas.map(lambda x: f"${x:,.0f}"), "sin ventas en el archivo o con estos filtros")
    d["g_txt"] = np.where(d.grupo == "Sin ventas", "Sin ventas en el archivo", d.grupo)
    cdata = lambda x: np.stack([x.state_name, x.g_txt, x.n_tiendas, x.tiendas_x100k.round(2), x.v_txt], axis=1)
    ht = ("<b>%{customdata[0]}</b><br>%{customdata[1]}<br>Tiendas: %{customdata[2]:,}"
          "<br>Tiendas por 100 mil hab.: %{customdata[3]}<br>Ventas: %{customdata[4]}<extra></extra>")
    fig = go.Figure()
    g0 = d[(~d.visible) & (d.state_abbr != "PR")]
    fig.add_trace(go.Choropleth(geojson=geo(), featureidkey="id", locations=g0.state_abbr, z=[0] * len(g0),
                                colorscale=[[0, NODATA], [1, NODATA]], showscale=False, marker_line_color=BG, marker_line_width=0.8,
                                customdata=cdata(g0), hovertemplate=ht, name=leyenda_sin, showlegend=(modo == "Nivel de presencia")))
    v = d[d.visible]
    if modo == "Magnitud":
        cls = clases(v[col], fmt_val)
        for i, (idx, rot) in enumerate(cls):
            vi = v.loc[idx]
            fig.add_trace(go.Choropleth(geojson=geo(), featureidkey="id", locations=vi.state_abbr, z=[1] * len(vi),
                                        colorscale=[[0, CLS_COL[i]], [1, CLS_COL[i]]], showscale=False, marker_line_color=BG, marker_line_width=0.8,
                                        customdata=cdata(vi), hovertemplate=ht, name=rot, showlegend=True, legendgroup="cls"))
    else:
        for g in GRUPOS:
            vg = v[v.grupo == g]
            if len(vg):
                fig.add_trace(go.Choropleth(geojson=geo(), featureidkey="id", locations=vg.state_abbr, z=[1] * len(vg),
                                            colorscale=[[0, GCOL[g]], [1, GCOL[g]]], showscale=False, marker_line_color=BG,
                                            marker_line_width=0.8, customdata=cdata(vg), hovertemplate=ht, name=g, showlegend=True))
    if sel_abbr and sel_abbr != "PR":
        fig.add_trace(go.Choropleth(geojson=geo(), featureidkey="id", locations=[sel_abbr], z=[1],
                                    colorscale=[[0, "rgba(0,0,0,0)"], [1, "rgba(0,0,0,0)"]], showscale=False,
                                    marker_line_color=TEXT, marker_line_width=2.6, hoverinfo="skip", showlegend=False))
    fig.update_geos(scope="usa", projection_type="albers usa", showlakes=False, showland=False, showcoastlines=False,
                    showframe=False, bgcolor="rgba(0,0,0,0)")
    lay(fig, h=alto(h), mt=0, mb=22 if modo == "Magnitud" else 0)
    fig.update_layout(legend=dict(orientation="h", y=0.0, x=0.5, xanchor="center", yanchor="top", font=dict(color=MUTED, size=11), tracegroupgap=0))
    return fig


def fuerza(v):
    """Describe en palabras la fuerza de una relación entre -1 y 1."""
    a = abs(v)
    t = "casi nula" if a < 0.1 else "débil" if a < 0.3 else "moderada" if a < 0.5 else "fuerte"
    return t + (" e inversa" if v < 0 and a >= 0.1 else "")


def fig_rho(S, h=290, por_habitante=True):
    """Barras con la fuerza de la relación entre tiendas y ventas, antes y después de descontar la población."""
    lab = ["Tal cual", "Sin el efecto<br>de la población"] if not por_habitante else [
        "Tiendas y ventas", "Tiendas y ventas,<br>sin el efecto de la población", "Tiendas por habitante<br>y ventas por habitante"]
    vals = [S["rho"], S["rp"]] + ([S["rho_pc"]] if por_habitante else [])
    f = go.Figure()
    for nm, cc, idx in (("Tal cual", CAT[0], [0]), ("Descontando la población", CAT[1], list(range(1, len(vals))))):
        f.add_trace(go.Bar(y=[lab[i] for i in idx], x=[vals[i] for i in idx], orientation="h", name=nm, marker=dict(color=cc, cornerradius=4),
                           hovertemplate="%{y}<br>Relación: %{x:.2f}<extra></extra>"))
    # los valores van siempre a la derecha del cero, para que no choquen con los nombres de las barras
    f.add_trace(go.Scatter(y=lab, x=[max(v, 0) + 0.03 for v in vals], mode="text", text=[f"{sgn(v)} ({fuerza(v)})" for v in vals],
                           textposition="middle right", textfont=dict(color=TEXT, size=12), hoverinfo="skip", showlegend=False, cliponaxis=False))
    lay(f, h=h, legend=por_habitante, mt=34 if por_habitante else 10, mr=96, ml=8)
    f.update_xaxes(range=[-1, 1], tickvals=[-1, 0, 1], ticktext=["−1", "0", "1"], title="Fuerza de la relación (−1 a 1)", zeroline=True, zerolinecolor=MUTED)
    f.update_yaxes(autorange="reversed", tickfont=dict(color=TEXT, size=11), gridcolor="rgba(0,0,0,0)")
    f.update_layout(barmode="overlay")
    return f


def fig_dispersion(a, xc, yc, xt, yt, rho=None, lab_by=None, h=380, por_grupo=True, color=None, grande=False):
    """Un punto por estado, ejes logarítmicos y línea de tendencia. `a` es la tabla de estados."""
    f = go.Figure()
    cd = lambda s: np.stack([s.state_name, s.n_tiendas, s.ventas, s.poblacion_2020], axis=1)
    ht = "<b>%{customdata[0]}</b><br>Tiendas: %{customdata[1]:,}<br>Ventas: $%{customdata[2]:,.0f}<br>Habitantes: %{customdata[3]:,}<extra>%{fullData.name}</extra>"
    if por_grupo:
        for g in GRUPOS:
            s = a[a.grupo == g]
            f.add_trace(go.Scatter(x=s[xc], y=s[yc], mode="markers", name=g, customdata=cd(s), hovertemplate=ht,
                                   marker=dict(size=11, color=GCOL[g], line=dict(color=CARD, width=1.6))))
    else:
        f.add_trace(go.Scatter(x=a[xc], y=a[yc], mode="markers", name="Estado", customdata=cd(a), hovertemplate=ht, showlegend=False,
                               marker=dict(size=9, color=color or ACCENT, line=dict(color=CARD, width=1.4))))
    lx, ly = np.log10(a[xc]), np.log10(a[yc])
    m, b0 = np.polyfit(lx, ly, 1)
    xs = np.linspace(lx.min(), lx.max(), 20)
    f.add_trace(go.Scatter(x=10 ** xs, y=10 ** (m * xs + b0), mode="lines", line=dict(color=MUTED, width=1.5, dash="dash"), hoverinfo="skip", showlegend=False))
    if lab_by:
        tp = a.sort_values(lab_by, ascending=False).head(5)
        f.add_trace(go.Scatter(x=tp[xc], y=tp[yc], mode="text", text=tp.state_abbr, textposition="top center", textfont=dict(color=TEXT, size=11),
                               hoverinfo="skip", showlegend=False))
    lay(f, h=h, legend=por_grupo, mt=30 if por_grupo else 8)
    f.update_xaxes(title=xt, **logticks(a[xc]))
    f.update_yaxes(title=yt, **logticks(a[yc], "$" if yc == "ventas" else ""))
    if rho is not None:
        txt = (f"<b>{rho:.2f}</b><br><span style='font-size:11px;color:{MUTED}'>relación {fuerza(rho)}</span>" if grande
               else f"Relación {rho:.2f}: {fuerza(rho)}")
        f.update_layout(annotations=[dict(x=0.02, y=0.97, xref="paper", yref="paper", xanchor="left", yanchor="top", text=txt, showarrow=False, align="left",
                                          font=dict(color=ACCENT, size=22 if grande else 13), bgcolor=BG, bordercolor=BORDER, borderpad=6)])
    return f
