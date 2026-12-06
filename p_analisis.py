"""Análisis: las pruebas del informe sobre los 48 estados con ventas, sin filtros."""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from common import (ACCENT, BG, BORDER, CARD, CAT, CAT_ES, CFG, GCOL, GRUPOS, MUTED, SEG_ES, TEXT, cargar, fig_rho, h2, head, lay, logticks,
                    pfmt, resumen, sgn, tabla_estados, tabla_html, usd)

est, cubo = cargar()
S = resumen()
df = tabla_estados(est, cubo)
a = df[df.registros > 0].copy()
G = S["grupos"]

st.markdown('<div class="page-h sm">Análisis estadístico</div>'
            f'<div class="sub">Resultados sobre los {S["n"]} estados con ventas, sin filtros. Son los mismos del informe final del proyecto. '
            'Cada pestaña empieza con la conclusión y sigue con la evidencia.</div>', unsafe_allow_html=True)

tab1, tab2, tab3, tab4 = st.tabs(["Asociación y población", "Niveles de presencia", "Categoría y segmento", "Evolución anual"])


def scatter(xc, yc, xt, yt, rtxt, lab_by, h=380):
    f = go.Figure()
    for g in GRUPOS:
        s = a[a.grupo == g]
        f.add_trace(go.Scatter(x=s[xc], y=s[yc], mode="markers", name=g,
                               customdata=np.stack([s.state_name, s.n_tiendas, s.ventas, s.poblacion_2020], axis=1),
                               marker=dict(size=11, color=GCOL[g], line=dict(color=CARD, width=1.6)),
                               hovertemplate="<b>%{customdata[0]}</b><br>Tiendas: %{customdata[1]:,}<br>Ventas: $%{customdata[2]:,.0f}"
                                             "<br>Población: %{customdata[3]:,}<extra>" + g + "</extra>"))
    lx, ly = np.log10(a[xc]), np.log10(a[yc])
    m, b0 = np.polyfit(lx, ly, 1)
    xs = np.linspace(lx.min(), lx.max(), 20)
    f.add_trace(go.Scatter(x=10 ** xs, y=10 ** (m * xs + b0), mode="lines", line=dict(color=MUTED, width=1.5, dash="dash"), hoverinfo="skip", showlegend=False))
    tp = a.sort_values(lab_by, ascending=False).head(5)
    f.add_trace(go.Scatter(x=tp[xc], y=tp[yc], mode="text", text=tp.state_abbr, textposition="top center", textfont=dict(color=TEXT, size=11),
                           hoverinfo="skip", showlegend=False))
    lay(f, h=h, mt=30)
    f.update_xaxes(title=xt, **logticks(a[xc]))
    f.update_yaxes(title=yt, **logticks(a[yc], "$" if yc == "ventas" else ""))
    f.update_layout(annotations=[dict(x=0.02, y=0.96, xref="paper", yref="paper", xanchor="left", yanchor="top", text=rtxt, showarrow=False, align="left",
                                      font=dict(color=ACCENT, size=13), bgcolor=BG, bordercolor=BORDER, borderpad=6)])
    return f


def panel(titulo, sub, fig, key):
    with st.container(border=True):
        st.markdown(f'<div class="sec">{titulo}</div><div class="sec-s">{sub}</div>', unsafe_allow_html=True)
        st.plotly_chart(fig, theme=None, key=key, config=CFG, width="stretch")


