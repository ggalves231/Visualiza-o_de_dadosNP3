"""Estrutura visual da página (camada de apresentação)."""
import dash_bootstrap_components as dbc
from dash import dcc, html

import dados

ANO_MIN, ANO_MAX = dados.anos()
PADRAO_COMPARACAO = ["Brasil", "China", "Estados Unidos", "Índia"]

ROTULOS_DROPDOWN = {
    "select_all": "Selecionar todos", "deselect_all": "Limpar todos",
    "selected_count": "{num_selected} selecionados", "search": "Buscar",
    "clear_search": "Limpar busca", "clear_selection": "Limpar seleção",
    "no_options_found": "Nenhuma opção encontrada",
}

OPCOES_METRICA = [{"label": v[1], "value": k} for k, v in dados.METRICAS.items()]
OPCOES_PAISES = (
    [{"label": p, "value": p} for p in dados.lista_paises()]
    + [{"label": f"{r} (região)", "value": r} for r in dados.lista_regioes()]
)


def marcas_anos(inicio: int, fim: int, passo: int) -> dict:
    marcas = {a: str(a) for a in range(inicio, fim + 1, passo)}
    if fim - max(marcas) >= passo * 0.6:
        marcas[fim] = str(fim)
    return marcas


def cartao_kpi(id_valor: str, rotulo: str, id_detalhe: str | None = None) -> dbc.Col:
    filhos = [html.Div(rotulo, className="kpi-rotulo"), html.Div(id=id_valor, className="kpi-valor")]
    if id_detalhe:
        filhos.append(html.Div(id=id_detalhe, className="kpi-detalhe"))
    return dbc.Col(html.Div(filhos, className="kpi"), xs=6, lg=3)


def grafico(id_: str, descricao: str, altura: str = "420px") -> html.Div:
    """Gráfico com descrição acessível para leitores de tela."""
    return html.Div(
        [
            html.P(descricao, className="visually-hidden", id=f"{id_}-desc"),
            dcc.Loading(
                dcc.Graph(id=id_, config={"displaylogo": False, "locale": "pt-BR",
                                          "topojsonURL": "assets/topojson/",
                                          "modeBarButtonsToRemove": ["select2d", "lasso2d"]},
                          style={"height": altura}),
                type="dot", color="#f47230", delay_show=400,
            ),
        ],
        role="figure", **{"aria-describedby": f"{id_}-desc"},
    )


def capitulo(numero: str, titulo: str, texto, conteudo, id_: str) -> html.Section:
    return html.Section(
        [
            html.H2(titulo, className="cap-titulo", id=f"{id_}-t"),
            html.Div(texto, className="cap-texto"),
            html.Div(conteudo, className="cartao"),
        ],
        id=id_, className="capitulo", **{"aria-labelledby": f"{id_}-t"},
    )


def cabecalho() -> html.Header:
    return html.Header(
        dbc.Container(
            [
                html.A("Pular para o conteúdo", href="#conteudo", className="pular"),
                html.Div(
                    [
                        html.Div([html.I(className="bi bi-globe-americas me-2"), "Planeta em Alerta"],
                                 className="marca"),
                        html.Nav(
                            [html.A(t, href=f"#{i}", className="nav-link-cap") for t, i in [
                                ("Aquecimento", "cap1"), ("Quem emite", "cap2"), ("De onde vem", "cap3"),
                                ("Comparar", "cap4")]],
                            className="nav-caps d-none d-lg-flex", **{"aria-label": "Capítulos"},
                        ),
                        html.Div(
                            [
                                html.I(className="bi bi-sun", **{"aria-hidden": "true"}),
                                dbc.Switch(id="tema-switch", value=False, className="mx-2 mb-0",
                                           persistence=True, persistence_type="local",
                                           input_class_name="tema-input", label="Tema escuro",
                                           label_class_name="visually-hidden"),
                                html.I(className="bi bi-moon-stars", **{"aria-hidden": "true"}),
                            ],
                            className="d-flex align-items-center tema-toggle",
                        ),
                    ],
                    className="d-flex align-items-center justify-content-between py-2",
                ),
            ],
            fluid="lg",
        ),
        className="topo",
    )


def heroi() -> html.Div:
    return html.Div(
        dbc.Container(
            [
                html.P("Storytelling com dados · 1850–2025", className="sobretitulo"),
                html.H1(["O planeta está esquentando.", html.Br(), "Quem está aquecendo?"]),
                html.P(
                    "Uma história em quatro capítulos sobre as emissões de dióxido de carbono (CO₂), "
                    "o principal gás responsável pelo aquecimento global, com destaque para o "
                    "papel do Brasil: um país que queima pouco petróleo, mas derruba muita floresta.",
                    className="lead-texto",
                ),
                dbc.Row(
                    [
                        cartao_kpi("kpi-anomalia", "Aquecimento em 2025", "kpi-anomalia-d"),
                        cartao_kpi("kpi-recorde", "Ano mais quente da série", "kpi-recorde-d"),
                        cartao_kpi("kpi-co2-mundo", "CO₂ emitido no mundo em 2025", "kpi-co2-mundo-d"),
                        cartao_kpi("kpi-brasil-pos", "Posição do Brasil (com desmatamento)", "kpi-brasil-pos-d"),
                    ],
                    className="g-3 mt-2",
                ),
            ],
            fluid="lg",
        ),
        className="heroi",
    )


