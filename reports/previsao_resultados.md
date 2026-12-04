# Previsão da taxa de homicídios (entregas de 20/11 e 27/11)

O roteiro da AV2 pede que o projeto **faça uma previsão sobre uma variável alvo** (T4), com divisão dos dados, seleção e treino do modelo (20/11), e refino e análise do erro (27/11). Esta parte está nos notebooks `09_previsao_treino.ipynb` e `10_previsao_refino_erro.ipynb`.

## Onde está cada item do roteiro

| Roteiro | Onde está |
| --- | --- |
| T1: dataset | CDC (WONDER e `fpsi-y8tj`), RAND State Firearm Law Database 6.0, BLS e BEA; notebooks 01–05 |
| T2: pergunta | Regras de armas têm relação com a taxa de homicídios? E ajudam a prevê-la? ([plano](research_protocol.md)) |
| T3: ciclo de vida | Coleta (01–04) → limpeza e integração (05) → EDA (07, 08) → modelo (06, 09, 10) → avaliação (10) |
| T4: previsão de uma variável alvo | Taxa de homicídios do estado no ano *t*; notebooks 09 e 10 |
| 06/11: problema e coleta | notebooks 01–04, [plano](research_protocol.md) |
| 13/11: limpeza, pré-processamento, EDA, seleção de variáveis | notebooks 05, 07 e 08; [dicionário](data_dictionary.md); [relatório da semana 2](semana2_relatorio.md) |
| 20/11: divisão, seleção do modelo, treino | notebook 09 |
| 27/11: refino e análise do erro | notebook 10 |

## O problema de previsão

- **Alvo:** taxa de homicídios por 100 mil habitantes do estado no ano *t*.
- **Entradas (todas conhecidas no fim de *t − 1*):**
  - **histórico:** taxa do estado em *t − 1* e *t − 2*, a mudança entre elas, a média dos 50 estados em *t − 1* e a mudança dessa média;
  - **economia:** desemprego e renda per capita de *t − 1*;
  - **leis:** registros RAND restritivos e permissivos em vigor em 31/12 de *t − 1*, tipo de porte velado e checagem de antecedentes.
- **Linhas:** 1.175 estado-anos de 2001 a 2024. Começa em 2001 porque precisamos de duas taxas anteriores e a série começa em 1999. Os 11 estado-anos suprimidos pelo CDC tiram também as linhas que dependem deles.

## Divisão por tempo

| Parte | Anos | Linhas | Uso |
| --- | --- | ---: | --- |
| Treino | 2001–2014 | 675 | ajustar os modelos |
| Validação | 2015–2018 | 200 | comparar modelos e escolher parâmetros |
| Teste | 2019–2024 | 300 | avaliação final, usada uma única vez |

Não sorteamos as linhas porque o mesmo estado aparece em anos vizinhos: com sorteio, o modelo veria o futuro do estado no treino. Dividir por ano imita o uso real, que é prever o ano seguinte.

## Seleção do modelo (notebook 09)

A **referência** é repetir a taxa do ano anterior. Três modelos, com parâmetros padrão, prevendo a taxa:

| Modelo | Histórico | + economia | + economia e leis |
| --- | ---: | ---: | ---: |
| Referência (repete *t − 1*) | 0,591 | | |
| Ridge | **0,616** | 0,617 | 0,627 |
| Floresta aleatória | 0,662 | 0,696 | 0,680 |
| Gradient boosting | 0,651 | 0,697 | 0,689 |

*MAE na validação (2015–2018), em homicídios por 100 mil. Menor é melhor.*

Nenhum modelo bateu a referência, e todos previram abaixo do que aconteceu: o treino tinha mais de uma década de queda, e os homicídios subiram em 2015 e 2016.

## Refino (notebook 10)

Testamos, sempre na validação:

1. **Prever a mudança** em relação a *t − 1*, em vez da taxa. Ganhou em todos os modelos.
2. **Parâmetros:** penalidade do Ridge (`alpha` de 0,1 a 10.000); folhas mínimas (1, 5, 20) e fração de colunas (0,33 ou todas) na floresta; profundidade (2, 3) e ritmo de aprendizado (0,02, 0,05) no boosting.

| Modelo (melhor ajuste) | Histórico | + economia | + economia e leis |
| --- | ---: | ---: | ---: |
| Ridge, mudança, `alpha` = 10.000 | **0,598** | 0,598 | 0,598 |
| Floresta, mudança, folhas ≥ 20, 1/3 das colunas | 0,608 | 0,625 | 0,621 |
| Boosting, mudança, ritmo 0,02 | 0,617 | 0,636 | 0,635 |

**Modelo final:** Ridge prevendo a mudança, com `alpha` = 10.000, só com o histórico. Uma penalidade tão forte encolhe quase todos os coeficientes, e o modelo fica muito perto de "repetir o ano anterior". Testamos também `alpha` = 100.000 e 1.000.000, e o erro voltou a subir. Mesmo refinado, ele ainda não bateu a referência na validação (0,598 contra 0,591).

## Teste (2019–2024)

Treinamos de novo com 2001–2018 e prevemos cada ano de 2019 a 2024 com os dados reais do ano anterior.

