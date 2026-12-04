# US Gun Policy ML

Projeto de **dois estudantes de ADS**, desenvolvido para estudar dados públicos sobre armas e homicídios nos estados americanos. A pergunta principal da AV2 é: **existe relação entre a quantidade de regras estaduais sobre armas registradas na RAND e a taxa de homicídios?** A contagem das regras está no notebook 02 e a análise no 06. A revisão e os gráficos da semana 2 estão no [relatório da semana 2](reports/semana2_relatorio.md). Depois disso ampliamos o período para 1999–2024 ([o que mudou](reports/ampliacao_1999_2024.md)) e fizemos a parte de **previsão** pedida no roteiro: divisão dos dados, seleção, treino, refino e análise do erro nos notebooks 09 e 10 ([resultados da previsão](reports/previsao_resultados.md)).

## <a href="COMECAR_AQUI.md">▶ Comece por aqui: fluxo atual e resultados esperados</a>

Execute **01 CDC → 02 RAND → 03 desemprego → 04 renda → 05 integração → 06 análise → 07 revisão da RAND → 08 gráficos → 09 previsão: treino → 10 previsão: refino e erro**. O guia mostra como abrir o JupyterLab e o que conferir em cada etapa. O notebook antigo de previsão está guardado em `notebooks/arquivo/`.

## O que já fizemos

Usamos dados públicos de 50 estados dos EUA, entre 1999 e 2024: CDC (homicídios totais), RAND (registros de regras estaduais sobre armas), BLS (desemprego) e BEA (renda por pessoa). A base integrada tem **1.350 registros e 16 colunas**, um por estado e ano de 1998 a 2024; o ano de 1998 entra só como "ano anterior" de 1999. A análise relaciona as regras do fim de um ano à taxa de homicídios do ano seguinte, considerando desemprego, renda, estado e ano, com 1.289 observações.

Os intervalos estimados para os registros restritivos e permissivos incluem zero, também com o período maior. Portanto, **a análise atual não indica uma direção clara de associação** e não permite afirmar que as regras tiveram impacto direto. O que o período maior trouxe foi precisão: os intervalos ficaram com menos da metade da largura que tinham com 2019–2024. Veja [os resultados da pergunta atual](reports/association_results.md).

## Resultado da previsão

Tentamos prever a taxa de homicídios de cada estado no ano seguinte, treinando com 2001–2014, escolhendo o modelo com 2015–2018 e testando uma única vez em 2019–2024. O **MAE** é o erro médio, em homicídios por 100 mil; quanto menor, melhor.

| Previsão no teste (2019–2024) | MAE |
| --- | ---: |
| Modelo final (Ridge, prevendo a mudança) | **0,880** |
| Repetir a taxa do ano anterior | 0,885 |
| Ridge com as leis | 0,880 |
| Floresta aleatória: sem leis / com leis | 0,881 / 0,882 |
| Gradient boosting: sem leis / com leis | 0,893 / 0,896 |

O melhor modelo **empatou** com repetir o ano anterior, e a maior parte do erro veio do salto de 2020, que nenhuma entrada anunciava. **Incluir as regras de armas não melhorou a previsão em nenhum dos três modelos.** Isso não prova que as leis não tenham efeito: estamos estudando previsão, não causa e efeito. O experimento anterior, com 2019–2024, está em `notebooks/arquivo/` e [experiment_results.md](reports/experiment_results.md).

## O que falta

Na semana 2 repetimos a execução em um ambiente limpo, conferimos as datas de vigência da RAND e fizemos os gráficos. Depois ampliamos o período para 1999–2024 e fizemos a previsão. O resultado continuou inconclusivo nas duas abordagens. Ficam como extensões olhar um tipo de regra por vez e trocar o alvo por homicídios por arma de fogo. A contagem é de **registros RAND vigentes em 31 de dezembro**, não de leis aprovadas distintas. Não vamos interpretar uma associação como prova de causa e efeito.

## Arquivos principais

- [COMEÇAR AQUI](COMECAR_AQUI.md): **instruções do fluxo principal e do material histórico**.
- [notebooks/](notebooks/): 01 a 10 formam o fluxo atual; `arquivo/` guarda o notebook anterior de previsão.
- [Resultados da previsão](reports/previsao_resultados.md): divisão, seleção, refino, teste, análise do erro e onde está cada item do roteiro.
- [Relatório da semana 2](reports/semana2_relatorio.md): revisão dos dados, gráficos, resultado e limitações (painel 2019–2024).
- [Ampliação para 1999–2024](reports/ampliacao_1999_2024.md): fontes novas, decisões e o que mudou no resultado.
- [Plano da pesquisa](reports/research_protocol.md): pergunta e método.
- [Dicionário de dados](reports/data_dictionary.md): significado das colunas.
- [Experimento anterior](reports/experiment_results.md): previsão com 2019–2024, preservada.
- [Próximos passos](reports/next_steps.md): o que falta.

As pastas `data/raw/` e `data/processed/` não são enviadas ao Git. As fontes que não dá para baixar pelos notebooks (CDC WONDER e as séries do BLS e do BEA) estão em `reports/attachments/`. O guia mostra quais arquivos precisam estar disponíveis antes de executar. Os resultados anteriores estão preservados em `reports/results/`; ao executar o notebook 06, os arquivos desses resultados são atualizados localmente.
