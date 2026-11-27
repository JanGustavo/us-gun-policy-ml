# Dicionário de Dados

## Base principal da AV2: relação entre regras e homicídios

O fluxo atual gera `data/processed/us_gun_policy_panel_1998_2024.csv` com **1.350 linhas e 16 colunas**, uma por estado e ano (50 estados × 1998–2024). O notebook 05 integra CDC, RAND, BLS e BEA pelo mesmo estado e ano. Até a semana 2 o painel ia só de 2019 a 2024 (`us_gun_policy_panel_2019_2024.csv`, 300 linhas e 15 colunas).

A taxa de homicídios começa em 1999. A linha de 1998 existe só para dar ao modelo as regras e a economia do "ano anterior" de 1999, então a taxa dela fica vazia. Também ficam sem taxa 11 estado-anos que o CDC suprime por terem de 1 a 9 mortes (New Hampshire 2002; North Dakota 2001, 2002 e 2008; Vermont 2002 e 2009 a 2012; Wyoming 2006 e 2010). Ao todo, 1.289 linhas têm taxa.

| Coluna | Significado |
| --- | --- |
| `state` | Estado americano; Washington, D.C., não entra. |
| `year` | Ano de referência. |
| `homicide_rate` | Taxa de homicídios totais por 100 mil habitantes, do CDC. Vazia em 1998 e nas células suprimidas. |
| `homicide_count` | Número de homicídios totais, do CDC; mantido como contexto. |
| `homicide_note` | Observação sobre a taxa: `suprimido pelo CDC (1 a 9 mortes)`, `menos de 20 mortes (taxa instável)` ou `sem as mortes de 11/09/2001`. Vazia nas demais linhas. |
| `restrictive_records` | Quantidade de `Law ID` da RAND classificados como `Restrictive` e vigentes em 31/12. |
| `permissive_records` | Quantidade de `Law ID` classificados como `Permissive` e vigentes em 31/12. |
| `total_law_records` | Soma das duas contagens anteriores. |
| `ccw_shall_issue`, `ccw_permitless`, `ccw_may_issue`, `ccw_prohibited` | Categorias de porte da RAND, mantidas para consulta. |
| `background_handgun`, `background_longgun` | Indicadores RAND de verificação de antecedentes em vendas privadas. |
| `unemployment_rate` | Taxa anual de desemprego estadual do BLS. |
| `income_per_capita` | Renda pessoal anual por habitante, nominal, do BEA. |

Para contar, usamos registros `Implement` ou `Modify` com data inicial até 31/12 e sem substituição nessa data. Excluímos `Repeal` e `See note`. A unidade é **registro da RAND**, não lei aprovada distinta. A contagem mistura temas jurídicos diferentes; por isso, a soma total sozinha não mede quão restritivo é um estado. O notebook 06 usa as contagens, o desemprego e a renda do **ano anterior** para relacioná-los à taxa do ano seguinte. É uma análise de associação, sem conclusão causal.

## Fontes do painel 1998–2024

| Dado | Anos | Arquivo de entrada | Como foi obtido |
| --- | --- | --- | --- |
| Homicídios (CDC WONDER) | 1999–2018 (o arquivo vai até 2020) | `reports/attachments/cdc_wonder_homicides_1999_2020.csv` | Exportado à mão em <https://wonder.cdc.gov>, base *Underlying Cause of Death, 1999-2020* (D76). Agrupado por estado e ano; causa pela lista ICD-10 113, item `#Assault (homicide) (*U01-*U02,X85-Y09,Y87.1)`; taxa bruta. O WONDER não libera dados por estado pela API, por isso o arquivo fica no repositório. |
| Terrorismo em 2001 (CDC WONDER) | 2001 | `reports/attachments/cdc_wonder_terrorism_2001.csv` | Mesma base, capítulo ICD-10 `U00-U99` (no período, só os códigos de terrorismo *U01-*U03). Estados com menos de 10 mortes aparecem suprimidos e não são descontados. |
| Homicídios (CDC fpsi-y8tj) | 2019–2024 | `data/raw/cdc_homicides_2019_2024.csv` | Baixado pela API no notebook 01, como antes. |
| Desemprego (BLS LAUS) | 1998–2024 | `reports/attachments/fred_bls_unemployment_1998_2024.csv` | Médias anuais do BLS copiadas das tabelas do FRED (séries `LAUST{código do estado}0000000000003A`). O notebook 03 usa o bruto do BLS quando ele está na máquina. |
| Renda per capita (BEA SAINC1) | 1998–2024 | `reports/attachments/fred_bea_income_per_capita_1998_2024.csv` | *Per capita personal income* do BEA copiada das tabelas do FRED (séries `{sigla}PCPI`). O notebook 04 usa o bruto do BEA quando ele está na máquina e tem todos os anos. |
| Regras (RAND) | 1998–2024 | `reports/attachments/TL-A243-2-v4 State Firearm Law Database 6.0.xlsx` | Mesma planilha de antes. |

