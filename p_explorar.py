"""Explorar: filtros, mapa con clic y detalle por estado."""
import numpy as np
import plotly.graph_objects as go
import streamlit as st
from scipy import stats

from common import (ACCENT, BG, CARD, CAT, CAT_ES, CFG, CFG_MAP, GCOL, GRUPOS, MUTED, SEG_ES, TEXT, TIPOS, cargar, compacto, fig_mapa, fuerza,
                    head, lay, partial_spearman, pick, sgn, tabla_estados, usd)

est, cubo = cargar()

REGIONES = ["Centro", "Este", "Sur", "Oeste"]
ANIOS = sorted(int(a) for a in cubo.anio.unique())
CATS = sorted(cubo.product_category.unique())
SEGS = sorted(cubo.customer_segment.unique())
FILTROS = {"f_reg": REGIONES, "f_gru": GRUPOS, "f_anio": ANIOS, "f_cat": CATS, "f_seg": SEGS}
METRICAS = {"Ventas": ("ventas", "$", lambda v: compacto(v, "$")), "Ganancia": ("ganancia", "$", lambda v: compacto(v, "$")),
            "Ventas por tienda": ("ventas_por_tienda", "$", lambda v: compacto(v, "$")), "Número de ventas": ("registros", "", lambda v: compacto(v)),
            "Tiendas": ("n_tiendas", "", lambda v: f"{v:,.0f}"), "Tiendas por habitante": ("tiendas_x100k", "", lambda v: f"{v:.2f}")}
TOP = {"Ventas": "más ventas", "Ganancia": "más ganancia", "Ventas por tienda": "más ventas por tienda", "Número de ventas": "mayor número de ventas",
       "Tiendas": "más tiendas", "Tiendas por habitante": "más tiendas por habitante"}
MODOS = {"Magnitud": "Por cantidad", "Nivel de presencia": "Por presencia de tiendas"}
CAT_CORTO = {"Furniture": "Muebles", "Office Supplies": "Oficina", "Technology": "Tecnología"}
SEG_CORTO = {"Consumer": "Consum.", "Corporate": "Corp.", "Home Office": "Of. casa", "Small Business": "Pyme"}

st.session_state.setdefault("map_ver", 0)
st.session_state.setdefault("sel_state", "—")
st.session_state.setdefault("map_last", None)


def reset_filters():
    for k, v in FILTROS.items():
        st.session_state[k] = list(v)


def clear_sel():
    st.session_state.sel_state = "—"
    st.session_state.map_last = None
    st.session_state.map_ver += 1


# ───────────────────────── encabezado y filtros ─────────────────────────
st.markdown('<div class="page-h sm">Explorar los estados</div>'
            '<div class="sub">Toca un estado del mapa para ver sus cifras. Las fechas de venta son simuladas.</div>',
            unsafe_allow_html=True)

fb = st.columns([1.1, 1.1, 5], vertical_alignment="center")
with fb[0]:
    with st.popover("Filtros", icon=":material/tune:", width="stretch"):
        st.markdown("**Región**")
        st.pills("Región", REGIONES, selection_mode="multi", default=REGIONES, key="f_reg", label_visibility="collapsed")
        st.markdown("**Presencia de tiendas** (cuántas tiene el estado)")
        st.pills("Presencia de tiendas", GRUPOS, selection_mode="multi", default=GRUPOS, key="f_gru", label_visibility="collapsed")
        st.markdown("**Año** (fechas simuladas)")
        st.pills("Año", ANIOS, selection_mode="multi", default=ANIOS, key="f_anio", label_visibility="collapsed")
        st.markdown("**Categoría de producto**")
        st.pills("Categoría de producto", CATS, selection_mode="multi", default=CATS, key="f_cat", format_func=CAT_ES.get, label_visibility="collapsed")
        st.markdown("**Tipo de cliente**")
        st.pills("Tipo de cliente", SEGS, selection_mode="multi", default=SEGS, key="f_seg", format_func=SEG_ES.get, label_visibility="collapsed")
with fb[1]:
    st.button("Restablecer", icon=":material/restart_alt:", on_click=reset_filters, width="stretch")

f_reg = st.session_state.get("f_reg") or REGIONES
f_gru = st.session_state.get("f_gru") or GRUPOS
f_anio = st.session_state.get("f_anio") or ANIOS
f_cat = st.session_state.get("f_cat") or CATS
f_seg = st.session_state.get("f_seg") or SEGS

# ───────────────────────── datos filtrados ─────────────────────────
c = cubo[cubo.anio.isin(f_anio) & cubo.product_category.isin(f_cat) & cubo.customer_segment.isin(f_seg)]
df = tabla_estados(est, c)
todo = len(f_reg) == len(REGIONES) and len(f_gru) == len(GRUPOS)
df["en_filtro"] = np.where(df.grupo == "Sin ventas", todo, df.region_es.isin(f_reg) & df.grupo.isin(f_gru))
act = df[df.en_filtro & (df.registros > 0)].copy()
n = len(act)
det = df.set_index("state_abbr")


