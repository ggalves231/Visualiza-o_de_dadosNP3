"""Funções que constroem cada figura do dashboard (camada de visualização)."""
import pandas as pd
import plotly.graph_objects as go

import dados
from graficos.tema import cores, escala, layout_base

VAZIO_MSG = "Sem dados para esta seleção"


def figura_vazia(tema: str, msg: str = VAZIO_MSG) -> go.Figure:
    c = cores(tema)
    fig = go.Figure()
    fig.update_layout(**layout_base(tema))
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    fig.add_annotation(text=msg, showarrow=False, font=dict(color=c["texto2"], size=14))
    return fig


# ---------------- Capítulo 1: temperatura ----------------
def listras_aquecimento(tema: str) -> go.Figure:
    c = cores(tema)
    t = dados.temperatura()
    fig = go.Figure(go.Heatmap(
        x=t["ano"], y=[0] * len(t), z=t["anomalia"],
        colorscale=escala(c["divergente"]), zmid=0, zmin=-1.6, zmax=1.6,
        xgap=0, showscale=True,
        colorbar=dict(title=dict(text="°C", side="top"), thickness=10, len=0.9,
                      tickfont=dict(color=c["texto2"]), outlinewidth=0),
        hovertemplate="<b>%{x}</b><br>%{z:+.2f} °C acima de 1850–1900<extra></extra>",
    ))
    fig.update_layout(**layout_base(tema, margin=dict(l=8, r=8, t=8, b=30)))
    fig.update_yaxes(visible=False)
    fig.update_xaxes(showline=False, ticks="")
    return fig


def linha_temperatura(tema: str) -> go.Figure:
    c = cores(tema)
    t = dados.temperatura()
    media = t["anomalia"].rolling(10, center=True, min_periods=5).mean()
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=t["ano"], y=t["anomalia"], name="Anomalia anual",
        marker=dict(color=[c["categorica"][7] if v > 0 else c["categorica"][0] for v in t["anomalia"]],
                    line=dict(width=0)),
        opacity=0.55,
        hovertemplate="<b>%{x}</b><br>%{y:+.2f} °C<extra></extra>",
    ))
    fig.add_trace(go.Scatter(
        x=t["ano"], y=media, name="Média móvel de 10 anos", mode="lines",
        line=dict(color=c["texto"], width=2),
        hovertemplate="Média de 10 anos: %{y:+.2f} °C<extra></extra>",
    ))
    fig.add_hline(y=1.5, line=dict(color=c["destaque"], width=1.5, dash="dash"))
    fig.add_annotation(x=t["ano"].min(), y=1.5, xanchor="left", yanchor="bottom",
                       text="Limite de 1,5 °C do Acordo de Paris", showarrow=False,
                       font=dict(color=c["destaque"], size=12))
    fig.update_layout(**layout_base(tema, hovermode="x unified", bargap=0.1,
                                    margin=dict(l=8, r=8, t=30, b=8)))
    fig.update_yaxes(title_text="°C acima da média de 1850–1900", ticksuffix=" °C",
                     zeroline=True, zerolinecolor=c["eixo"])
    return fig


# ---------------- Capítulo 2: mapa e ranking ----------------
def mapa(metrica: str, ano: int, tema: str, selecionado: str | None) -> go.Figure:
    c = cores(tema)
    coluna, rotulo, unidade, casas = dados.METRICAS[metrica]
    df = dados.ranking(coluna, ano)
    if df.empty:
        return figura_vazia(tema)
    teto = max(df[coluna].quantile(0.95), 1e-6)
    fig = go.Figure(go.Choropleth(
        locations=df["iso3"], z=df[coluna].clip(lower=0), text=df["pais"],
        customdata=df[[coluna, "posicao"]],
        colorscale=escala(c["sequencial"]), zmin=0, zmax=teto,
        marker_line_color=c["superficie"], marker_line_width=0.4,
        colorbar=dict(title=dict(text=unidade, side="top"), thickness=10, len=0.75,
                      tickfont=dict(color=c["texto2"]), outlinewidth=0,
                      x=0.0, xanchor="left", y=0.0, yanchor="bottom", orientation="h"),
        hovertemplate=("<b>%{text}</b><br>" + rotulo + ": %{customdata[0]:,." + str(casas) +
                       "f} " + unidade + "<br>Posição no ranking: %{customdata[1]}º<extra></extra>"),
    ))
    if selecionado:
        sel = df[df["pais"] == selecionado]
        if not sel.empty:
            fig.add_trace(go.Choropleth(
                locations=sel["iso3"], z=[1], showscale=False,
                colorscale=[[0, "rgba(0,0,0,0)"], [1, "rgba(0,0,0,0)"]],
                marker_line_color=c["texto"], marker_line_width=2, hoverinfo="skip",
            ))
    fig.update_geos(showframe=False, showcoastlines=False, projection_type="natural earth",
                    bgcolor=c["superficie"], showland=True, landcolor=c["grade"],
                    lataxis_range=[-58, 85], domain=dict(x=[0, 1], y=[0.14, 1]))
    fig.update_layout(**layout_base(tema, margin=dict(l=0, r=0, t=0, b=0), dragmode=False))
    return fig


