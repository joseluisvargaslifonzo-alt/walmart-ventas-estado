"""Análisis: los resultados del informe sobre los 48 estados con ventas, sin filtros."""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from common import (ACCENT, BG, CARD, CAT, CAT_ES, CFG, GCOL, GRUPOS, SEG_ES, TEXT, cargar, fig_dispersion, fig_rho, fuerza, lay, logticks,
                    pfmt, resumen, sgn, tabla_estados, tabla_html, usd)

est, cubo = cargar()
S = resumen()
df = tabla_estados(est, cubo)
a = df[df.registros > 0].copy()
G = S["grupos"]

st.markdown('<div class="page-h sm">El análisis, paso a paso</div>'
            '<div class="sub">Una conclusión por pestaña. Las pruebas estadísticas están en los desplegables.</div>', unsafe_allow_html=True)

tab1, tab2, tab3, tab4 = st.tabs(["Tiendas, población y ventas", "Pocas, medias y muchas tiendas", "Qué se vende y a quién", "Año por año"])


def panel(titulo, fig, key, sub=""):
    with st.container(border=True):
        st.markdown(f'<div class="sec">{titulo}</div>' + (f'<div class="sec-s">{sub}</div>' if sub else ""), unsafe_allow_html=True)
        st.plotly_chart(fig, theme=None, key=key, config=CFG, width="stretch")


def lead(t):
    st.markdown(f'<div class="lead" style="font-size:1.35rem">{t}</div>', unsafe_allow_html=True)


# ───────────────────────── 1. tiendas, población y ventas ─────────────────────────
with tab1:
    lead("Los estados con más tiendas venden más, pero es porque tienen más habitantes. Al igualar la población, la relación desaparece.")
    st.write("")
    r1a, r1b = st.columns(2, gap="medium")
    with r1a:
        panel("Más tiendas, más ventas", fig_dispersion(a, "n_tiendas", "ventas", "Tiendas", "Ventas (USD)", rho=S["rho"], lab_by="ventas"), "an_sc1")
    with r1b:
        panel("Más habitantes, más tiendas", fig_dispersion(a, "poblacion_2020", "n_tiendas", "Habitantes (2020)", "Tiendas", rho=S["rho_pt"], lab_by="poblacion_2020"), "an_sc2")
    r2a, r2b = st.columns(2, gap="medium")
    with r2a:
        panel("Más habitantes, más ventas", fig_dispersion(a, "poblacion_2020", "ventas", "Habitantes (2020)", "Ventas (USD)", rho=S["rho_pv"], lab_by="poblacion_2020"), "an_sc3")
    with r2b:
        panel("Al igualar la población, la relación desaparece", fig_rho(S, h=380), "an_rho")
    st.caption("Cada punto es un estado.")

    with st.expander("Ver las pruebas estadísticas"):
        st.markdown(
            "La relación va de −1 a 1 (correlación de Spearman, ρ). El margen de error (IC 95 %) es el rango donde estaría la relación real. "
            "Un valor p menor a 0.05 indica que es poco probable que sea casualidad.")
        tabla = pd.DataFrame([
            ("Tiendas y ventas", S["rho"], f"{S['rho_ci'][0]:.2f} a {S['rho_ci'][1]:.2f}", pfmt(S["p_rho"]), "Relación fuerte"),
            ("Tiendas y ventas por tienda", S["rho_vpt"], f"{S['rho_vpt_ci'][0]:.2f} a {S['rho_vpt_ci'][1]:.2f}".replace("-", "−"), pfmt(S["p_vpt"]),
             "Con más tiendas, cada una vende menos"),
            ("Habitantes y tiendas", S["rho_pt"], "", pfmt(S["p_pt"]), "Los estados grandes tienen más tiendas"),
            ("Habitantes y ventas", S["rho_pv"], "", pfmt(S["p_pv"]), "Los estados grandes venden más"),
            ("Tiendas y ventas, sin el efecto de la población", S["rp"], "", pfmt(S["p_rp"]), "No queda relación"),
            ("Tiendas por habitante y ventas por habitante", S["rho_pc"], "", pfmt(S["p_pc"]), "No hay relación")],
            columns=["Comparación", "Relación (ρ)", "Margen de error", "p", "Lectura"])
        tabla["Relación (ρ)"] = tabla["Relación (ρ)"].map(lambda v: sgn(v, 3))
        tabla_html(tabla, num=("Relación (ρ)",), primera=True)
        st.caption(
            f"Se mantiene con otras formas de medir: Kendall da {S['tau']:.2f}; quitando un estado a la vez queda entre {S['loo'][0]:.2f} y {S['loo'][1]:.2f}; "
            f"con la ganancia da {S['rho_gan']:.2f}. Los márgenes de error usan 5,000 remuestreos. Se eligió Spearman y no Pearson porque los datos no siguen una curva normal "
            f"(Shapiro-Wilk, p < 0.001).")