| Previsão | MAE | RMSE | Viés |
| --- | ---: | ---: | ---: |
| Modelo final | **0,880** | **1,208** | −0,094 |
| Referência (repete *t − 1*) | 0,885 | 1,216 | −0,082 |
| Modelo final retreinado todo ano | 0,897 | 1,223 | −0,013 |

O modelo final e a referência **praticamente empatam**: as previsões dos dois diferem, em média, 0,03 homicídio por 100 mil. A floresta com só o histórico teve o menor erro no teste (0,877), mas foi escolhido quem ganhou na validação. Escolher pelo teste seria usar o teste para treinar.

## Análise do erro

![Média nacional observada e prevista](figures/previsao_media_nacional.png)

![Erro por ano](figures/previsao_erro_por_ano.png)

| Ano | Observado (média) | Previsto | Viés | MAE | Estados subestimados |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2019 | 5,65 | 5,48 | −0,17 | 0,56 | 26 |
| 2020 | 7,03 | 5,65 | −1,38 | 1,62 | 45 |
| 2021 | 7,34 | 7,01 | −0,33 | 0,79 | 33 |
| 2022 | 7,08 | 7,31 | +0,23 | 0,78 | 20 |
| 2023 | 6,57 | 7,05 | +0,48 | 0,70 | 16 |
| 2024 | 5,96 | 6,56 | +0,60 | 0,83 | 8 |

- **2020 concentra o erro.** A taxa média dos estados saltou 1,38 ponto, a maior alta da série, e 45 dos 50 estados ficaram abaixo do previsto. Nada nas entradas de 2019 anunciava esse salto, que coincidiu com a pandemia e os protestos de 2020. Sem 2020, o MAE cai para 0,73.
- **Depois o erro troca de sinal.** Em 2022–2024 os homicídios caíram e o modelo, que segue o ano anterior, previu acima. É o mesmo atraso de um ano, na descida.
- **Os maiores erros estão nos estados com taxas altas** (Louisiana 2,27; Alaska 2,24; Mississippi 2,22; Delaware 1,91), onde as variações em pontos são maiores. Estados com menos de 100 homicídios por ano não erraram mais (0,81 contra 0,91).

![Observado e previsto](figures/previsao_observado_previsto.png)

![Estados com maior erro](figures/previsao_erro_estados.png)

## As leis ajudam a prever?

Para cada modelo, comparamos no teste a versão com leis e a versão sem leis (histórico + economia), cada uma com seus melhores parâmetros. A faixa de 95% vem de 2.000 sorteios de estados com reposição. Diferença negativa quer dizer que as leis ajudaram.

| Modelo | MAE sem leis | MAE com leis | Diferença | Faixa de 95% | Estado-anos em que ajudou |
| --- | ---: | ---: | ---: | --- | ---: |
| Ridge | 0,880 | 0,880 | +0,000 | −0,000 a +0,001 | 150 de 300 |
| Floresta aleatória | 0,881 | 0,882 | +0,001 | −0,004 a +0,006 | 152 de 300 |
| Gradient boosting | 0,893 | 0,896 | +0,003 | −0,003 a +0,008 | 144 de 300 |

**Não ajudam.** A diferença é praticamente zero nos três, e as leis melhoraram o erro em metade dos casos e pioraram na outra metade.

![Importância por permutação](figures/previsao_importancia.png)

Na floresta com leis, o que mais pesa é a mudança da média nacional e a taxa do estado no ano anterior. Os registros restritivos aparecem com um peso mínimo (0,001), igual ao da renda; as outras colunas de leis ficam em zero.

## Conclusão

1. A taxa de homicídios do ano seguinte é **difícil de prever melhor do que repetindo a do ano anterior**. O melhor modelo empatou com essa referência no teste.
2. A maior parte do erro vem de **choques nacionais**, como o de 2020, que não aparecem nas entradas.
3. **As regras de armas não melhoram a previsão**, em nenhum dos três modelos. Isso bate com o modelo de associação do notebook 06, em que os intervalos das regras passam pelo zero.

Não melhorar a previsão não quer dizer que as leis não tenham efeito. Uma lei pode ter efeito lento, pequeno ou concentrado em poucos estados, e isso não aparece na previsão de um ano para o outro. **Previsão não é causa.**

## Limitações

- **Poucos anos de teste e um deles atípico.** Seis anos, com 2020 fora do padrão; outro período de teste poderia dar números diferentes.
- **A escolha do modelo se apoia em quatro anos de validação** (2015–2018), que também foram de alta. A diferença entre os modelos na validação é pequena (0,598 a 0,636).
- **As leis entram como contagens e categorias**, não como o conteúdo de cada lei. Um tipo de regra específico pode ajudar e ficar escondido na soma.
- **Homicídios totais**, não só por arma de fogo. Trocar o alvo é o próximo teste natural.
- **Média simples entre estados:** cada estado pesa igual, seja Wyoming ou Califórnia.

## Como reproduzir

Rode 01 → 05 (para gerar o painel) e depois 09 e 10. O 10 leva cerca de um minuto. Os resultados ficam em `reports/results/prediction_*.csv` e as figuras em `reports/figures/previsao_*.png`. O código está em `src/prediction.py` e `src/prediction_plots.py`, e os testes em `tests/test_prediction.py` conferem que nenhuma entrada usa dados do próprio ano previsto.
