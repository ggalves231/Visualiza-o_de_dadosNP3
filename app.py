"""Planeta em Alerta: dashboard de storytelling sobre emissões de CO₂ e aquecimento global.

Trabalho NP3, Visualização de Dados (Unichristus, 2026.2).
Executar localmente:  python app.py   (abre em http://127.0.0.1:8050)
"""
import dash_bootstrap_components as dbc
import pandas as pd
from dash import Dash, Input, Output, State, callback, clientside_callback, ctx, dash_table, dcc, html, no_update

from dash.dash_table.Format import Format, Group, Scheme

import dados
import layout
from graficos import figuras

app = Dash(
    __name__,
    title="Planeta em Alerta | CO₂ e aquecimento global",
    external_stylesheets=[
        dbc.themes.BOOTSTRAP,
        dbc.icons.BOOTSTRAP,
        "https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap",
    ],
    meta_tags=[{"name": "viewport", "content": "width=device-width, initial-scale=1"},
               {"name": "description", "content": "Storytelling com dados sobre emissões de CO₂ e aquecimento global."}],
)
server = app.server
app.layout = layout.montar()

ISO_PAIS = dados.iso_para_pais()
MAX_COMPARACAO = 6


# ---------------- Tema claro/escuro ----------------
@callback(Output("tema", "data"), Input("tema-switch", "value"))
def definir_tema(escuro):
    return "escuro" if escuro else "claro"


clientside_callback(
    """
    function(tema) {
        document.documentElement.setAttribute('data-bs-theme', tema === 'escuro' ? 'dark' : 'light');
        return window.dash_clientside.no_update;
    }
    """,
    Output("tema-switch", "className"),
    Input("tema", "data"),
)


# ---------------- Destaques do topo ----------------
@callback(
    Output("kpi-anomalia", "children"), Output("kpi-anomalia-d", "children"),
    Output("kpi-recorde", "children"), Output("kpi-recorde-d", "children"),
    Output("kpi-co2-mundo", "children"), Output("kpi-co2-mundo-d", "children"),
    Output("kpi-brasil-pos", "children"), Output("kpi-brasil-pos-d", "children"),
    Input("tema", "data"),
)
def destaques(_):
    t = dados.temperatura()
    ultimo = t.iloc[-1]
    recorde = t.loc[t["anomalia"].idxmax()]
    mundo = dados.serie("Mundo")
    m_ult = mundo.iloc[-1]
    m_1990 = mundo[mundo["ano"] == 1990].iloc[0]
    var = (m_ult["co2_including_luc"] / m_1990["co2_including_luc"] - 1) * 100
    ano = int(m_ult["ano"])
    pos_luc = dados.posicao("Brasil", "co2_including_luc", ano)
    pos_fossil = dados.posicao("Brasil", "co2", ano)
    return (
        f"+{dados.fmt(ultimo['anomalia'], 2)} °C", "acima da média de 1850–1900",
        str(int(recorde["ano"])), f"+{dados.fmt(recorde['anomalia'], 2)} °C",
        f"{dados.fmt(m_ult['co2_including_luc'] / 1000, 1)} bi t",
        f"{'+' if var >= 0 else ''}{dados.fmt(var, 0)}% em relação a 1990",
        f"{pos_luc}º maior emissor", f"só com combustíveis fósseis, seria o {pos_fossil}º",
    )


# ---------------- Capítulo 1 ----------------
@callback(Output("graf-temp", "figure"), Input("temp-visao", "value"), Input("tema", "data"))
def grafico_temperatura(visao, tema):
    if visao == "linha":
        return figuras.linha_temperatura(tema)
    return figuras.listras_aquecimento(tema)


# ---------------- Capítulo 2: animação ----------------
@callback(
    Output("intervalo-anim", "disabled"), Output("btn-play", "children"), Output("btn-play", "aria-label"),
    Output("mapa-ano", "value", allow_duplicate=True),
    Input("btn-play", "n_clicks"), State("intervalo-anim", "disabled"), State("mapa-ano", "value"),
    prevent_initial_call=True,
)
def alternar_animacao(_, parado, ano):
    if parado:
        inicio = 1900 if ano >= layout.ANO_MAX - 2 else no_update
        return False, html.I(className="bi bi-pause-fill"), "Pausar animação", inicio
    return True, html.I(className="bi bi-play-fill"), "Reproduzir animação ao longo dos anos", no_update


@callback(
    Output("mapa-ano", "value", allow_duplicate=True),
    Output("intervalo-anim", "disabled", allow_duplicate=True),
    Output("btn-play", "children", allow_duplicate=True),
    Input("intervalo-anim", "n_intervals"), State("mapa-ano", "value"),
    prevent_initial_call=True,
)
def avancar_ano(_, ano):
    proximo = ano + 2
    if proximo >= layout.ANO_MAX:
        return layout.ANO_MAX, True, html.I(className="bi bi-play-fill")
    return proximo, no_update, no_update