def cap1() -> html.Section:
    return capitulo(
        "1", "O planeta já esquentou quase 1,5 °C",
        [html.P(["Cada faixa abaixo é um ano, de 1850 a 2025. O azul indica anos mais frios que a média "
                 "do período pré-industrial (1850–1900) e o vermelho, anos mais quentes. ",
                 html.Strong("As últimas décadas são as mais vermelhas de todo o registro.")])],
        [
            dbc.RadioItems(id="temp-visao", inline=True, value="listras", className="mb-2 filtro-radio",
                           options=[{"label": "Listras do aquecimento", "value": "listras"},
                                    {"label": "Série anual com média móvel", "value": "linha"}]),
            grafico("graf-temp", "Gráfico da anomalia de temperatura média global de 1850 a 2025, "
                                 "mostrando aumento contínuo a partir de 1980.", "300px"),
            html.P("Fonte: NOAA, Global Component of Climate at a Glance. Anomalia recalculada em relação "
                   "à média de 1850–1900.", className="fonte"),
        ],
        "cap1",
    )


def cap2() -> html.Section:
    return capitulo(
        "2", "Quem emite e quanto",
        [html.P("A resposta muda conforme a régua. No CO₂ emitido hoje por combustíveis fósseis e indústria, "
                "China e Estados Unidos lideram com folga. Na conta histórica, que soma tudo o que cada país "
                "emitiu desde 1850, incluindo o desmatamento, e na contribuição para o aquecimento do planeta, "
                "o Brasil salta do 12º para o 4º lugar, por causa do desmatamento.")],
        [
            dbc.Row(
                [
                    dbc.Col([dbc.Label("Métrica", html_for="mapa-metrica"),
                             dcc.Dropdown(labels=ROTULOS_DROPDOWN, id="mapa-metrica", options=OPCOES_METRICA, value="co2",
                                          clearable=False, persistence="v2", persistence_type="local")],
                            md=5),
                    dbc.Col(
                        [dbc.Label("Ano", html_for="mapa-ano"),
                         html.Div(
                             [
                                 html.Button(html.I(className="bi bi-play-fill"), id="btn-play", n_clicks=0,
                                             className="btn btn-sm btn-primary me-2 btn-play",
                                             **{"aria-label": "Reproduzir animação ao longo dos anos"}),
                                 html.Div(dcc.Slider(id="mapa-ano", min=1900, max=ANO_MAX, step=1, value=ANO_MAX,
                                                     marks=marcas_anos(1900, ANO_MAX, 25),
                                                     tooltip={"placement": "bottom", "always_visible": False}),
                                          className="flex-grow-1"),
                             ],
                             className="d-flex align-items-center"),
                         ],
                        md=7),
                ],
                className="g-3 mb-2 filtros",
            ),
            dcc.Interval(id="intervalo-anim", interval=700, disabled=True),
            dbc.Row(
                [
                    dbc.Col(grafico("graf-mapa", "Mapa-múndi colorido pela métrica de emissão escolhida no ano "
                                                 "selecionado. Cores mais intensas indicam maiores emissões.",
                                    "460px"), lg=8),
                    dbc.Col([html.H3(id="ranking-titulo", className="sub-titulo"),
                             grafico("graf-ranking", "Ranking dos dez países com maiores valores na métrica "
                                                     "escolhida.", "420px")], lg=4),
                ],
                className="g-3",
            ),
            html.P("Fonte: Our World in Data, a partir do Global Carbon Project. A escala de cor vai até o "
                   "percentil 95 para que valores extremos não apaguem as diferenças entre os demais.",
                   className="fonte"),
        ],
        "cap2",
    )