def resumen_filtros():
    partes = []
    for nombre, sel, tot, fmt in (("Región", f_reg, REGIONES, lambda x: x), ("Presencia", f_gru, GRUPOS, lambda x: x.replace(" presencia", "")),
                                  ("Año", f_anio, ANIOS, str), ("Categoría", f_cat, CATS, CAT_ES.get), ("Cliente", f_seg, SEGS, SEG_ES.get)):
        if len(sel) != len(tot):
            partes.append(f'<span class="chip">{nombre}: {", ".join(fmt(x) for x in sel)}</span>')
    return "".join(partes) or f'<span class="chip" style="color:{MUTED}">Sin filtros: todos los datos</span>'


with fb[2]:
    st.markdown(resumen_filtros() + f'<span class="chip" style="border-color:{ACCENT};color:{ACCENT}">{n} estados con ventas</span>', unsafe_allow_html=True)
if n == 0:
    st.info("Ningún estado tiene ventas con estos filtros. Pulsa Restablecer o quita alguno.")
elif n < 10:
    st.info(f"Con estos filtros quedan solo {n} estados: la comparación es poco confiable.")

# ───────────────────────── indicadores ─────────────────────────
tot_v, tot_g = act.ventas.sum(), act.ganancia.sum()
tiendas_f = int(df[df.en_filtro].n_tiendas.sum())


def kpi(l, v, s="", cls=""):
    return f'<div class="kpi {cls}"><div class="l">{l}</div><div class="v">{v}</div><div class="s">{s}</div></div>'


if n >= 5:
    rho, p_rho = stats.spearmanr(act.n_tiendas, act.ventas)
    rp, p_rp = partial_spearman(act.n_tiendas, act.ventas, act.poblacion_2020)
    hl = (f'<div class="kpi hl"><div class="l">Relación entre tiendas y ventas (de −1 a 1)</div><div class="pair">'
          f'<div><div class="v">{sgn(rho)}</div><div class="s">tal cual: {fuerza(rho)}</div></div>'
          f'<div><div class="v neg">{sgn(rp)}</div><div class="s">sin el efecto de la población: {fuerza(rp)}</div></div></div></div>')
else:
    rho = rp = p_rho = p_rp = float("nan")
    hl = kpi("Relación entre tiendas y ventas", "–", "faltan estados para calcularla", "hl")
st.markdown('<div class="kpis">'
            + kpi("Estados con ventas", f"{n}<small>de 52</small>", "de los que tienen tiendas")
            + kpi("Tiendas", f"{tiendas_f:,}", "listado de noviembre de 2018")
            + kpi("Ventas", f"${tot_v / 1e6:,.2f}<small>M</small>", "USD, fechas simuladas")
            + kpi("Ganancia", f"${tot_g / 1e6:,.2f}<small>M</small>", f"{tot_g / tot_v * 100:.1f} % de las ventas" if tot_v else "")
            + kpi("Ventas por tienda", f"${tot_v / act.n_tiendas.sum():,.0f}" if n else "–", "promedio")
            + hl + '</div>', unsafe_allow_html=True)
with st.popover("¿Cómo se lee la relación?", icon=":material/help:"):
    st.markdown("Mide si los estados con más tiendas también venden más. **1** significa que siempre van juntos, "
                "**0** que no hay relación y **−1** que van en sentido contrario.\n\n"
                "**Sin el efecto de la población** compara los estados como si tuvieran los mismos habitantes. "
                "Así se ve si las tiendas importan por sí solas.")
st.write("")

# ───────────────────────── mapa y ranking ─────────────────────────
colm, colr = st.columns([1.55, 1], gap="medium")
with colm:
    with st.container(border=True):
        st.markdown('<div class="sec">Mapa por estado</div><div class="sec-s">Toca un estado para ver su detalle</div>', unsafe_allow_html=True)
        st.pills("Métrica", list(METRICAS), default="Ventas", key="met", label_visibility="collapsed")
        st.segmented_control("Colorear", list(MODOS), default="Magnitud", key="modo", format_func=MODOS.get, label_visibility="collapsed")
        mname = pick("met", "Ventas")
        modo = pick("modo", "Magnitud")
        col, pre, fv = METRICAS[mname]
        es_venta = col in ("ventas", "ganancia", "ventas_por_tienda", "registros")

        d = df.copy()
        d["visible"] = d.en_filtro & ((d.registros > 0) if es_venta else True)
        sel = st.session_state.sel_state
        selab = df[df.state_name == sel].state_abbr.tolist() if sel != "—" else []
        fig = fig_mapa(d, col, mname, fv, modo=modo, sel_abbr=selab[0] if selab else None, h=440, leyenda_sin="Fuera del filtro o sin ventas")
        evt = st.plotly_chart(fig, theme=None, key=f"mapa_{st.session_state.map_ver}", on_select="rerun", selection_mode="points",
                              config=CFG_MAP, width="stretch")
        pts = (evt.selection.points if evt and evt.selection else []) or []
        loc = pts[0].get("location") if pts else None
        if loc and loc != st.session_state.map_last:
            st.session_state.map_last = loc
            st.session_state.sel_state = det.loc[loc, "state_name"] if loc in det.index else "—"
            st.rerun()
        st.caption("Gris: fuera del filtro o sin ventas.")