# ---------------- Capítulo 2: mapa e ranking ----------------
@callback(
    Output("graf-mapa", "figure"), Output("graf-ranking", "figure"), Output("ranking-titulo", "children"),
    Input("mapa-metrica", "value"), Input("mapa-ano", "value"), Input("pais-sel", "value"), Input("tema", "data"),
)
def mapa_e_ranking(metrica, ano, pais, tema):
    coluna, rotulo, unidade, _ = dados.METRICAS[metrica]
    ano = min(ano, dados.ultimo_ano_com(coluna))  # algumas métricas terminam um ano antes
    titulo = f"Top 10 em {ano}: {rotulo} ({unidade})"
    return (figuras.mapa(metrica, ano, tema, pais),
            figuras.barras_ranking(metrica, ano, tema, pais),
            titulo)


@callback(
    Output("pais-sel", "value"),
    Input("graf-mapa", "clickData"), Input("graf-ranking", "clickData"),
    prevent_initial_call=True,
)
def selecionar_pais(clique_mapa, clique_rank):
    if ctx.triggered_id == "graf-mapa" and clique_mapa:
        iso = clique_mapa["points"][0].get("location")
        return ISO_PAIS.get(iso, no_update)
    if ctx.triggered_id == "graf-ranking" and clique_rank:
        return clique_rank["points"][0].get("customdata", no_update)
    return no_update


# ---------------- Capítulo 3: país ----------------
@callback(
    Output("graf-fontes", "figure"),
    Output("kpi-p-total", "children"), Output("kpi-p-total-d", "children"),
    Output("kpi-p-pc", "children"), Output("kpi-p-pc-d", "children"),
    Output("kpi-p-share", "children"), Output("kpi-p-share-d", "children"),
    Output("kpi-p-temp", "children"), Output("kpi-p-temp-d", "children"),
    Output("narrativa-pais", "children"),
    Input("pais-sel", "value"), Input("periodo-pais", "value"), Input("tema", "data"),
)
def analise_pais(pais, periodo, tema):
    fig = figuras.barras_fontes(pais, periodo[0], periodo[1], tema)
    df = dados.serie(pais)
    df = df[df["ano"] <= periodo[1]]
    if df.empty:
        return (fig, *(["—"] * 8), "Sem dados para este país no período.")
    u = df.dropna(subset=["co2"]).iloc[-1] if df["co2"].notna().any() else df.iloc[-1]
    ano = int(u["ano"])
    temp = df.dropna(subset=["temperature_change_from_ghg"])
    temp_txt = f"{dados.fmt(temp.iloc[-1]['temperature_change_from_ghg'], 3)} °C" if not temp.empty else "—"
    temp_d = f"{dados.fmt_pct(temp.iloc[-1]['share_of_temperature_change_from_ghg'])} do aquecimento" if not temp.empty else ""
    total = u["co2_including_luc"] if pd.notna(u["co2_including_luc"]) else u["co2"]
    pc = u["co2_including_luc_per_capita"] if pd.notna(u["co2_including_luc_per_capita"]) else u["co2_per_capita"]
    mundo_pc = dados.serie("Mundo")
    mundo_pc = mundo_pc.loc[mundo_pc["ano"] == ano, "co2_including_luc_per_capita"]
    pc_d = f"média mundial: {dados.fmt(mundo_pc.iloc[0], 1)} t" if not mundo_pc.empty else ""
    share = u["share_global_co2_including_luc"] if pd.notna(u["share_global_co2_including_luc"]) else u["share_global_co2"]
    acum = u["share_global_cumulative_co2_including_luc"]

    return (
        fig,
        f"{dados.fmt(total, 0)} Mt", f"em {ano}",
        f"{dados.fmt(pc, 1)} t", pc_d,
        dados.fmt_pct(share), f"{dados.fmt_pct(acum)} do acumulado histórico" if pd.notna(acum) else "",
        temp_txt, temp_d,
        narrativa(pais, u, ano),
    )


