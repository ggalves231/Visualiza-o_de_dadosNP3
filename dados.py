"""Carregamento e consultas sobre as bases do dashboard (camada de dados)."""
from functools import lru_cache
from pathlib import Path

import pandas as pd

PASTA = Path(__file__).resolve().parent / "data"

# Métricas disponíveis para mapa, ranking e comparação.
# chave -> (coluna, rótulo, unidade, casas decimais)
METRICAS = {
    "co2": ("co2", "CO₂ fóssil e industrial", "Mt CO₂", 1),
    "acum": ("cumulative_co2_including_luc", "CO₂ acumulado desde 1850 (com uso da terra)", "Mt CO₂", 0),
    "temp": ("temperature_change_from_ghg", "Contribuição ao aquecimento global", "°C", 3),
}

# Fontes de emissão, na ordem fixa das cores categóricas.
FONTES = [
    ("coal_co2", "Carvão"),
    ("oil_co2", "Petróleo"),
    ("gas_co2", "Gás natural"),
    ("cement_co2", "Cimento"),
    ("outros", "Outros industriais"),
    ("land_use_change_co2", "Uso da terra e desmatamento"),
]


@lru_cache(maxsize=1)
def emissoes() -> pd.DataFrame:
    df = pd.read_csv(PASTA / "emissoes.csv")
    df["outros"] = df[["flaring_co2", "other_industry_co2"]].sum(axis=1, min_count=1)
    df["pib_pc"] = df["gdp"] / df["population"]
    return df


@lru_cache(maxsize=1)
def temperatura() -> pd.DataFrame:
    return pd.read_csv(PASTA / "temperatura.csv")


def paises() -> pd.DataFrame:
    df = emissoes()
    return df[df["tipo"] == "país"]


def lista_paises() -> list[str]:
    return sorted(paises()["pais"].unique(), key=_chave_ordem)


def lista_regioes() -> list[str]:
    df = emissoes()
    return list(dict.fromkeys(df.loc[df["tipo"] == "região", "pais"]))


def iso_para_pais() -> dict[str, str]:
    p = paises()[["iso3", "pais"]].drop_duplicates()
    return dict(zip(p["iso3"], p["pais"]))


def anos() -> tuple[int, int]:
    df = emissoes()
    return int(df["ano"].min()), int(df["ano"].max())


def ultimo_ano_com(coluna: str) -> int:
    df = paises().dropna(subset=[coluna])
    return int(df["ano"].max())


def serie(pais: str) -> pd.DataFrame:
    df = emissoes()
    return df[df["pais"] == pais].sort_values("ano")


def ranking(coluna: str, ano: int) -> pd.DataFrame:
    df = paises()
    df = df[(df["ano"] == ano) & df[coluna].notna()].copy()
    df["posicao"] = df[coluna].rank(ascending=False, method="min").astype(int)
    return df.sort_values(coluna, ascending=False)


def posicao(pais: str, coluna: str, ano: int) -> int | None:
    r = ranking(coluna, ano)
    linha = r[r["pais"] == pais]
    return None if linha.empty else int(linha["posicao"].iloc[0])


def _chave_ordem(texto: str) -> str:
    import unicodedata
    return unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower()


# ---------- formatação pt-BR ----------
def fmt(valor, casas: int = 1) -> str:
    if valor is None or pd.isna(valor):
        return "—"
    texto = f"{valor:,.{casas}f}"
    return texto.replace(",", "X").replace(".", ",").replace("X", ".")


def fmt_pct(valor, casas: int = 1) -> str:
    return "—" if valor is None or pd.isna(valor) else f"{fmt(valor, casas)}%"
