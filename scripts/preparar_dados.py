"""Prepara as bases usadas pelo dashboard.

Fontes:
- Our World in Data, CO2 and Greenhouse Gas Emissions
  https://github.com/owid/co2-data
- NOAA Global Component of Climate at a Glance (GCAG), via
  https://github.com/datasets/global-temp

Uso:  python scripts/preparar_dados.py raw/owid-co2-data.csv raw/global-temp.csv
Gera: data/emissoes.csv e data/temperatura.csv
"""
import sys
from pathlib import Path

import pandas as pd
import pycountry
from babel import Locale

ANO_INICIAL = 1850
ANO_FINAL = 2025  # último ano completo

COLUNAS = [
    "country", "year", "iso_code", "population", "gdp",
    "co2", "co2_per_capita", "co2_including_luc", "co2_including_luc_per_capita",
    "coal_co2", "oil_co2", "gas_co2", "cement_co2", "flaring_co2",
    "other_industry_co2", "land_use_change_co2",
    "cumulative_co2", "cumulative_co2_including_luc",
    "share_global_co2", "share_global_co2_including_luc",
    "share_global_cumulative_co2_including_luc",
    "temperature_change_from_ghg", "share_of_temperature_change_from_ghg",
    "total_ghg", "ghg_per_capita",
]

AGREGADOS = {
    "World": "Mundo",
    "Africa": "África",
    "Asia": "Ásia",
    "Europe": "Europa",
    "North America": "América do Norte",
    "South America": "América do Sul",
    "Oceania": "Oceania",
    "European Union (27)": "União Europeia (27)",
    "High-income countries": "Países de renda alta",
    "Upper-middle-income countries": "Países de renda média-alta",
    "Lower-middle-income countries": "Países de renda média-baixa",
    "Low-income countries": "Países de renda baixa",
}

AJUSTES = {"Kosovo": "Kosovo"}


def nome_pt(iso3: str, original: str) -> str:
    pt = Locale("pt", "BR")
    pais = pycountry.countries.get(alpha_3=iso3)
    if pais is None:
        return AJUSTES.get(original, original)
    return pt.territories.get(pais.alpha_2, original)


def main(arq_co2: str, arq_temp: str) -> None:
    saida = Path(__file__).resolve().parent.parent / "data"
    saida.mkdir(exist_ok=True)

    df = pd.read_csv(arq_co2, usecols=COLUNAS)
    df = df[df["year"].between(ANO_INICIAL, ANO_FINAL)]

    paises = df[df["iso_code"].notna() & ~df["iso_code"].str.startswith("OWID", na=False)].copy()
    paises["pais"] = [nome_pt(i, c) for i, c in zip(paises["iso_code"], paises["country"])]
    paises["tipo"] = "país"

    agreg = df[df["country"].isin(AGREGADOS)].copy()
    agreg["pais"] = agreg["country"].map(AGREGADOS)
    agreg["tipo"] = "região"

    final = pd.concat([paises, agreg], ignore_index=True)
    final = final.drop(columns=["country"]).rename(columns={"iso_code": "iso3", "year": "ano"})
    num = final.select_dtypes("number").columns
    final[num] = final[num].round(4)
    final.to_csv(saida / "emissoes.csv", index=False)
    print(f"emissoes.csv: {len(final):,} linhas, {final['pais'].nunique()} países/regiões")

    t = pd.read_csv(arq_temp)
    t = t[(t["Source"] == "GCAG") & t["Year"].between(ANO_INICIAL, ANO_FINAL)]
    base = t.loc[t["Year"] <= 1900, "Mean"].mean()
    t = pd.DataFrame({"ano": t["Year"], "anomalia": (t["Mean"] - base).round(3)})
    t.sort_values("ano").to_csv(saida / "temperatura.csv", index=False)
    print(f"temperatura.csv: {len(t)} anos, base 1850-1900 = {base:.3f}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