# ───────────────────────── 2. pocas, medias y muchas tiendas ─────────────────────────
with tab2:
    lead("Los estados con pocas tiendas venden mucho menos que los demás. Entre los de presencia media y alta casi no hay diferencia.")
    st.write("")
    p1, p2 = st.columns([1.25, 1], gap="medium")
    with p1:
        f = go.Figure()
        for g in GRUPOS:
            s = a[a.grupo == g]
            etq = f"{g.replace(' presencia', '')}<br>{G['min'][g]} a {G['max'][g]} tiendas"
            f.add_trace(go.Box(y=s.ventas, x=[etq] * len(s), name=g, boxpoints="all", jitter=0.55, pointpos=0,
                               marker=dict(color=GCOL[g], size=8, line=dict(color=CARD, width=1)), line=dict(color=GCOL[g], width=1.6),
                               fillcolor="rgba(0,0,0,0)", text=s.state_name, hovertemplate="<b>%{text}</b><br>Ventas: $%{y:,.0f}<extra></extra>", showlegend=False))
        lay(f, h=400, legend=False, mt=10)
        f.update_yaxes(title="Ventas por estado (USD)", **logticks(a.ventas, "$"))
        f.update_xaxes(tickfont=dict(color=TEXT, size=12))
        panel("El gran salto está entre baja y media presencia", f, "an_box", "Cada punto es un estado")
    with p2:
        fv = go.Figure(go.Bar(x=[g.replace(" presencia", "") for g in GRUPOS], y=G.mediana_vpt, marker=dict(color=[GCOL[g] for g in GRUPOS], cornerradius=5),
                              text=[usd(v) for v in G.mediana_vpt], textposition="outside", cliponaxis=False, textfont=dict(color=TEXT, size=12),
                              hovertemplate="%{x}: $%{y:,.0f} por tienda<extra></extra>"))
        lay(fv, h=400, legend=False, mt=20)
        fv.update_yaxes(tickprefix="$", tickformat="~s", rangemode="tozero")
        panel("Por tienda, se vende menos donde hay muchas", fv, "an_vpt", "Ventas por tienda, estado típico")

    st.write("")
    with st.expander("Ver la tabla y las pruebas estadísticas"):
        tg = pd.DataFrame({"Grupo": list(GRUPOS), "Tiendas por estado": [f"{G['min'][g]} a {G['max'][g]}" for g in GRUPOS],
                           "Tiendas (total)": [f"{v:,}" for v in G.tiendas], "Ventas (total)": [usd(v) for v in G.ventas],
                           "Ventas, estado típico": [usd(v) for v in G.mediana], "Número de ventas": [f"{v:,}" for v in G.registros]})
        tabla_html(tg, num=("Tiendas (total)", "Ventas (total)", "Ventas, estado típico", "Número de ventas"), primera=True)
        st.markdown(
            f"**¿Hay diferencias entre los tres grupos?** Kruskal-Wallis: H = {S['kw_H']:.2f} ({pfmt(S['kw_p'])}), efecto grande (η²<sub>H</sub> = {S['eta2']:.2f}). "
            f"En ventas por tienda: H = {S['kw_vpt_H']:.2f} ({pfmt(S['kw_vpt_p'])}).\n\n"
            "**¿Cuáles se diferencian?** Comparación de a pares (Mann-Whitney, con corrección de Bonferroni):", unsafe_allow_html=True)
        tp = pd.DataFrame([(f"{x.replace(' presencia', '')} frente a {y.replace(' presencia', '')}", int(u), pfmt(p), pfmt(pb) if pb < 1 else "p = 1.000")
                           for x, y, u, p, pb in S["pares"]], columns=["Comparación", "U", "p", "p corregido"])
        tabla_html(tp, num=("U",), primera=True)
        st.caption("Los estados con más tiendas son también los más poblados: estas diferencias no separan el efecto del tamaño.")