Decisões tomadas ao juntar as fontes de homicídios:

- **Troca de fonte em 2019.** As duas tabelas têm 2019 e 2020. O número de mortes é igual nos dois anos; a taxa de 2019 também é igual, mas a de 2020 difere até 0,3 ponto porque o WONDER usa outra estimativa de população. Usamos o WONDER até 2018 e a `fpsi-y8tj` a partir de 2019.
- **Taxa recalculada.** Até 2018 a taxa é mortes ÷ população × 100 mil, arredondada em uma casa. É a mesma conta do WONDER (dá o mesmo valor em todas as linhas em que ele mostra a taxa) e cobre as 71 linhas com menos de 20 mortes, em que o WONDER esconde a taxa por considerá-la instável.
- **11 de setembro.** O WONDER conta essas mortes como homicídio (*U01). Tiramos as mortes por terrorismo de 2001 em nove estados (Nova York, Nova Jersey, Virgínia, Massachusetts, Connecticut, Maryland, Califórnia, Pensilvânia e Illinois). Sem isso, a taxa de Nova York em 2001 seria 14,8 em vez de 5,5.
- **Por que 1999.** O WONDER com ICD-10 começa em 1999. Antes disso a causa de morte usava a CID-9, com códigos diferentes, e a série teria uma quebra no meio.
- **Regras de uso do WONDER.** Os dados servem só para análise estatística. Não publicamos contagens de 1 a 9 mortes nem taxas calculadas a partir delas; essas células ficam vazias.

## Datasets e experimento anterior de previsão

Este arquivo explica o que cada coluna representa. Ele é mais detalhado que o README porque serve de consulta quando precisamos conferir os dados, mas não é necessário decorar os nomes técnicos para entender o trabalho.

## Dataset 01: Homicídios nos Estados Unidos

**Fonte:** Centers for Disease Control and Prevention (CDC)  
**Dataset:** Mapping Injury, Overdose, and Violence - State  
**Link:** <https://data.cdc.gov/d/fpsi-y8tj>  
**Unidade de análise desejada:** Estado e ano  
**Situação:** Coleta concluída e estrutura validada para 2019–2024. Os anos de 1999 a 2018 vêm do CDC WONDER (ver "Fontes do painel 1998–2024").

### Variáveis planejadas

| Variável | Descrição |
| --- | --- |
| `state` | Estado americano |
| `year` | Ano de referência |
| `homicide_count` | Número anual de homicídios |
| `homicide_rate` | Taxa anual de homicídios por 100 mil habitantes |

Esses são os nomes padronizados que pretendemos utilizar no projeto. Os nomes originais das colunas serão identificados após a inspeção do dataset.

### Critérios de seleção

- Utilizar inicialmente os 50 estados americanos.
- Selecionar registros anuais, não períodos móveis de 12 meses.
- Utilizar homicídios totais, independentemente do meio utilizado.
- Preferir taxas brutas por 100 mil habitantes para a variável-alvo.
- Verificar a existência de dados provisórios, ausentes ou suprimidos.
- Registrar os anos disponíveis antes de definir o período da pesquisa.

