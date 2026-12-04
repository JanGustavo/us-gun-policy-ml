"""Gráficos da previsão (notebook 10). Mesmo estilo de association_plots."""

import matplotlib.pyplot as plt
import numpy as np

from src.association_plots import (AZUL, CINZA, LARANJA, TEXTO, TEXTO_2, VIRGULA,
                                   _limpar, _titulo)


NOMES = {
    "rate_lag1": "Taxa do estado (t − 1)",
    "rate_lag2": "Taxa do estado (t − 2)",
    "change_lag1": "Mudança da taxa do estado",
    "national_rate_lag1": "Média nacional (t − 1)",
    "national_change_lag1": "Mudança da média nacional",
    "unemployment_lag1": "Desemprego",
    "income_10k_lag1": "Renda per capita",
    "restrictive_lag1": "Registros restritivos",
    "permissive_lag1": "Registros permissivos",
    "ccw_permitless_lag1": "Porte velado sem licença",
    "ccw_may_issue_lag1": "Porte velado a critério",
    "ccw_prohibited_lag1": "Porte velado proibido",
    "background_handgun_lag1": "Checagem: armas curtas",
    "background_longgun_lag1": "Checagem: armas longas",
}


def _virgula(valor, casas=2):
    if abs(valor) < 0.5 * 10 ** -casas:
        valor = 0.0
    return f"{valor:.{casas}f}".replace(".", ",").replace("-", "−")


def media_nacional(historico, previsoes, nomes, cores, titulo):
    """Média dos estados por ano: observada (linha cinza) e prevista por cada modelo."""
    fig, ax = plt.subplots(figsize=(8, 4.2), dpi=150)
    obs = historico.groupby("year")["homicide_rate"].mean()
    ax.plot(obs.index, obs.values, color=CINZA, linewidth=2, marker="o", markersize=4, label="Observado")
    for coluna, nome, cor in zip(previsoes.columns.drop(["year"]), nomes, cores):
        serie = previsoes.groupby("year")[coluna].mean()
        ax.plot(serie.index, serie.values, color=cor, linewidth=2, marker="o", markersize=4, label=nome)
    _limpar(ax, grade="y")
    ax.yaxis.set_major_formatter(VIRGULA)
    ax.set_ylabel("Homicídios por 100 mil (média dos estados)", color=TEXTO_2, fontsize=9)
    ax.axvspan(2018.5, previsoes["year"].max() + 0.5, color="#f2f1ec", zorder=0)
    ax.text(2018.7, ax.get_ylim()[1], "teste", va="top", fontsize=9, color=TEXTO_2)
    ax.legend(frameon=False, fontsize=9, loc="upper left")
    _titulo(ax, titulo, "Cada ponto previsto usa só dados até o ano anterior")
    fig.tight_layout()
    return fig


def erro_por_ano(tabela, nomes, cores, titulo):
    """Barras agrupadas: MAE por ano de teste para cada modelo."""
    anos = sorted(tabela["year"].unique())
    fig, ax = plt.subplots(figsize=(8, 4), dpi=150)
    largura = 0.8 / len(nomes)
    x = np.arange(len(anos))
    for i, (nome, cor) in enumerate(zip(nomes, cores)):
        valores = tabela.set_index(["modelo", "year"]).loc[nome].reindex(anos)["MAE"]
        barras = ax.bar(x + (i - (len(nomes) - 1) / 2) * largura, valores, width=largura - 0.03,
                        color=cor, label=nome)
        for barra, valor in zip(barras, valores):
            ax.text(barra.get_x() + barra.get_width() / 2, valor + 0.02, _virgula(valor),
                    ha="center", va="bottom", fontsize=7.5, color=TEXTO_2)
    ax.set_xticks(x, [str(a) for a in anos])
    _limpar(ax, grade="y")
    ax.yaxis.set_major_formatter(VIRGULA)
    ax.set_ylabel("Erro médio absoluto (homicídios por 100 mil)", color=TEXTO_2, fontsize=9)
    ax.legend(frameon=False, fontsize=9, ncols=len(nomes), loc="upper right")
    _titulo(ax, titulo, "Menor é melhor")
    fig.tight_layout()
    return fig


def observado_previsto(linhas, coluna, titulo):
    """Dispersão observado × previsto no teste; a diagonal é o acerto perfeito."""
    fig, ax = plt.subplots(figsize=(5.6, 5.2), dpi=150)
    limite = [0, max(linhas["homicide_rate"].max(), linhas[coluna].max()) * 1.05]
    ax.plot(limite, limite, color=CINZA, linewidth=1, zorder=1)
    destaque = linhas["year"].eq(2020)
    ax.scatter(linhas.loc[~destaque, coluna], linhas.loc[~destaque, "homicide_rate"], s=16,
               color=AZUL, alpha=0.7, edgecolor="white", linewidth=0.5, label="2019, 2021–2024", zorder=2)
    ax.scatter(linhas.loc[destaque, coluna], linhas.loc[destaque, "homicide_rate"], s=18,
               color=LARANJA, alpha=0.9, edgecolor="white", linewidth=0.5, label="2020", zorder=3)
    ax.set_xlim(limite)
    ax.set_ylim(limite)
    _limpar(ax, grade="both")
    ax.xaxis.set_major_formatter(VIRGULA)
    ax.yaxis.set_major_formatter(VIRGULA)
    ax.set_xlabel("Previsto", color=TEXTO_2, fontsize=9)
    ax.set_ylabel("Observado", color=TEXTO_2, fontsize=9)
    ax.legend(frameon=False, fontsize=9, loc="upper left")
    _titulo(ax, titulo, "Pontos acima da linha: o modelo previu menos do que aconteceu")
    fig.tight_layout()
    return fig


def barras_horizontais(serie, titulo, subtitulo, rotulo_x, cor=AZUL, casas=2):
    """Barras horizontais ordenadas (maior em cima)."""
    serie = serie.rename(index=lambda nome: NOMES.get(nome, nome)).sort_values()
    fig, ax = plt.subplots(figsize=(7, 0.32 * len(serie) + 1.2), dpi=150)
    ax.barh(serie.index, serie.values, color=cor, height=0.65)
    folga = abs(serie).max() * 0.015
    for i, valor in enumerate(serie.values):
        # rótulo sempre à direita da barra positiva ou do zero, para não cobrir os nomes
        ax.text(max(valor, 0) + folga, i, _virgula(valor, casas), va="center",
                ha="left", fontsize=8, color=TEXTO_2)
    ax.axvline(0, color="#d6d5cf", linewidth=0.8)
    _limpar(ax, grade="x")
    ax.xaxis.set_major_formatter(VIRGULA)
    ax.tick_params(axis="y", labelcolor=TEXTO)
    ax.set_xlabel(rotulo_x, color=TEXTO_2, fontsize=9)
    _titulo(ax, titulo, subtitulo)
    fig.tight_layout()
    return fig