with colr:
    with st.container(border=True):
        base = d[d.visible]
        st.markdown(f'<div class="sec">Los 10 estados con {TOP[mname]}</div>'
                    '<div class="sec-s">Color: presencia de tiendas</div>', unsafe_allow_html=True)
        top = base.sort_values(col, ascending=False).head(10).iloc[::-1]
        fr = go.Figure()
        if base.empty:
            st.caption("No hay estados para mostrar con estos filtros.")
        ht_rank = ("<b>%{y}</b><br>" + mname + ": " + ("%{x:,.2f}" if col == "tiendas_x100k" else pre + "%{x:,.0f}")
                   + "<br>Tiendas: %{customdata[0]:,}")
        for g in GRUPOS:
            t = top[top.grupo == g]
            if len(t):
                fr.add_trace(go.Bar(x=t[col], y=t.state_name, orientation="h", name=g,
                                    marker=dict(color=GCOL[g], cornerradius=4, line=dict(color=[TEXT if s == st.session_state.sel_state else CARD for s in t.state_name], width=2)),
                                    text=[(f"{x:.2f}" if col == "tiendas_x100k" else f"{pre}{x:,.0f}") for x in t[col]], textposition="outside", cliponaxis=False,
                                    textfont=dict(color=TEXT, size=11), customdata=np.stack([t.n_tiendas, t.ventas], axis=1),
                                    hovertemplate=ht_rank + "<extra>" + g + "</extra>"))
        lay(fr, h=520, mt=4, mr=64, mb=34)
        fr.update_layout(barmode="stack", legend=dict(orientation="h", y=-0.01, yanchor="top", x=0))
        fr.update_yaxes(categoryorder="array", categoryarray=list(top.state_name), gridcolor="rgba(0,0,0,0)", tickfont=dict(color=TEXT, size=12))
        fr.update_xaxes(showgrid=True, showticklabels=False, zeroline=False)
        if not base.empty:
            st.plotly_chart(fr, theme=None, key="rank", config=CFG, width="stretch")