def narrativa(pais: str, u: pd.Series, ano: int):
    fossil = u["co2"]
    luc = u["land_use_change_co2"]
    total = u["co2_including_luc"]
    partes = [html.Strong(f"{pais} em {ano}: ")]
    if pd.notna(fossil):
        partes.append(f"foram {dados.fmt(fossil, 0)} milhões de toneladas de CO₂ vindas de combustíveis fósseis "
                      f"e indústria. ")
    if pd.notna(luc) and pd.notna(total) and total > 0:
        fatia = luc / total * 100
        if fatia >= 40:
            partes.append(html.Span([f"Somando desmatamento e uso da terra, o total chega a {dados.fmt(total, 0)} Mt, "
                                     f"e ", html.Strong(f"{dados.fmt(fatia, 0)}% vêm do uso da terra"),
                                     ", o que torna a floresta o centro do problema."]))
        elif luc < 0:
            partes.append(f"A vegetação do país absorveu {dados.fmt(-luc, 0)} Mt a mais do que emitiu, "
                          f"reduzindo o saldo para {dados.fmt(total, 0)} Mt.")
        else:
            partes.append(f"O uso da terra responde por {dados.fmt(fatia, 0)}% do total de "
                          f"{dados.fmt(total, 0)} Mt; a maior parte vem da energia.")
    if u.get("tipo") == "país":
        p1 = dados.posicao(pais, "co2", ano)
        p2 = dados.posicao(pais, "co2_including_luc", ano)
        if p1 and p2 and p1 != p2:
            partes.append(f" No ranking mundial, o país passa da {p1}ª para a {p2}ª posição quando o uso da terra entra na conta.")
        elif p1:
            partes.append(f" É o {p1}º maior emissor de CO₂ fóssil do mundo.")
    return partes


@callback(
    Output("download-csv", "data"),
    Input("btn-csv", "n_clicks"), State("pais-sel", "value"), State("periodo-pais", "value"),
    prevent_initial_call=True,
)
def baixar_csv(_, pais, periodo):
    df = dados.serie(pais)
    df = df[df["ano"].between(*periodo)]
    colunas = ["pais", "ano", "population", "co2", "co2_per_capita", "co2_including_luc",
               "co2_including_luc_per_capita"] + [c for c, _ in dados.FONTES]
    slug = dados._chave_ordem(pais).replace(" ", "_").replace("(", "").replace(")", "")
    nome = f"emissoes_{slug}_{periodo[0]}_{periodo[1]}.csv"
    return dcc.send_data_frame(df[colunas].to_csv, nome, index=False, sep=";", decimal=",")


# ---------------- Capítulo 4: comparação ----------------
@callback(
    Output("comp-paises", "value"), Output("mapa-cores", "data"),
    Input("comp-paises", "value"), State("mapa-cores", "data"),
)
def limitar_e_colorir(selecao, mapa_cores):
    """Limita a seleção e fixa a cor de cada país: a cor segue o país, nunca a posição na lista."""
    selecao = (selecao or [])[:MAX_COMPARACAO]
    mapa_cores = {p: i for p, i in (mapa_cores or {}).items() if p in selecao}
    livres = [i for i in range(MAX_COMPARACAO) if i not in mapa_cores.values()]
    for p in selecao:
        if p not in mapa_cores:
            mapa_cores[p] = livres.pop(0)
    return selecao, mapa_cores


@callback(
    Output("graf-comp", "figure"), Output("tabela-comp", "children"),
    Input("comp-paises", "value"), Input("mapa-cores", "data"), Input("comp-metrica", "value"),
    Input("comp-periodo", "value"), Input("tema", "data"),
)
def comparacao(selecao, mapa_cores, metrica, periodo, tema):
    fig = figuras.linhas_comparacao(selecao or [], mapa_cores or {}, metrica, periodo[0], periodo[1], tema)
    coluna, rotulo, unidade, casas = dados.METRICAS[metrica]
    if not selecao:
        return fig, html.P("Nenhum país selecionado.")
    linhas = []
    for p in selecao:
        s = dados.serie(p)
        s = s[s["ano"].between(*periodo)][["ano", coluna]].dropna()
        linhas.append(s.assign(pais=p))
    tab = pd.concat(linhas).pivot_table(index="ano", columns="pais", values=coluna).reset_index()
    tab = tab.sort_values("ano", ascending=False)
    return fig, dash_table.DataTable(
        data=tab.round(casas).to_dict("records"),
        columns=[{"name": "Ano", "id": "ano"}] + [
            {"name": f"{p} ({unidade})", "id": p, "type": "numeric",
             "format": Format(precision=casas, scheme=Scheme.fixed, group=Group.yes,
                              decimal_delimiter=",", group_delimiter=".")}
            for p in selecao if p in tab.columns],
        page_size=12, sort_action="native", style_as_list_view=True,
        style_table={"overflowX": "auto"},
        style_header={"fontWeight": 600, "backgroundColor": "var(--bs-tertiary-bg)", "color": "var(--bs-body-color)"},
        style_cell={"fontFamily": "Inter, sans-serif", "padding": "6px 10px", "textAlign": "right",
                    "backgroundColor": "var(--bs-body-bg)", "color": "var(--bs-body-color)",
                    "border": "1px solid var(--bs-border-color)"},
    )


@callback(
    Output("collapse-tabela", "is_open"), Output("btn-tabela", "aria-expanded"),
    Input("btn-tabela", "n_clicks"), State("collapse-tabela", "is_open"),
    prevent_initial_call=True,
)
def alternar_tabela(_, aberto):
    return not aberto, str(not aberto).lower()


if __name__ == "__main__":
    app.run(debug=True)