### Observações

A base utiliza informações de mortalidade do National Vital Statistics System (NVSS).

Homicídios, suicídios e mortes por intervenção legal não devem ser somados indiscriminadamente.

A cobertura temporal foi confirmada de 2019 a 2024, com registros dos 50 estados. Ainda será necessário verificar possíveis revisões e o caráter definitivo das informações.

## Coleta 01: CDC - Homicídios

**Fonte:** Centers for Disease Control and Prevention (CDC)  
**Dataset:** Mapping Injury, Overdose, and Violence - State  
**Arquivo:** `data/raw/cdc_homicides_2019_2024.csv`  
**Período:** 2019 a 2024  
**Indicador:** `All_Homicide`  
**Data da coleta:** 02/11/2026

### Resultado da validação inicial

- 306 registros originais, incluindo Washington, D.C.
- 300 registros referentes aos 50 estados americanos.
- 50 estados representados em cada ano.
- Nenhum registro duplicado por estado e ano.
- Nenhuma taxa ou contagem ausente nos 300 registros analisados.

### Campos utilizados

| Campo original | Significado |
| --- | --- |
| `geoid` | Código geográfico do estado |
| `name` | Nome do estado |
| `period` | Ano de referência |
| `count_sup` | Contagem de homicídios |
| `rate` | Taxa de homicídios por 100 mil habitantes |
| `data_as_of` | Data de referência da versão dos dados |

### Decisões metodológicas

- Utilizar `All_Homicide`, sem misturar suicídios e outras causas de morte.
- Excluir Washington, D.C. apenas na etapa de processamento.
- Preservar o CSV original sem alterações.
- Utilizar a taxa de homicídios como variável-alvo.
- Documentar possíveis revisões dos dados e verificar seu caráter final ou provisório.

## Dataset 02: Legislação de porte oculto (RAND)

**Fonte:** RAND State Firearm Law Database 6.0  
**Período:** 1998 a 2024 (2019 a 2024 até a semana 2)  
**Arquivo processado:** `data/processed/rand_ccw_1998_2024.csv`  
**Unidade de análise:** Estado e ano

### Variáveis

| Variável | Descrição |
| --- | --- |
| `state` | Estado americano |
| `year` | Ano de referência |
| `ccw_shall_issue` | Existência de regime de licença do tipo shall issue (licença concedida quando os requisitos são cumpridos) |
| `ccw_permitless` | Existência de modalidade de porte oculto sem exigência de licença |
| `ccw_may_issue` | Existência de regime de licença do tipo may issue (licença depende de avaliação da autoridade) |
| `ccw_prohibited` | Existência de registro de proibição de porte oculto |

As variáveis utilizam 1 para presença e 0 para ausência da modalidade identificada nos registros da RAND.

### Tratamento realizado

- Seleção da categoria `carrying a concealed weapon (ccw)`.
- Identificação das modalidades por estado e ano.
- Exclusão de Washington, D.C., do arquivo processado.
- Validação de 300 observações, sem duplicações ou combinações sem modalidade identificada.
- Identificação de uma observação com modalidades simultâneas.

**Limitação:** a codificação utiliza os anos de entrada em vigor e substituição como aproximação anual, sem considerar datas específicas dentro do ano. O arquivo representa uma versão inicial da transformação, sujeita a validação metodológica antes do treinamento.

### Classificação anual das leis de porte de armas (CCW)

Os indicadores de porte de armas foram construídos a partir da RAND State
Firearm Law Database 6.0.

Foram consideradas quatro modalidades: `shall_issue`, `may_issue`,
`permitless` e `prohibited`.

Para esta análise, utilizamos uma classificação anual do regime de porte,
tomando como referência a situação vigente ao final de cada ano (31 de
dezembro).

A verificação das transições de 2019 a 2023 identificou 18 mudanças de
modalidade: 12 para `permitless` e seis de `may_issue` para `shall_issue`.
Todas apresentaram correspondência com os anos de alteração registrados na
RAND.