# ───────────────────────── detalle del estado ─────────────────────────
st.write("")
with st.container(border=True):
    d1, d2, d3 = st.columns([2.2, 1.2, 1], vertical_alignment="center")
    d3.selectbox("Estado", ["—"] + sorted(df.state_name), key="sel_state", label_visibility="collapsed")
    sel = st.session_state.sel_state
    if sel == "—":
        d1.markdown('<div class="sec">Detalle de un estado</div><div class="sec-s">Toca un estado en el mapa o elígelo en la lista.</div>',
                    unsafe_allow_html=True)
    else:
        r = df[df.state_name == sel].iloc[0]
        rk_v = int((act.ventas > r.ventas).sum() + 1) if r.registros > 0 and r.state_abbr in set(act.state_abbr) else None
        rk_t = int((df.n_tiendas > r.n_tiendas).sum() + 1)
        reg = f'<span class="badge mut">Región: {r.region_es}</span>' if r.region_es != "Sin ventas" else ""
        d1.markdown(f'<span class="detail-h">{sel}</span><span class="badge">{r.grupo}</span>{reg}', unsafe_allow_html=True)
        d2.button("Quitar selección", icon=":material/close:", on_click=clear_sel)
        vals = [("Tiendas", f"{int(r.n_tiendas):,}", f"puesto {rk_t} de 52"),
                ("Habitantes (2020)", f"{r.poblacion_2020 / 1e6:,.2f} M", f"{r.tiendas_x100k:.2f} tiendas por 100 mil"),
                ("Ventas", usd(r.ventas), f"puesto {rk_v} de {n}" if rk_v else "sin ventas con estos filtros"),
                ("Ventas por tienda", usd(r.ventas_por_tienda) if r.registros > 0 else "–", "ventas ÷ tiendas"),
                ("Número de ventas", f"{int(r.registros):,}", "ventas registradas"), ("Ganancia", usd(r.ganancia), "USD")]
        st.markdown('<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:6px 0 10px">'
                    + "".join(f'<div class="dk"><div class="l">{l}</div><div class="v">{v}</div><div class="s">{s}</div></div>' for l, v, s in vals) + '</div>',
                    unsafe_allow_html=True)
        g1, g2, g3 = st.columns(3, gap="medium")
        tp = [(TIPOS[t], int(r[t])) for t in TIPOS if r[t] > 0]
        ft = go.Figure(go.Bar(x=[x[1] for x in tp][::-1], y=[x[0] for x in tp][::-1], orientation="h", marker=dict(color=CAT[1], cornerradius=4),
                              text=[x[1] for x in tp][::-1], textposition="outside", textfont=dict(color=TEXT, size=11), cliponaxis=False,
                              hovertemplate="%{y}: %{x:,}<extra></extra>"))
        lay(ft, h=220, legend=False, mt=4, mr=30)
        ft.update_yaxes(tickfont=dict(color=TEXT, size=11), gridcolor="rgba(0,0,0,0)")
        ft.update_xaxes(showticklabels=False)
        with g1:
            head("Tipos de tienda")
            st.plotly_chart(ft, theme=None, key="det_t", config=CFG, width="stretch")
        cs = c[c.state_abbr == r.state_abbr]
        if len(cs):
            fs = go.Figure()
            for dim, nm, trad, corto in (("product_category", "Categoría", CAT_ES, CAT_CORTO), ("customer_segment", "Segmento", SEG_ES, SEG_CORTO)):
                gg = cs.groupby(dim).ventas.sum()
                gg = gg / gg.sum() * 100
                for j, (kname, vv) in enumerate(gg.items()):
                    fs.add_trace(go.Bar(x=[vv], y=[nm], orientation="h", name=trad[kname], marker=dict(color=CAT[j % 4], line=dict(color=CARD, width=2)),
                                        text=[f"{corto[kname]}<br>{vv:.0f}%" if vv >= 14 else (f"{vv:.0f}%" if vv >= 7 else "")], textposition="inside",
                                        insidetextanchor="middle", textfont=dict(color=BG, size=10),
                                        hovertemplate=f"<b>{trad[kname]}</b>: {vv:.1f}%<extra></extra>", showlegend=False))
            lay(fs, h=220, legend=False, mt=4)
            fs.update_layout(barmode="stack")
            fs.update_xaxes(range=[0, 100], showticklabels=False)
            fs.update_yaxes(tickfont=dict(color=TEXT, size=11))
            with g2:
                head("Qué se vende y a quién", "Porcentaje de las ventas. Pasa el cursor para ver cada nombre")
                st.plotly_chart(fs, theme=None, key="det_s", config=CFG, width="stretch")
            ya = cs.groupby("anio").ventas.sum().reindex(ANIOS).fillna(0)
            fa = go.Figure(go.Bar(x=[str(a) for a in ya.index], y=ya.values, marker=dict(color=ACCENT, cornerradius=4), hovertemplate="%{x}: $%{y:,.0f}<extra></extra>"))
            lay(fa, h=220, legend=False, mt=4)
            fa.update_yaxes(tickprefix="$", tickformat="~s")
            with g3:
                head("Ventas por año (fechas simuladas)")
                st.plotly_chart(fa, theme=None, key="det_a", config=CFG, width="stretch")
        else:
            g2.info("Este estado no tiene registros de venta con los filtros actuales.")

# ───────────────────────── tabla ─────────────────────────
st.write("")
with st.expander("Ver la tabla de estados"):
    t = df[df.en_filtro].sort_values("ventas", ascending=False)[["state_name", "state_abbr", "region_es", "grupo", "n_tiendas", "poblacion_2020", "registros", "ventas", "ganancia", "ventas_por_tienda"]]
    t.columns = ["Estado", "Sigla", "Región", "Presencia de tiendas", "Tiendas", "Habitantes (2020)", "Número de ventas", "Ventas (USD)", "Ganancia (USD)", "Ventas por tienda (USD)"]
    st.dataframe(t, width="stretch", hide_index=True, height=420, column_config={
        "Tiendas": st.column_config.NumberColumn(format="localized"), "Habitantes (2020)": st.column_config.NumberColumn(format="localized"),
        "Número de ventas": st.column_config.NumberColumn(format="localized"),
        "Ventas (USD)": st.column_config.ProgressColumn(format="dollar", min_value=0, max_value=max(float(np.nan_to_num(t["Ventas (USD)"].max())), 1.0)),
        "Ganancia (USD)": st.column_config.NumberColumn(format="dollar"), "Ventas por tienda (USD)": st.column_config.NumberColumn(format="dollar")})
    st.download_button("Descargar la tabla (CSV)", t.to_csv(index=False).encode("utf-8"), "estados_filtrados.csv", "text/csv", icon=":material/download:")
