"""Análisis: los resultados del informe sobre los 48 estados con ventas, sin filtros."""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from common import (ACCENT, BG, CARD, CAT, CAT_ES, CFG, GCOL, GRUPOS, MUTED, SEG_ES, TEXT, cargar, fig_dispersion, fig_rho, fuerza, lay, logticks,
                    pfmt, resumen, sgn, tabla_estados, tabla_html, usd)
from common import alto

est, cubo = cargar()
S = resumen()
df = tabla_estados(est, cubo)
a = df[df.registros > 0].copy()
G = S["grupos"]

st.markdown('<div class="page-h sm">El análisis, paso a paso</div>'
            '<div class="sub">Una conclusión por pestaña. Las pruebas estadísticas están en los desplegables.</div>', unsafe_allow_html=True)

tab1, tab2, tab3, tab4, tab5 = st.tabs(["Tiendas, población y ventas", "Pocas, medias y muchas tiendas", "Qué se vende y a quién", "Año por año", "Dónde abrir una tienda"])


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


# ───────────────────────── 5. dónde abrir una tienda ─────────────────────────
with tab5:
    MIN_REG = 100                                   # ventas mínimas en el archivo para fiarse del promedio de un estado
    q = a.copy()
    q["hab_x_tienda"] = q.poblacion_2020 / q.n_tiendas
    med_h, med_v = q.hab_x_tienda.median(), q.ventas_por_tienda.median()
    q["cuadrante"] = (q.hab_x_tienda > med_h) & (q.ventas_por_tienda > med_v)
    q["cand"] = q.cuadrante & (q.registros >= MIN_REG)
    cand = q[q.cand].sort_values("hab_x_tienda", ascending=False)
    pocos = q[q.cuadrante & ~q.cand].sort_values("hab_x_tienda", ascending=False)
    top = ", ".join(cand.state_name.head(5).tolist()[:-1]) + " y " + cand.state_name.head(5).tolist()[-1]

    lead("Las ventas siguen a la población. Por eso, los estados con muchos habitantes por tienda y tiendas que venden bien son los primeros que conviene estudiar para una tienda nueva.")
    st.markdown('<div class="note">Es una señal para priorizar, no un pronóstico. Con estos datos no se puede medir qué pasaría al abrir una tienda.</div>', unsafe_allow_html=True)
    st.write("")
    st.markdown(
        '<div class="kpis">'
        f'<div class="kpi"><div class="l">Habitantes y ventas</div><div class="v">{S["rho_pv"]:.2f}</div><div class="s">relación fuerte: las ventas siguen a la población</div></div>'
        f'<div class="kpi"><div class="l">Habitantes por tienda</div><div class="v">{med_h:,.0f}</div><div class="s">en el estado típico</div></div>'
        f'<div class="kpi"><div class="l">Estados para estudiar primero</div><div class="v">{len(cand)}<small>de {len(q)}</small></div>'
        f'<div class="s">más personas por tienda y más ventas por tienda que el estado típico, con {MIN_REG} o más ventas en el archivo</div></div>'
        '</div>', unsafe_allow_html=True)
    st.write("")

    d1, d2 = st.columns([1.15, 1], gap="medium")
    with d1:
        f = go.Figure()
        otros = q[~q.cuadrante]
        f.add_trace(go.Scatter(x=otros.hab_x_tienda, y=otros.ventas_por_tienda, mode="markers", name="Otros estados",
                               customdata=otros[["state_name", "n_tiendas", "registros"]].values,
                               hovertemplate="<b>%{customdata[0]}</b><br>Habitantes por tienda: %{x:,.0f}<br>Ventas por tienda: $%{y:,.0f}<br>Tiendas: %{customdata[1]:,}<extra></extra>",
                               marker=dict(size=9, color="#5B7378", line=dict(color=CARD, width=1.2))))
        if len(pocos):
            f.add_trace(go.Scatter(x=pocos.hab_x_tienda, y=pocos.ventas_por_tienda, mode="markers", name=f"Pocas ventas en el archivo (menos de {MIN_REG})",
                                   customdata=pocos[["state_name", "n_tiendas", "registros"]].values,
                                   hovertemplate="<b>%{customdata[0]}</b><br>Habitantes por tienda: %{x:,.0f}<br>Ventas por tienda: $%{y:,.0f}<br>Solo %{customdata[2]:,} ventas en el archivo<extra></extra>",
                                   marker=dict(size=10, symbol="circle-open", color=ACCENT, line=dict(color=ACCENT, width=2))))
        f.add_trace(go.Scatter(x=cand.hab_x_tienda, y=cand.ventas_por_tienda, mode="markers+text", name="Para estudiar primero",
                               text=cand.state_abbr, textposition="top center", textfont=dict(color=TEXT, size=11),
                               customdata=cand[["state_name", "n_tiendas", "registros"]].values,
                               hovertemplate="<b>%{customdata[0]}</b><br>Habitantes por tienda: %{x:,.0f}<br>Ventas por tienda: $%{y:,.0f}<br>Tiendas: %{customdata[1]:,}<extra></extra>",
                               marker=dict(size=13, color=ACCENT, line=dict(color=CARD, width=1.6))))
        f.add_vline(x=med_h, line=dict(color=MUTED, width=1, dash="dot"))
        f.add_hline(y=med_v, line=dict(color=MUTED, width=1, dash="dot"))
        lay(f, h=alto(560), mt=34)
        f.update_xaxes(title="Habitantes por tienda", **logticks(q.hab_x_tienda))
        f.update_yaxes(title="Ventas por tienda (USD)", **logticks(q.ventas_por_tienda, "$"))
        panel("Habitantes por tienda y ventas por tienda", f, "an_dondeabrir",
              "Cada punto es un estado. Las líneas punteadas marcan el estado típico. Arriba a la derecha están los candidatos.")
    with d2:
        with st.container(border=True):
            st.markdown('<div class="sec">Estados para estudiar primero</div><div class="sec-s">De más a menos habitantes por tienda</div>', unsafe_allow_html=True)
            tc = pd.DataFrame({"Estado": cand.state_name.values,
                               "Habitantes por tienda": [f"{v:,.0f}" for v in cand.hab_x_tienda],
                               "Ventas por tienda": [usd(v) for v in cand.ventas_por_tienda],
                               "N.º de ventas": [f"{int(v):,}" for v in cand.registros]})
            tabla_html(tc, num=("Habitantes por tienda", "Ventas por tienda", "N.º de ventas"), primera=True)
    st.write("")
    n1, n2 = st.columns(2, gap="medium")
    with n1:
        with st.container(border=True):
            st.markdown('<div class="sec">Qué muestra</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="cap" style="font-size:.92rem">Las ventas crecen con la población (ρ = {S["rho_pv"]:.2f}). En {top} cada tienda atiende a más personas '
                        f'que la del estado típico y vende más. Son los casos donde más se nota que hay gente sin una tienda cerca, y por eso los primeros que conviene estudiar.</div><div style="height:.4rem"></div>',
                        unsafe_allow_html=True)
    with n2:
        with st.container(border=True):
            st.markdown('<div class="sec">Qué no muestra</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="cap" style="font-size:.92rem">Que una tienda nueva vaya a vender. Al descontar la población, tener más tiendas no se asocia con más ventas '
                        f'(ρ parcial = {sgn(S["rp"], 2)}). Tampoco incluye costos, competencia, permisos ni terreno, y las ventas no están acreditadas como de Walmart.</div><div style="height:.4rem"></div>',
                        unsafe_allow_html=True)

    with st.expander("Cómo se eligieron los estados"):
        nombres_pocos = ", ".join(pocos.state_name.tolist()) if len(pocos) else "ninguno"
        st.markdown(
            f"Un estado entra a la lista si cumple tres condiciones: tiene más habitantes por tienda que el estado típico ({med_h:,.0f}), tiene más ventas por tienda que el estado típico "
            f"({usd(med_v)}) y el archivo trae {MIN_REG} o más ventas suyas. Con menos de {MIN_REG} ventas, el promedio de un estado depende de muy pocos datos. "
            f"Cumplen las dos primeras pero no la tercera: {nombres_pocos}.\n\n"
            "Los habitantes por tienda salen del Censo 2020 y del listado de tiendas de noviembre de 2018. Las ventas son las del archivo, con fechas simuladas. "
            "No se usa la relación entre habitantes por tienda y ventas por tienda como prueba, porque las dos medidas comparten el mismo divisor (las tiendas).")