def cap3() -> html.Section:
    return capitulo(
        "3", "De onde vem o CO₂ de cada país",
        [html.P("Nos países industrializados, o CO₂ sai de chaminés e escapamentos: carvão, petróleo e gás. "
                "No Brasil, a maior parcela vem da derrubada e queima de florestas, contabilizada como "
                "mudança no uso da terra.")],
        [
            dbc.Row(
                [
                    dbc.Col([dbc.Label("País ou região", html_for="pais-sel"),
                             dcc.Dropdown(labels=ROTULOS_DROPDOWN, id="pais-sel", options=OPCOES_PAISES, value="Brasil", clearable=False,
                                          persistence=True, persistence_type="local")], md=4),
                    dbc.Col([dbc.Label("Período", html_for="periodo-pais"),
                             dcc.RangeSlider(id="periodo-pais", min=ANO_MIN, max=ANO_MAX, step=1,
                                             value=[1950, ANO_MAX], marks=marcas_anos(ANO_MIN, ANO_MAX, 50),
                                             tooltip={"placement": "bottom"}, allowCross=False)], md=6),
                    dbc.Col([dbc.Label(" "),
                             dbc.Button([html.I(className="bi bi-download me-2"), "Baixar CSV"], id="btn-csv",
                                        color="secondary", outline=True, className="w-100")], md=2),
                ],
                className="g-3 mb-3 filtros",
            ),
            dcc.Download(id="download-csv"),
            dbc.Row(
                [
                    cartao_kpi("kpi-p-total", "CO₂ total com uso da terra", "kpi-p-total-d"),
                    cartao_kpi("kpi-p-pc", "Por habitante", "kpi-p-pc-d"),
                    cartao_kpi("kpi-p-share", "Fatia das emissões mundiais", "kpi-p-share-d"),
                    cartao_kpi("kpi-p-temp", "Contribuição ao aquecimento", "kpi-p-temp-d"),
                ],
                className="g-3 mb-3",
            ),
            html.Div(dbc.Alert(id="narrativa-pais", color="light", className="narrativa"), **{"aria-live": "polite"}),
            grafico("graf-fontes", "Barras empilhadas com as emissões anuais por fonte (carvão, petróleo, gás, "
                                   "cimento, outros industriais e uso da terra) no país e período escolhidos.",
                    "440px"),
            html.P("Valores negativos de uso da terra significam que a vegetação absorveu mais CO₂ do que foi "
                   "emitido (por exemplo, por reflorestamento).", className="fonte"),
        ],
        "cap3",
    )


def cap4() -> html.Section:
    return capitulo(
        "4", "Comparando trajetórias",
        [html.P("A China multiplicou suas emissões desde 2000, enquanto Europa e Estados Unidos já estão em "
                "queda. Escolha até seis países ou regiões e compare.")],
        [
            dbc.Row(
                [
                    dbc.Col([dbc.Label("Países ou regiões (até 6)", html_for="comp-paises"),
                             dcc.Dropdown(labels=ROTULOS_DROPDOWN, id="comp-paises", options=OPCOES_PAISES, value=PADRAO_COMPARACAO,
                                          multi=True, persistence=True, persistence_type="local")], md=6),
                    dbc.Col([dbc.Label("Métrica", html_for="comp-metrica"),
                             dcc.Dropdown(labels=ROTULOS_DROPDOWN, id="comp-metrica", options=OPCOES_METRICA, value="co2",
                                          clearable=False, persistence="v2", persistence_type="local")], md=3),
                    dbc.Col([dbc.Label("Período", html_for="comp-periodo"),
                             dcc.RangeSlider(id="comp-periodo", min=ANO_MIN, max=ANO_MAX, step=1,
                                             value=[1950, ANO_MAX], marks=marcas_anos(ANO_MIN, ANO_MAX, 50),
                                             tooltip={"placement": "bottom"}, allowCross=False)], md=3),
                ],
                className="g-3 mb-2 filtros",
            ),
            dcc.Store(id="mapa-cores", storage_type="local", data={}),
            grafico("graf-comp", "Gráfico de linhas comparando a evolução da métrica escolhida entre os países "
                                 "selecionados.", "420px"),
            html.Div(
                [html.Button([html.I(className="bi bi-table me-2"), "Ver dados em tabela"], id="btn-tabela",
                             n_clicks=0, className="btn btn-link p-0", **{"aria-expanded": "false",
                                                                          "aria-controls": "collapse-tabela"}),
                 dbc.Collapse(html.Div(id="tabela-comp", className="mt-2 tabela-wrap"), id="collapse-tabela",
                              is_open=False)],
                className="mt-2",
            ),
        ],
        "cap4",
    )


def rodape() -> html.Footer:
    return html.Footer(
        dbc.Container(
            [
                html.P([html.Strong("Fontes: "),
                        html.A("Our World in Data, CO₂ and Greenhouse Gas Emissions",
                               href="https://github.com/owid/co2-data", target="_blank"),
                        " · ",
                        html.A("NOAA, Global Temperature (via datasets/global-temp)",
                               href="https://github.com/datasets/global-temp", target="_blank")]),
            ],
            fluid="lg",
        ),
        className="rodape",
    )


def montar() -> html.Div:
    return html.Div(
        [
            dcc.Store(id="tema", data="claro"),
            cabecalho(),
            heroi(),
            html.Main(dbc.Container([cap1(), cap2(), cap3(), cap4()], fluid="lg"),
                      id="conteudo"),
            rodape(),
        ]
    )