# ───────────────────────── 1. asociación y población ─────────────────────────
with tab1:
    st.markdown(
        f'<div class="lead" style="font-size:1.35rem">Más tiendas va con más ventas (ρ = {S["rho"]:.2f}), pero la población explica la asociación: '
        f'al descontarla queda ρ = {sgn(S["rp"], 3)}.</div>'
        f'<div class="prose" style="color:{MUTED}">ρ de Spearman = {S["rho"]:.3f}, IC 95 % {S["rho_ci"][0]:.2f} a {S["rho_ci"][1]:.2f}, {pfmt(S["p_rho"])}, n = {S["n"]}. '
        f'El resultado se sostiene con otras pruebas: Kendall da τ = {S["tau"]:.3f}, al excluir un estado a la vez ρ se mueve entre {S["loo"][0]:.2f} y {S["loo"][1]:.2f}, '
        f'y con la ganancia en lugar de las ventas ρ = {S["rho_gan"]:.2f}.</div>', unsafe_allow_html=True)
    st.write("")
    r1a, r1b = st.columns(2, gap="medium")
    with r1a:
        panel("Los estados con más tiendas venden más", "Cada punto es un estado; ambos ejes en escala logarítmica",
              scatter("n_tiendas", "ventas", "Tiendas", "Ventas (USD)", f"ρ = {S['rho']:.2f}, {pfmt(S['p_rho'])}", "ventas"), "an_sc1")
    with r1b:
        panel("Los estados más poblados tienen más tiendas", "Población del Censo 2020, escala logarítmica",
              scatter("poblacion_2020", "n_tiendas", "Población 2020", "Tiendas", f"ρ = {S['rho_pt']:.2f}, {pfmt(S['p_pt'])}", "poblacion_2020"), "an_sc2")
    r2a, r2b = st.columns(2, gap="medium")
    with r2a:
        panel("Los estados más poblados también venden más", "Población frente a ventas del archivo",
              scatter("poblacion_2020", "ventas", "Población 2020", "Ventas (USD)", f"ρ = {S['rho_pv']:.2f}, {pfmt(S['p_pv'])}", "poblacion_2020"), "an_sc3")
    with r2b:
        panel("La asociación desaparece al descontar la población", "Correlación de Spearman entre tiendas y ventas", fig_rho(S, h=380), "an_rho")
    st.markdown(f'<div class="note">En este archivo, los estados con más tiendas tienen más ventas porque tienen más habitantes. '
                f'No porque, a igual población, tener más tiendas se asocie con vender más. Este es el resultado central del análisis.</div>', unsafe_allow_html=True)

    h2("Todas las pruebas de asociación", f"Correlación de Spearman, {S['n']} estados. IC 95 % por remuestreo (5,000 réplicas, semilla 42).")
    tabla = pd.DataFrame([
        ("Tiendas y ventas totales", S["rho"], f"{S['rho_ci'][0]:.2f} a {S['rho_ci'][1]:.2f}", pfmt(S["p_rho"]), "Asociación positiva fuerte"),
        ("Tiendas y ventas por tienda", S["rho_vpt"], f"{S['rho_vpt_ci'][0]:.2f} a {S['rho_vpt_ci'][1]:.2f}".replace("-", "−"), pfmt(S["p_vpt"]),
         "Los estados con más tiendas venden menos por tienda"),
        ("Población y tiendas", S["rho_pt"], "", pfmt(S["p_pt"]), "Los estados grandes tienen más tiendas"),
        ("Población y ventas", S["rho_pv"], "", pfmt(S["p_pv"]), "Los estados grandes tienen más ventas en el archivo"),
        ("Tiendas y ventas, controlando población (parcial)", S["rp"], "", pfmt(S["p_rp"]), "No queda asociación"),
        ("Tiendas por 100 mil hab. y ventas por habitante", S["rho_pc"], "", pfmt(S["p_pc"]), "No hay asociación por habitante")],
        columns=["Comparación", "ρ de Spearman", "IC 95 %", "p", "Lectura"])
    tabla["ρ de Spearman"] = tabla["ρ de Spearman"].map(lambda v: sgn(v, 3))
    tabla_html(tabla, num=("ρ de Spearman",), primera=True)
    st.caption(f"Las pruebas de normalidad de Shapiro-Wilk dan W = {S['shapiro_v']:.3f} para las ventas y W = {S['shapiro_t']:.3f} para las tiendas (p < 0.001): "
               "por eso se usan pruebas por rangos y no Pearson.")