As seis mudanças de `may_issue` para `shall_issue` em 2022 estão associadas à
decisão judicial *New York State Rifle & Pistol Association v. Bruen*, de 23 de
junho de 2022.

**Limitações:** a classificação não representa necessariamente o regime vigente
durante os 12 meses de cada ano. Além disso, `permitless` não significa que um
estado deixou de emitir licenças opcionais, e uma mudança de classificação não
representa necessariamente uma nova lei aprovada pelo Legislativo.

A conferência realizada verificou as transições observadas na base
supervisionada, mas não substitui uma auditoria completa de todos os registros
legislativos.

## Dataset 03: Verificação de antecedentes (RAND)

**Fonte:** RAND State Firearm Law Database 6.0  
**Período:** 1998 a 2024 (2019 a 2024 até a semana 2)  
**Arquivo processado:** `data/processed/rand_background_1998_2024.csv`  
**Categoria:** `background checks`  
**Subtipo:** `private sales : point of sale`  
**Unidade de análise:** Estado e ano

### Variáveis

| Variável | Descrição |
| --- | --- |
| `state` | Estado americano |
| `year` | Ano de referência |
| `background_handgun` | Exigência estadual identificada para vendas privadas de armas curtas |
| `background_longgun` | Exigência estadual identificada para vendas privadas de armas longas |

### Tratamento realizado

- Selecionados os registros do subtipo `private sales : point of sale`.
- Consideradas as datas de entrada em vigor e substituição.
- Registros classificados como `Repeal` não foram considerados exigências vigentes.
- Registros do tipo `handgun and long gun` foram considerados para ambas as variáveis.
- Excluído Washington, D.C., para manter os 50 estados.
- Geradas 300 observações, sem duplicações por estado e ano.

### Resultado da validação inicial

Em 2024, a codificação identificou:

- 18 estados com exigência relativa a armas curtas.
- 17 estados com exigência relativa a armas longas.
- North Carolina apresentou mudança de 1 para 0 na variável de armas curtas em 2023, consistente com a revogação registrada pela RAND.

### Limitações

As variáveis representam exclusivamente o subtipo legislativo analisado, não todas as exigências estaduais ou federais de verificação de antecedentes.

A transformação utiliza uma aproximação anual das datas de vigência e ainda necessita de validação adicional antes do treinamento.

## BLS: desemprego

BLS LAUS, médias anuais estaduais de 1998–2024. `unemployment_rate` é porcentagem anual. Arquivo processado `data/processed/bls_unemployment_1998_2024.csv`: 1.350 estado-anos, sem duplicações ou ausência de taxa.

## BEA: renda pessoal per capita

BEA SAINC1, `Per capita personal income (dollars)`. `income_per_capita` é renda **nominal**, não renda mediana, nem ajustada pela inflação. Como a inflação é a mesma para todos os estados, o efeito de ano do modelo a absorve. Arquivo processado `data/processed/bea_income_1998_2024.csv`: 1.350 estado-anos, sem duplicações ou ausência.

## Versão supervisionada V3

`data/processed/us_gun_policy_supervised_v3.csv`: 250 × 13, entradas de 2019–2023 e taxa alvo `homicide_rate_next_year` de 2020–2024. `homicide_count` permanece na tabela, porém não é variável preditora nos modelos atuais; `state` e `year` são chaves. A usa `homicide_rate`, `unemployment_rate`, `income_per_capita`. B acrescenta `ccw_permitless`, `ccw_may_issue`, `background_handgun`, `background_longgun`, usando `ccw_shall_issue` como categoria implícita de referência; `ccw_prohibited` não variou no treino.

As quatro categorias CCW somaram exatamente 1 nas 250 observações supervisionadas verificadas, **não** necessariamente nos 300 registros de 2019–2024; Louisiana 2024 apresentou sobreposição. A vigência jurídica foi aproximada pelo ano, e a convenção de fim de ano precisa de validação com datas completas.
