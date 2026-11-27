"""Gráficos do painel estado-ano (homicídios CDC e registros RAND)."""

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.ticker import FuncFormatter


AZUL = "#2a78d6"
LARANJA = "#eb6834"
CINZA = "#b5b4ae"
TEXTO = "#0b0b0b"
TEXTO_2 = "#52514e"
FUNDO = "#fcfcfb"
ESCALA_AZUL = LinearSegmentedColormap.from_list(
    "azul", ["#e9f1fc", "#b7d3f6", "#6da7ec", "#2a78d6", "#184f95", "#0d366b"])


VIRGULA = FuncFormatter(lambda valor, _: f"{valor:g}".replace(".", ",").replace("-", "\u2212"))


def _limpar(ax, grade="x"):
    ax.set_facecolor(FUNDO)
    for lado in ("top", "right", "left"):
        ax.spines[lado].set_visible(False)
    ax.spines["bottom"].set_color("#d6d5cf")
    ax.tick_params(colors=TEXTO_2, length=0, labelsize=9)
    ax.grid(axis=grade, color="#e7e6e1", linewidth=0.8)
    ax.set_axisbelow(True)


def _titulo(ax, titulo, subtitulo=None):
    ax.set_title(titulo, loc="left", fontsize=12, color=TEXTO, fontweight="bold",
                 pad=22 if subtitulo else 10)
    if subtitulo:
        ax.text(0, 1.012, subtitulo, transform=ax.transAxes, fontsize=9, color=TEXTO_2, va="bottom")


def _anos_com_taxa(painel):
    anos = painel.loc[painel["homicide_rate"].notna(), "year"]
    return int(anos.min()), int(anos.max())


def mapa_homicidios(painel):
    """Uma linha por estado e uma coluna por ano; cor mais escura = taxa maior.

    Com muitos anos os números não cabem nas células e ficam de fora.
    Célula em branco: taxa suprimida pelo CDC.
    """
    tabela = painel.pivot(index="state", columns="year", values="homicide_rate").dropna(axis=1, how="all")
    tabela = tabela.loc[tabela.mean(axis=1).sort_values(ascending=False).index]
    anotar = tabela.shape[1] <= 10
    fig, ax = plt.subplots(figsize=(6.4 if anotar else 10, 13), facecolor=FUNDO)
    imagem = ax.imshow(tabela.to_numpy(), cmap=ESCALA_AZUL, aspect="auto", vmin=0)
    anos = list(tabela.columns)
    marcas = [j for j, ano in enumerate(anos) if anotar or (ano - anos[0]) % 5 == 0 or ano == anos[-1]]
    ax.set_xticks(marcas, [anos[j] for j in marcas])
    ax.set_yticks(range(tabela.shape[0]), tabela.index)
    ax.xaxis.tick_top()
    ax.tick_params(colors=TEXTO_2, length=0, labelsize=9)
    for lado in ax.spines.values():
        lado.set_visible(False)
    ax.set_xticks([x - 0.5 for x in range(1, tabela.shape[1])], minor=True)
    ax.set_yticks([y - 0.5 for y in range(1, tabela.shape[0])], minor=True)
    ax.grid(which="minor", color=FUNDO, linewidth=2)
    ax.tick_params(which="minor", length=0)
    limite = np.nanmax(tabela.to_numpy()) * 0.5
    for i in range(tabela.shape[0] if anotar else 0):
        for j in range(tabela.shape[1]):
            valor = tabela.iat[i, j]
            ax.text(j, i, f"{valor:.1f}".replace(".", ","), ha="center", va="center", fontsize=8,
                    color="white" if valor > limite else TEXTO)
    barra = fig.colorbar(imagem, ax=ax, orientation="horizontal", fraction=0.025, pad=0.012)
    barra.outline.set_visible(False)
    barra.ax.tick_params(colors=TEXTO_2, length=0, labelsize=8)
    barra.set_label("homicídios por 100 mil habitantes", color=TEXTO_2, fontsize=9)
    barra.ax.xaxis.set_major_formatter(VIRGULA)
    fig.text(0.02, 0.988, "Taxa de homicídios por estado e ano", fontsize=12, fontweight="bold", color=TEXTO)
    nota = "" if tabela.notna().all().all() else " Em branco: dado suprimido pelo CDC (1 a 9 mortes)."
    fig.text(0.02, 0.975, f"Estados ordenados pela média de {anos[0]} a {anos[-1]}. Fonte: CDC.{nota}",
             fontsize=9, color=TEXTO_2)
    fig.subplots_adjust(left=0.24 if anotar else 0.16, right=0.98, top=0.95, bottom=0.03)
    return fig


