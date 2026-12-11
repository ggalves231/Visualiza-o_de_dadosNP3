"""Paletas e layout base dos gráficos, separados por tema (claro/escuro).

Paleta categórica validada para daltonismo (ordem fixa, nunca reciclada).
Sequencial: um único matiz (laranja), do claro ao escuro.
Divergente: azul <-> vermelho com cinza neutro no meio.
"""

TEMAS = {
    "claro": {
        "superficie": "#ffffff",
        "texto": "#191919",
        "texto2": "#5f5f5f",
        "grade": "#e8e8e8",
        "eixo": "#c8c8c8",
        "neutro": "#b9b9b9",
        "categorica": ["#257de0", "#f47230", "#00b894", "#f2a600",
                       "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"],
        "sequencial": ["#fdeee4", "#fbd3b8", "#f8b083", "#f48b4f",
                       "#e0642a", "#b8461a", "#8a3010", "#5c1f09"],
        "divergente": ["#1757ac", "#519ced", "#b6d5f8", "#efefef",
                       "#f9c0b8", "#ec4647", "#a51e20"],
        "destaque": "#ec4647",
    },
    "escuro": {
        "superficie": "#1c1c1e",
        "texto": "#efefef",
        "texto2": "#a3a3a3",
        "grade": "#2f2f32",
        "eixo": "#4a4a4e",
        "neutro": "#5a5a5e",
        "categorica": ["#338ced", "#e76624", "#00a888", "#d28e05",
                       "#e24d8b", "#0aac23", "#9887ef", "#eb6263"],
        # no escuro, valores altos ficam mais claros (afastam-se do fundo)
        "sequencial": ["#3a2419", "#5c2f17", "#823d17", "#a94f1c",
                       "#d06526", "#ef8547", "#f8ab7c", "#fdd3b6"],
        "divergente": ["#1757ac", "#338ced", "#6aabf1", "#383838",
                       "#eb8a8a", "#eb6263", "#c93a3b"],
        "destaque": "#eb6263",
    },
}

FONTE = "Inter, -apple-system, 'Segoe UI', Roboto, sans-serif"


def cores(tema: str) -> dict:
    return TEMAS.get(tema, TEMAS["claro"])


def escala(lista: list[str]) -> list[list]:
    n = len(lista) - 1
    return [[i / n, c] for i, c in enumerate(lista)]


def layout_base(tema: str, **extra) -> dict:
    c = cores(tema)
    base = dict(
        template="none",
        paper_bgcolor=c["superficie"],
        plot_bgcolor=c["superficie"],
        font=dict(family=FONTE, size=13, color=c["texto"]),
        margin=dict(l=8, r=8, t=8, b=8),
        separators=",.",
        hoverlabel=dict(bgcolor=c["superficie"], bordercolor=c["eixo"],
                        font=dict(family=FONTE, size=13, color=c["texto"])),
        xaxis=dict(showgrid=False, linecolor=c["eixo"], tickcolor=c["eixo"],
                   ticks="outside", tickfont=dict(color=c["texto2"]),
                   zeroline=False, automargin=True, title=dict(font=dict(color=c["texto2"], size=12))),
        yaxis=dict(gridcolor=c["grade"], zeroline=False, linecolor=c["eixo"], automargin=True,
                   tickfont=dict(color=c["texto2"]), title=dict(font=dict(color=c["texto2"], size=12))),
        legend=dict(orientation="h", y=1.02, x=0, yanchor="bottom",
                    font=dict(color=c["texto2"]), bgcolor="rgba(0,0,0,0)"),
        hovermode="closest",
    )
    base.update(extra)
    return base
