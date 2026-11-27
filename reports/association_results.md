# Análise da relação entre regras e homicídios

**Pergunta:** registros de regras estaduais sobre armas da RAND têm relação com a taxa de homicídios dos estados americanos?

## Dados e comparação

Usamos 50 estados de 1998 a 2024. A base integrada contém 1.350 linhas e 16 colunas, com CDC (homicídios totais), RAND (registros de regras), BLS (desemprego) e BEA (renda por pessoa). A taxa de homicídios começa em 1999; a linha de 1998 só fornece as regras e a economia do ano anterior a 1999. A contagem é de registros `Implement`/`Modify` vigentes em 31 de dezembro, separados entre restritivos e permissivos; não equivale ao número de leis aprovadas. Como juntamos as fontes está em [ampliacao_1999_2024.md](ampliacao_1999_2024.md).

O modelo relaciona as contagens no fim de um ano à taxa de homicídios do ano seguinte (1999–2024; 1.289 observações, já sem os 11 estado-anos suprimidos pelo CDC). Inclui desemprego e renda do ano anterior e diferenças fixas de estado e ano. Assim, a comparação usa principalmente mudanças dentro do mesmo estado ao longo do tempo, em vez de comparar diretamente estados muito diferentes. Os erros são agrupados por estado.

## Resultado

| Contagem no fim do ano anterior | Coeficiente estimado | Intervalo de 95% | Na semana 2 (2020–2024) |
| --- | ---: | ---: | ---: |
| Registros restritivos | −0,043 | −0,110 a 0,023 | 0,071 (−0,072 a 0,213) |
| Registros permissivos | 0,168 | −0,152 a 0,488 | −0,251 (−0,904 a 0,403) |

A unidade do coeficiente é ponto da taxa de homicídios por 100 mil habitantes para um registro adicional, mantidas as demais variáveis do modelo. **Os dois intervalos incluem zero.** Não há direção clara de associação para nenhuma das duas contagens.

Com cinco vezes mais observações, os intervalos ficaram com menos da metade da largura. Os sinais mudaram, mas os valores novos já cabiam nos intervalos antigos. O resultado se mantém quando trocamos o dia de corte da contagem (1/7 ou 31/12 do mesmo ano) e quando tiramos um estado de cada vez (notebook 07).

## Limitações

- A RAND registra regras de tipos e intensidades diferentes; um `Law ID` não é uma unidade jurídica ou política homogênea. A planilha também lança regras federais em cada estado (por exemplo, a checagem nacional de antecedentes de 1998 e o fim da proibição de armas de assalto em 2004); como valem para todos ao mesmo tempo, o efeito de ano as absorve.
- A taxa do CDC inclui homicídios por todos os meios, não apenas por arma de fogo.
- A série de homicídios junta duas tabelas do CDC (WONDER até 2018 e `fpsi-y8tj` depois). Em 2019, ano em que as duas existem, mortes e taxas são iguais.
- Estados pequenos têm poucas mortes por ano; a taxa deles oscila muito e, em 11 casos, o CDC nem a divulga.
- Desemprego e renda não medem cultura, policiamento, composição demográfica ou outros fatores relevantes.
- Leis podem ser alteradas em resposta à violência; usar a contagem do ano anterior melhora a ordem temporal, mas não elimina essa possibilidade.
- O modelo não identifica o efeito isolado de uma lei específica.

Por isso, o resultado **não responde se a legalização ou proibição de armas tem impacto direto, sim ou não**. Ele examina uma associação condicional com os dados disponíveis.