# ───────────────────────── 2. niveles de presencia ─────────────────────────
with tab2:
    med = G.mediana
    st.markdown(
        f'<div class="lead" style="font-size:1.35rem">Los estados con presencia baja venden mucho menos que los demás; de media a alta presencia casi no hay diferencia.</div>'
        f'<div class="prose" style="color:{MUTED}">Los {S["n"]} estados se agruparon en tres niveles según su número de tiendas, con 16 estados en cada uno: '
        f'baja ({G["min"].iloc[0]} a {G["max"].iloc[0]} tiendas), media ({G["min"].iloc[1]} a {G["max"].iloc[1]}) y alta ({G["min"].iloc[2]} a {G["max"].iloc[2]}). '
        f'Kruskal-Wallis da H = {S["kw_H"]:.2f}, {pfmt(S["kw_p"])}, con un tamaño de efecto η²<sub>H</sub> = {S["eta2"]:.2f}. '
        f'Las medianas son {usd(med.iloc[0])} (baja), {usd(med.iloc[1])} (media) y {usd(med.iloc[2])} (alta).</div>', unsafe_allow_html=True)
    st.write("")
    p1, p2 = st.columns([1.25, 1], gap="medium")
    with p1:
        f = go.Figure()
        for g in GRUPOS:
            s = a[a.grupo == g]
            f.add_trace(go.Box(y=s.ventas, x=[f"{g}<br>mediana {usd(G.mediana[g])}"] * len(s), name=g, boxpoints="all", jitter=0.55, pointpos=0,
                               marker=dict(color=GCOL[g], size=8, line=dict(color=CARD, width=1)), line=dict(color=GCOL[g], width=1.6),
                               fillcolor="rgba(0,0,0,0)", text=s.state_name, hovertemplate="<b>%{text}</b><br>Ventas: $%{y:,.0f}<extra></extra>", showlegend=False))
        lay(f, h=400, legend=False, mt=10)
        f.update_yaxes(title="Ventas por estado (USD)", **logticks(a.ventas, "$"))
        f.update_xaxes(tickfont=dict(color=TEXT, size=12))
        panel("El salto grande ocurre entre baja y media presencia", "Cada punto es un estado; la caja muestra el 50 % central y la línea, la mediana", f, "an_box")
    with p2:
        fv = go.Figure(go.Bar(x=[g.replace(" presencia", "") for g in GRUPOS], y=G.mediana_vpt, marker=dict(color=[GCOL[g] for g in GRUPOS], cornerradius=5),
                              text=[usd(v) for v in G.mediana_vpt], textposition="outside", cliponaxis=False, textfont=dict(color=TEXT, size=12),
                              hovertemplate="%{x}: $%{y:,.0f} por tienda<extra></extra>"))
        lay(fv, h=400, legend=False, mt=20)
        fv.update_yaxes(tickprefix="$", tickformat="~s", rangemode="tozero")
        panel("Por tienda, las ventas bajan en alta presencia", f"Mediana de ventas por tienda (Kruskal-Wallis: H = {S['kw_vpt_H']:.2f}, {pfmt(S['kw_vpt_p'])})", fv, "an_vpt")

    h2("Resumen por nivel", "Ventas totales por nivel de presencia, 16 estados en cada grupo.")
    tg = pd.DataFrame({"Nivel": list(GRUPOS), "Tiendas por estado": [f"{G['min'][g]} a {G['max'][g]}" for g in GRUPOS],
                       "Tiendas (suma)": [f"{v:,}" for v in G.tiendas], "Ventas (suma)": [usd(v) for v in G.ventas],
                       "Ventas, media": [usd(v) for v in G.media], "Ventas, mediana": [usd(v) for v in G.mediana],
                       "Registros": [f"{v:,}" for v in G.registros]})
    tabla_html(tg, num=("Tiendas (suma)", "Ventas (suma)", "Ventas, media", "Ventas, mediana", "Registros"), primera=True)
    st.markdown('<div class="h2-s" style="margin-top:1rem">Comparaciones por pares (Mann-Whitney con corrección de Bonferroni, tres comparaciones)</div>', unsafe_allow_html=True)
    tp = pd.DataFrame([(f"{x} frente a {y}", int(u), pfmt(p), pfmt(pb) if pb < 1 else "p = 1.000", usd(G.mediana[x]), usd(G.mediana[y]))
                       for x, y, u, p, pb in S["pares"]],
                      columns=["Comparación", "U", "p", "p con Bonferroni", "Mediana A", "Mediana B"])
    tabla_html(tp, num=("U", "Mediana A", "Mediana B"), primera=True)
    st.caption("Los niveles se definen por el número de tiendas, y los estados con más tiendas son también los más poblados. "
               "Estas diferencias confirman la asociación, pero no separan el efecto del tamaño del estado (ver la pestaña anterior).")

# ───────────────────────── 3. categoría y segmento ─────────────────────────
with tab3:
    chi_c, chi_s = S["chi_cat"], S["chi_seg"]
    st.markdown(
        '<div class="lead" style="font-size:1.35rem">Qué se vende casi no cambia con la presencia de tiendas. A quién, cambia un poco, con un efecto muy pequeño.</div>'
        f'<div class="prose" style="color:{MUTED}">Categoría de producto: χ²({chi_c[1]}) = {chi_c[0]:.2f}, {pfmt(chi_c[2])}, V de Cramér = {chi_c[3]:.3f}. '
        f'Segmento de cliente: χ²({chi_s[1]}) = {chi_s[0]:.2f}, {pfmt(chi_s[2])}, V de Cramér = {chi_s[3]:.3f}. '
        'La prueba trata las líneas de venta como independientes aunque pertenecen a los mismos estados, así que la diferencia por segmento se reporta como descriptiva, no como un hallazgo firme.</div>',
        unsafe_allow_html=True)
    st.write("")
    medida = st.segmented_control("Medir por", ["Monto de ventas", "Número de registros"], default="Monto de ventas", key="medida") or "Monto de ventas"
    vcol = "ventas" if medida == "Monto de ventas" else "registros"
    sub = cubo.merge(est[["state_abbr", "grupo"]], on="state_abbr")
    sub = sub[sub.grupo.isin(GRUPOS)]
    t1, t2 = st.columns(2, gap="medium")
    for colw, dim, titulo, opts, trad in ((t1, "product_category", "La mezcla de categorías casi no cambia", sorted(cubo.product_category.unique()), CAT_ES),
                                          (t2, "customer_segment", "Los segmentos cambian, con un efecto muy pequeño", sorted(cubo.customer_segment.unique()), SEG_ES)):
        g = sub.groupby(["grupo", dim])[vcol].sum().reset_index()
        g["pct"] = g[vcol] / g.groupby("grupo")[vcol].transform("sum") * 100
        f = go.Figure()
        for j, o in enumerate(opts):
            gg = g[g[dim] == o].set_index("grupo").reindex(GRUPOS).fillna(0)
            f.add_trace(go.Bar(y=[x.replace(" presencia", "") for x in GRUPOS], x=gg.pct, orientation="h", name=trad[o], marker=dict(color=CAT[j], line=dict(color=CARD, width=2.5)),
                               text=[f"{x:.0f}%" if x >= 7 else "" for x in gg.pct], textposition="inside", insidetextanchor="middle", textfont=dict(color=BG, size=12),
                               hovertemplate="<b>" + trad[o] + "</b><br>%{y} presencia: %{x:.1f}%<extra></extra>"))
        lay(f, h=330, mt=34)
        f.update_layout(barmode="stack")
        f.update_xaxes(range=[0, 100], ticksuffix="%", gridcolor="rgba(0,0,0,0)")
        f.update_yaxes(autorange="reversed", tickfont=dict(color=TEXT, size=12), gridcolor="rgba(0,0,0,0)")
        with colw:
            panel(titulo, f"Porcentaje de {'monto' if vcol == 'ventas' else 'registros'} dentro de cada nivel de presencia", f, f"an_cs_{dim}")
    st.caption("Describen el archivo de ventas, no a los clientes de Walmart. Las pruebas de chi-cuadrado usan el número de registros en cada celda.")