def linhas_homicidios(painel, destaques=("Mississippi", "Louisiana", "New Hampshire"),
                      titulo="A taxa subiu em 2020 e 2021 e depois caiu"):
    """Cada linha cinza é um estado; a linha azul é a média simples dos 50."""
    inicio, fim = _anos_com_taxa(painel)
    painel = painel[painel["year"].between(inicio, fim)]
    longo = fim - inicio > 8
    fig, ax = plt.subplots(figsize=(9 if longo else 8, 4.8), facecolor=FUNDO)
    _limpar(ax, grade="y")
    folga = 0.08 if not longo else 0.3
    for estado, grupo in painel.groupby("state"):
        marcado = estado in destaques
        ax.plot(grupo["year"], grupo["homicide_rate"], color=TEXTO_2 if marcado else CINZA,
                linewidth=1.2 if marcado else 0.7, alpha=1 if marcado else 0.55, zorder=2 if marcado else 1)
        if marcado:
            ax.text(fim + folga, grupo["homicide_rate"].dropna().iloc[-1], estado, fontsize=8.5,
                    color=TEXTO_2, va="center")
    media = painel.groupby("year")["homicide_rate"].mean()
    ax.plot(media.index, media.values, color=AZUL, linewidth=2.2, marker="o",
            markersize=3.5 if longo else 5, zorder=3)
    ax.text(fim + folga, media.iloc[-1], "média dos 50", fontsize=8.5, color=TEXTO, va="center", fontweight="bold")
    ax.set_xlim(inicio - (0.6 if longo else 0.2), fim + (4 if longo else 1.3))
    ax.set_ylim(0, None)
    ax.set_xticks(range(inicio, fim + 1, 5 if longo else 1))
    ax.set_ylabel("homicídios por 100 mil habitantes", color=TEXTO_2, fontsize=9)
    _titulo(ax, titulo,
            "Cada linha cinza é um estado. A linha azul é a média simples entre estados, não a taxa nacional.")
    fig.tight_layout()
    return fig


def regras_por_estado(painel, inicio=None, fim=None):
    """Contagem de registros no começo e no fim do período, para cada estado."""
    inicio = int(painel["year"].min()) if inicio is None else inicio
    fim = int(painel["year"].max()) if fim is None else fim
    a = painel[painel["year"] == inicio].set_index("state")
    b = painel[painel["year"] == fim].set_index("state")
    ordem = b["restrictive_records"].sort_values().index
    fig, eixos = plt.subplots(1, 2, figsize=(9, 11), sharey=True, facecolor=FUNDO,
                              gridspec_kw={"width_ratios": [3, 1.3]})
    partes = [("restrictive_records", "Registros restritivos", AZUL),
              ("permissive_records", "Registros permissivos", LARANJA)]
    for ax, (coluna, nome, cor) in zip(eixos, partes):
        _limpar(ax, grade="x")
        y = range(len(ordem))
        ax.hlines(y, a.loc[ordem, coluna], b.loc[ordem, coluna], color=TEXTO_2, linewidth=1.2, zorder=2)
        ax.scatter(a.loc[ordem, coluna], y, s=34, facecolor=FUNDO, edgecolor=TEXTO_2, linewidth=1.1,
                   zorder=3, label=str(inicio))
        ax.scatter(b.loc[ordem, coluna], y, s=38, color=cor, edgecolor=FUNDO, linewidth=1, zorder=4, label=str(fim))
        ax.set_yticks(list(y), ordem)
        ax.set_ylim(-0.8, len(ordem) - 0.2)
        ax.set_xlim(0, None)
        ax.set_title(nome, loc="left", fontsize=10.5, color=TEXTO, fontweight="bold")
    eixos[0].legend(loc="lower right", frameon=False, fontsize=9, labelcolor=TEXTO_2, handletextpad=0.2,
                    title="fim do ano", title_fontsize=9)
    fig.text(0.02, 0.985, "Registros RAND vigentes em 31/12, por estado", fontsize=12, fontweight="bold", color=TEXTO)
    fig.text(0.02, 0.969, f"Ponto vazado: {inicio}. Ponto cheio: {fim}. Um ponto só quer dizer que a contagem não mudou. "
             "As duas escalas são diferentes.", fontsize=9, color=TEXTO_2)
    fig.tight_layout(rect=(0, 0, 1, 0.965))
    return fig