# ───────────────────────── 3. qué se vende y a quién ─────────────────────────
with tab3:
    chi_c, chi_s = S["chi_cat"], S["chi_seg"]
    lead("Lo que se vende casi no cambia según las tiendas del estado. Quién compra cambia un poco, pero muy poco.")
    st.write("")
    medida = st.segmented_control("Medir por", ["Monto de ventas", "Número de ventas"], default="Monto de ventas", key="medida") or "Monto de ventas"
    vcol = "ventas" if medida == "Monto de ventas" else "registros"
    sub = cubo.merge(est[["state_abbr", "grupo"]], on="state_abbr")
    sub = sub[sub.grupo.isin(GRUPOS)]
    t1, t2 = st.columns(2, gap="medium")
    for colw, dim, titulo, opts, trad in ((t1, "product_category", "Los productos casi no cambian", sorted(cubo.product_category.unique()), CAT_ES),
                                          (t2, "customer_segment", "Los clientes cambian muy poco", sorted(cubo.customer_segment.unique()), SEG_ES)):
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
            panel(titulo, f, f"an_cs_{dim}", "Porcentaje dentro de cada grupo")
    st.caption("Describe el archivo de ventas, no a los clientes de Walmart.")

    with st.expander("Ver las pruebas estadísticas"):
        st.markdown(
            "El chi-cuadrado (χ²) revisa si la mezcla cambia entre los tres grupos. El tamaño del efecto (V de Cramér) va de 0 a 1: cerca de 0, la diferencia es mínima.\n\n"
            f"- **Producto:** χ²({chi_c[1]}) = {chi_c[0]:.2f}, {pfmt(chi_c[2])}, V = {chi_c[3]:.3f}. Diferencia casi nula.\n"
            f"- **Cliente:** χ²({chi_s[1]}) = {chi_s[0]:.2f}, {pfmt(chi_s[2])}, V = {chi_s[3]:.3f}. Clara, pero muy pequeña.\n\n"
            "La prueba trata cada venta como independiente, aunque varias son del mismo estado. Por eso la diferencia por cliente es descriptiva, no un hallazgo firme.")

# ───────────────────────── 4. año por año ─────────────────────────
with tab4:
    an = S["anual"]
    anios = sorted(an)
    mx, mn = max(anios, key=lambda y: an[y][2]), min(anios, key=lambda y: an[y][2])
    rr = [an[y][1] for y in anios]
    lead(f"Se vende más en {mx} y menos en {mn}. La relación entre tiendas y ventas aparece todos los años, entre {min(rr):.2f} y {max(rr):.2f}.")
    st.markdown('<div class="note">Años simulados: las ventas son de 2012 a 2015 y movimos las fechas diez años.</div>', unsafe_allow_html=True)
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
        panel("Ventas por año, según presencia de tiendas", f, "an_ev1")
    with e2:
        tt = [an[y][2] for y in anios]
        f2 = go.Figure(go.Bar(x=[str(x) for x in anios], y=tt, marker=dict(color=ACCENT, cornerradius=5), text=[f"${v / 1e6:.2f} M" for v in tt], textposition="outside",
                              textfont=dict(color=TEXT, size=12), cliponaxis=False, hovertemplate="%{x}: $%{y:,.0f}<extra></extra>"))
        lay(f2, h=370, legend=False, mt=30)
        f2.update_yaxes(tickprefix="$", tickformat="~s", rangemode="tozero")
        panel("Ventas totales por año", f2, "an_ev2")
    st.write("")
    with st.expander("Ver la tabla"):
        ta = pd.DataFrame({"Año (simulado)": [str(y) for y in anios], "Estados con ventas": [str(an[y][0]) for y in anios],
                           "Ventas": [usd(an[y][2]) for y in anios], "Relación tiendas y ventas": [sgn(an[y][1], 3) for y in anios]})
        tabla_html(ta, num=("Estados con ventas", "Ventas", "Relación tiendas y ventas"), primera=True)