def barras_ranking(metrica: str, ano: int, tema: str, selecionado: str | None, n: int = 10) -> go.Figure:
    c = cores(tema)
    coluna, rotulo, unidade, casas = dados.METRICAS[metrica]
    df = dados.ranking(coluna, ano)
    if df.empty:
        return figura_vazia(tema)
    top = df.head(n)
    if selecionado and selecionado not in top["pais"].values:
        extra = df[df["pais"] == selecionado]
        top = pd.concat([top, extra])
    top = top.iloc[::-1]
    base = c["sequencial"][5] if tema == "claro" else c["sequencial"][5]
    cor = [c["categorica"][0] if p == selecionado else base for p in top["pais"]]
    rotulos = [f"{int(pos)}º  {p}" for p, pos in zip(top["pais"], top["posicao"])]
    fig = go.Figure(go.Bar(
        x=top[coluna], y=rotulos, orientation="h",
        marker=dict(color=cor, line=dict(width=0), cornerradius=4),
        text=[dados.fmt(v, casas) for v in top[coluna]], textposition="outside",
        textfont=dict(color=c["texto2"], size=12), cliponaxis=False,
        customdata=top["pais"],
        hovertemplate="<b>%{customdata}</b><br>%{x:,." + str(casas) + "f} " + unidade + "<extra></extra>",
    ))
    fig.update_layout(**layout_base(tema, bargap=0.25, margin=dict(l=8, r=48, t=8, b=8)))
    fig.update_xaxes(visible=False)
    fig.update_yaxes(gridcolor="rgba(0,0,0,0)", tickfont=dict(color=c["texto"], size=12), linecolor="rgba(0,0,0,0)")
    return fig


# ---------------- Capítulo 3: fontes de emissão do país ----------------
def barras_fontes(pais: str, ano_ini: int, ano_fim: int, tema: str) -> go.Figure:
    c = cores(tema)
    df = dados.serie(pais)
    df = df[df["ano"].between(ano_ini, ano_fim)]
    if df.empty or df[[f for f, _ in dados.FONTES]].isna().all().all():
        return figura_vazia(tema)
    fig = go.Figure()
    for i, (col, nome) in enumerate(dados.FONTES):
        if df[col].notna().any():
            fig.add_trace(go.Bar(
                x=df["ano"], y=df[col], name=nome,
                marker=dict(color=c["categorica"][i], line=dict(width=0)),
                hovertemplate=nome + ": %{y:,.1f} Mt<extra></extra>",
            ))
    total = df["co2_including_luc"].where(df["co2_including_luc"].notna(), df["co2"])
    fig.add_trace(go.Scatter(
        x=df["ano"], y=total, name="Total líquido", mode="lines",
        line=dict(color=c["texto"], width=2),
        hovertemplate="<b>Total líquido: %{y:,.1f} Mt</b><extra></extra>",
    ))
    fig.update_layout(**layout_base(tema, barmode="relative", bargap=0.08,
                                    hovermode="x unified", margin=dict(l=8, r=8, t=40, b=8)))
    fig.update_yaxes(title_text="Milhões de toneladas de CO₂ (Mt)", zeroline=True, tickformat=",.0f",
                     zerolinecolor=c["eixo"])
    return fig


# ---------------- Capítulo 4: comparação entre países ----------------
def linhas_comparacao(selecao: list[str], cores_pais: dict, metrica: str,
                      ano_ini: int, ano_fim: int, tema: str) -> go.Figure:
    c = cores(tema)
    coluna, rotulo, unidade, casas = dados.METRICAS[metrica]
    if not selecao:
        return figura_vazia(tema, "Escolha ao menos um país ou região")
    fig = go.Figure()
    finais = []
    for pais in selecao:
        df = dados.serie(pais)
        df = df[df["ano"].between(ano_ini, ano_fim)].dropna(subset=[coluna])
        if df.empty:
            continue
        cor = c["categorica"][cores_pais.get(pais, 0) % 8]
        fig.add_trace(go.Scatter(
            x=df["ano"], y=df[coluna], name=pais, mode="lines",
            line=dict(color=cor, width=2),
            hovertemplate=pais + ": %{y:,." + str(casas) + "f} " + unidade + "<extra></extra>",
        ))
        finais.append((pais, df["ano"].iloc[-1], df[coluna].iloc[-1], cor))
    if not finais:
        return figura_vazia(tema)
    margem_dir = 8
    if len(finais) <= 4:
        margem_dir = 120
        for pais, x, y, cor in finais:
            fig.add_trace(go.Scatter(x=[x], y=[y], mode="markers", showlegend=False,
                                     marker=dict(color=cor, size=8, line=dict(color=c["superficie"], width=2)),
                                     hoverinfo="skip"))
        for pais, x, y, cor in _afastar_rotulos(finais):
            fig.add_annotation(x=x, y=y, text=f"<b>{pais}</b>", xanchor="left", xshift=8,
                               showarrow=False, font=dict(color=c["texto"], size=12))
    fig.update_layout(**layout_base(tema, hovermode="x unified", showlegend=len(finais) > 1,
                                    margin=dict(l=8, r=margem_dir, t=40, b=8)))
    fig.update_xaxes(range=[ano_ini, ano_fim + 0.5])
    fig.update_yaxes(title_text=f"{rotulo} ({unidade})", rangemode="tozero",
                     tickformat={0: ",.0f", 1: ",.0f", 2: ",.1f"}.get(casas, ",.2f"))
    return fig


def _afastar_rotulos(finais):
    """Evita sobreposição dos rótulos diretos no fim das linhas."""
    ys = [f[2] for f in finais]
    amplitude = (max(ys) - min(ys)) or 1
    minimo = amplitude * 0.07
    ordem = sorted(finais, key=lambda f: f[2])
    ajust = []
    ultimo = None
    for pais, x, y, cor in ordem:
        if ultimo is not None and y - ultimo < minimo:
            y = ultimo + minimo
        ajust.append((pais, x, y, cor))
        ultimo = y
    return ajust
