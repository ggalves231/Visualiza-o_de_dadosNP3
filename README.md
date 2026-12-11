Dashboard de storytelling com dados sobre emissões de CO₂ e aquecimento global, com foco no papel do Brasil.

Trabalho NP3 · Visualização de Dados (617N04) · Unichristus · 2026.2 · Prof. Dr. Matheus Araújo

**Equipe:** _Gabriel Alves Lopes (25.2.000190)_ · 



---

## A história

O dashboard conduz o leitor por quatro capítulos:

1. **O planeta já esquentou quase 1,5 °C.** As "listras do aquecimento" mostram cada ano de 1850 a 2025 como uma faixa colorida.
2. **Quem emite e quanto.** Um mapa-múndi animado e um ranking mostram que a resposta muda conforme a métrica (CO₂ fóssil, acumulado desde 1850 ou contribuição ao aquecimento).
3. **De onde vem o CO₂ de cada país.** Emissões por fonte. No Brasil, cerca de 3/4 do CO₂ vem do desmatamento e do uso da terra; com isso, o país sobe da 12ª para a 5ª posição entre os maiores emissores.
4. **Comparando trajetórias.** Evolução de até seis países ou regiões.





## Funcionalidades extras

- **Animação temporal do mapa:** botão play/pause percorre os anos de 1900 a 2025.
- **Filtragem cruzada:** clicar em um país no mapa ou no ranking abre a análise dele no capítulo 3.
- **Narrativa dinâmica:** o texto do capítulo 3 é gerado a partir dos dados do país escolhido.
- **Tema claro/escuro** com paletas próprias para cada modo.
- **Preferências salvas no navegador:** tema, país, métricas e seleção são mantidos entre visitas (`localStorage`).
- **Download dos dados filtrados** em CSV (separador `;` e vírgula decimal, prontos para o Excel em português).
- **Cores fixas por país:** um país mantém sua cor mesmo quando outros são adicionados ou removidos da comparação.
- **Acessibilidade:** paleta validada para daltonismo, tabela alternativa aos gráficos, descrições para leitores de tela, link "pular para o conteúdo", foco visível no teclado.
- **Layout responsivo** (Bootstrap 5), funciona em celular.
- **Indicadores-resumo (KPIs)** calculados automaticamente.

## Estrutura do projeto

```
├── app.py                 # aplicação Dash: inicialização e callbacks
├── layout.py              # estrutura visual da página (capítulos, filtros, cartões)
├── dados.py               # carregamento, consultas e formatação dos dados
├── graficos/
│   ├── tema.py            # paletas e layout base (claro/escuro)
│   └── figuras.py         # uma função por gráfico
├── assets/
│   ├── style.css          # estilos (carregado automaticamente pelo Dash)
│   └── topojson/          # contorno dos países para o mapa
├── data/
│   ├── emissoes.csv       # base tratada de emissões (1850–2025)
│   └── temperatura.csv    # anomalia de temperatura global (1850–2025)
├── scripts/
│   └── preparar_dados.py  # gera os CSVs de data/ a partir das bases originais
└── requirements.txt
```




## Fontes de dados

- **Our World in Data, CO₂ and Greenhouse Gas Emissions** (dados do Global Carbon Project, PIB do Maddison Project): https://github.com/owid/co2-data
- **NOAA, Global Component of Climate at a Glance**, anomalia anual da temperatura global, via https://github.com/datasets/global-temp. A anomalia foi recalculada em relação à média de 1850–1900 (referência pré-industrial usada pelo IPCC).

## Tecnologias

Python 3 · Dash 4 · Plotly · Dash Bootstrap Components · Pandas · Git/GitHub · Plotly Cloud