# ───────────────────────── 4. evolución anual ─────────────────────────
with tab4:
    an = S["anual"]
    anios = sorted(an)
    mx, mn = max(anios, key=lambda y: an[y][2]), min(anios, key=lambda y: an[y][2])
    rr = [an[y][1] for y in anios]
    st.markdown(
        f'<div class="lead" style="font-size:1.35rem">El archivo suma más ventas en {mx} y menos en {mn}, y la asociación con las tiendas aparece todos los años '
        f'(ρ entre {min(rr):.2f} y {max(rr):.2f}).</div>'
        '<div class="note">Los años son simulados: las ventas originales son de 2012 a 2015 y se desplazaron diez años. Esta lectura describe el archivo, no ventas reales de 2022 a 2025.</div>',
        unsafe_allow_html=True)
    st.write("")
    sub = cubo.merge(est[["state_abbr", "grupo"]], on="state_abbr")
    sub = sub[sub.grupo.isin(GRUPOS)]
    g = sub.groupby(["anio", "grupo"]).ventas.sum().reset_index()
    e1, e2 = st.columns([1.4, 1], gap="medium")
    with e1:
        f = go.Figure()
        for gname in GRUPOS:
            s = g[g.grupo == gname].set_index("anio").reindex(anios).ventas.fillna(0)
            f.add_trace(go.Scatter(x=[str(x) for x in anios], y=s.values, mode="lines+markers", name=gname, line=dict(color=GCOL[gname], width=2.5),
                                   marker=dict(size=9, color=GCOL[gname], line=dict(color=CARD, width=2)), hovertemplate="%{x}: $%{y:,.0f}<extra>" + gname + "</extra>"))
        lay(f, h=370, mt=30)
        f.update_yaxes(tickprefix="$", tickformat="~s", rangemode="tozero")
        f.update_xaxes(type="category")
        f.update_layout(hovermode="x unified")
        panel("Ventas por año y nivel de presencia", "Años simulados (+10 sobre 2012-2015)", f, "an_ev1")
    with e2:
        tt = [an[y][2] for y in anios]
        f2 = go.Figure(go.Bar(x=[str(x) for x in anios], y=tt, marker=dict(color=ACCENT, cornerradius=5), text=[f"${v / 1e6:.2f} M" for v in tt], textposition="outside",
                              textfont=dict(color=TEXT, size=12), cliponaxis=False, hovertemplate="%{x}: $%{y:,.0f}<extra></extra>"))
        lay(f2, h=370, legend=False, mt=30)
        f2.update_yaxes(tickprefix="$", tickformat="~s", rangemode="tozero")
        panel("Ventas totales por año", "USD, todos los estados con ventas", f2, "an_ev2")
    ta = pd.DataFrame({"Año (simulado)": [str(y) for y in anios], "Estados con ventas": [str(an[y][0]) for y in anios],
                       "Ventas": [usd(an[y][2]) for y in anios], "ρ tiendas y ventas": [sgn(an[y][1], 3) for y in anios]})
    tabla_html(ta, num=("Estados con ventas", "Ventas", "ρ tiendas y ventas"), primera=True)
