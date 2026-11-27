# Ampliação do período: 1999 a 2024

Até a semana 2 o painel tinha só 2019–2024, e o modelo usava 250 observações. A tabela do CDC que usávamos (`fpsi-y8tj`) não tem anos anteriores, então o limite era o dado de homicídios. Agora o painel vai de 1998 a 2024 e o modelo usa 1.289 observações.

## De onde vieram os anos novos

| Dado | Antes | Agora | Fonte dos anos novos |
| --- | --- | --- | --- |
| Homicídios | 2019–2024 | 1999–2024 | CDC WONDER, base *Underlying Cause of Death 1999-2020* |
| Regras (RAND) | 2019–2024 | 1998–2024 | A mesma planilha; ela cobre de 1979 a 2025 |
| Desemprego (BLS) | 2019–2024 | 1998–2024 | Mesma série do BLS, copiada das tabelas do FRED |
| Renda per capita (BEA) | 2019–2024 | 1998–2024 | Mesma série do BEA, copiada das tabelas do FRED |

Os arquivos do WONDER e do FRED estão em `reports/attachments/`, porque não dá para baixá-los pelos notebooks. Os filtros usados no WONDER estão no [dicionário de dados](data_dictionary.md#fontes-do-painel-19982024).

## Decisões

1. **Começar em 1999.** É o primeiro ano do WONDER com a classificação de doenças atual (CID-10). Antes disso o CDC usava a CID-9, com outros códigos para homicídio, e a série teria uma quebra no meio.
2. **Trocar de fonte em 2019.** WONDER e `fpsi-y8tj` têm 2019 e 2020. O número de mortes é igual nos dois anos e a taxa de 2019 também. Em 2020 a taxa muda até 0,3 ponto, porque o WONDER usa outra estimativa de população. Usamos o WONDER até 2018.
3. **Tirar o 11 de setembro.** O WONDER conta essas mortes como homicídio. Sem o desconto, a taxa de Nova York em 2001 seria 14,8 em vez de 5,5. Descontamos as mortes por terrorismo de 2001 em nove estados.
4. **Deixar vazias as células suprimidas.** O CDC não divulga contagens de 1 a 9 mortes. São 11 estado-anos de estados pequenos (Vermont, North Dakota, Wyoming e New Hampshire). Não inventamos valor para eles; o modelo simplesmente não os usa como resposta.
5. **Incluir 1998 sem taxa.** O modelo compara a taxa de um ano com as regras e a economia do ano anterior. Para usar 1999, precisamos das regras, do desemprego e da renda de 1998.

## O que mudou no resultado

| | 2020–2024 (semana 2) | 1999–2024 (agora) |
| --- | ---: | ---: |
| Observações no modelo | 250 | 1.289 |
| Registros restritivos | 0,071 (−0,072 a 0,213) | −0,043 (−0,110 a 0,023) |
| Registros permissivos | −0,251 (−0,904 a 0,403) | 0,168 (−0,152 a 0,488) |
| Mudanças de um ano para o outro nos restritivos | 40, em 23 estados | 224, em todos os 50 estados |
| Mudanças de um ano para o outro nos permissivos | 8, em 8 estados | 59, em 36 estados |

Os intervalos continuam passando pelo zero: a conclusão não mudou, a associação segue **sem direção clara**. A diferença é a precisão. Os intervalos caíram para menos da metade da largura, então os dados agora descartam associações grandes que antes ainda eram possíveis. O resultado também ficou estável nos testes do notebook 07: com 2019–2024, o sinal dos permissivos mudava conforme o dia de corte; com 1999–2024, não muda.

Rodando o modelo novo só com 2019–2024, os coeficientes saem iguais aos da semana 2. Isso mostra que a mudança veio dos anos acrescentados, não de diferença no código ou nos dados recentes.

## Cuidados

- A série de 1999–2018 tem 71 estado-anos com menos de 20 mortes. A taxa deles é instável (o CDC nem mostra a taxa no WONDER). Estão marcados em `homicide_note`.
- A RAND lança regras federais em cada estado. Isso aparece como saltos em todos os estados em 1998 (checagem nacional de antecedentes) e 2004 (fim da proibição federal de armas de assalto). O efeito de ano absorve os dois.
- A renda é nominal. Entre 1998 e 2024 ela quase triplica, mas a inflação é a mesma para todos os estados e o efeito de ano também a absorve.