def relacao(painel, rotulos_nivel=(), rotulos_mudanca=(),
            subtitulo_mudanca="Quem ganhou registros não teve queda maior na taxa."):
    """Esquerda: comparação entre estados. Direita: mudança dentro de cada estado.

    Como no modelo, a contagem no fim de um ano é comparada com a taxa do ano seguinte:
    a mudança nas regras vai do fim de (início - 1) ao fim de (fim - 1), e a da taxa,
    de início a fim.
    """
    p = painel.sort_values(["state", "year"])
    inicio, fim = _anos_com_taxa(p)
    taxa = p.set_index(["year", "state"])["homicide_rate"]
    regras = p.set_index(["year", "state"])["restrictive_records"]
    nivel = regras.loc[fim - 1].to_frame().join(taxa.loc[fim])
    mudanca = (regras.loc[fim - 1] - regras.loc[inicio - 1]).rename("d_regras").to_frame().join(
        (taxa.loc[fim] - taxa.loc[inicio]).rename("d_taxa"))
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.8), facecolor=FUNDO)
    for ax in (ax1, ax2):
        _limpar(ax, grade="both")
    ax1.scatter(nivel["restrictive_records"], nivel["homicide_rate"], s=42, color=AZUL,
                edgecolor=FUNDO, linewidth=1, alpha=0.9)
    for estado in rotulos_nivel:
        ax1.annotate(estado, (nivel.at[estado, "restrictive_records"], nivel.at[estado, "homicide_rate"]),
                     xytext=(5, 4), textcoords="offset points", fontsize=8, color=TEXTO_2)
    ax1.set_xlabel(f"registros restritivos em 31/12/{fim - 1}", color=TEXTO_2, fontsize=9)
    ax1.set_ylabel(f"taxa de homicídios em {fim}", color=TEXTO_2, fontsize=9)
    ax1.set_ylim(0, None)
    _titulo(ax1, "Entre estados", "Estados com mais registros tendem a ter taxa menor.")
    ax2.axhline(0, color="#c9c8c2", linewidth=1)
    ax2.axvline(0, color="#c9c8c2", linewidth=1)
    ax2.scatter(mudanca["d_regras"], mudanca["d_taxa"], s=42, color=AZUL, edgecolor=FUNDO, linewidth=1, alpha=0.9)
    for estado in rotulos_mudanca:
        ax2.annotate(estado, (mudanca.at[estado, "d_regras"], mudanca.at[estado, "d_taxa"]),
                     xytext=(5, 4), textcoords="offset points", fontsize=8, color=TEXTO_2)
    ax2.set_xlabel(f"mudança nos registros restritivos (fim de {inicio - 1} a fim de {fim - 1})",
                   color=TEXTO_2, fontsize=9)
    ax2.set_ylabel(f"mudança na taxa ({inicio} a {fim})", color=TEXTO_2, fontsize=9)
    ax2.xaxis.set_major_formatter(VIRGULA)
    ax2.yaxis.set_major_formatter(VIRGULA)
    ax1.yaxis.set_major_formatter(VIRGULA)
    _titulo(ax2, "Dentro do mesmo estado", subtitulo_mudanca)
    fig.tight_layout()
    return fig, nivel, mudanca


def coeficientes(tabela):
    """Coeficiente e intervalo de 95% para cada data de corte testada."""
    fig, eixos = plt.subplots(1, 2, figsize=(9.5, 3.2), sharey=True, sharex=True, facecolor=FUNDO)
    partes = [("restritivos", "Registros restritivos", AZUL), ("permissivos", "Registros permissivos", LARANJA)]
    y = list(range(len(tabela)))[::-1]
    for ax, (chave, nome, cor) in zip(eixos, partes):
        _limpar(ax, grade="x")
        ax.axvline(0, color=TEXTO_2, linewidth=1)
        ax.hlines(y, tabela[chave + "_min"], tabela[chave + "_max"], color=cor, linewidth=2)
        ax.scatter(tabela[chave], y, s=55, color=cor, edgecolor=FUNDO, linewidth=1.2, zorder=3)
        for yi, valor in zip(y, tabela[chave]):
            ax.text(valor, yi + 0.22, f"{valor:+.2f}".replace(".", ",").replace("-", "\u2212"), ha="center", fontsize=8.5, color=TEXTO)
        ax.set_yticks(y, tabela["medida"])
        ax.set_ylim(-0.6, len(tabela) - 0.3)
        ax.set_title(nome, loc="left", fontsize=10.5, color=TEXTO, fontweight="bold")
        ax.set_xlabel("pontos na taxa por registro a mais", color=TEXTO_2, fontsize=9)
        ax.xaxis.set_major_formatter(VIRGULA)
    cruzam = sum(((tabela[c + "_min"] <= 0) & (tabela[c + "_max"] >= 0)).sum() for c in ("restritivos", "permissivos"))
    total = 2 * len(tabela)
    titulo = ("Todos os intervalos de 95% passam pelo zero" if cruzam == total
              else f"{total - cruzam} de {total} intervalos de 95% não passam pelo zero")
    fig.text(0.02, 0.93, titulo, fontsize=12, fontweight="bold", color=TEXTO)
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    return fig
