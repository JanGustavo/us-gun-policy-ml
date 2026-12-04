# COMEÇAR AQUI · AV2

A pergunta principal é: **os registros de regras estaduais sobre armas da RAND têm relação com a taxa de homicídios nos estados americanos?** Para fazer uma comparação menos desigual, usamos também desemprego (BLS) e renda por pessoa (BEA). O notebook 06 examina a associação entre regras vigentes no fim de um ano e a taxa de homicídios do ano seguinte. Ele **não identifica um impacto causal direto**.

## Ordem: 01 → 02 → 03 → 04 → 05 → 06 → 07 → 08 → 09 → 10

| Notebook | O que faz | O que conferir |
| --- | --- | --- |
| `01_cdc.ipynb` | Junta homicídios totais do CDC WONDER (1999–2018) e da tabela `fpsi-y8tj` (2019–2024). | 1.300 estado-anos nos 50 estados; 11 sem taxa (suprimidos pelo CDC). |
| `02_rand.ipynb` | Lê a RAND, prepara categorias de porte/antecedentes e conta registros vigentes de 1998 a 2024. | Três CSVs RAND, cada um com 1.350 linhas. |
| `03_bls.ipynb` | Prepara desemprego estadual. | 1.350 linhas. |
| `04_bea.ipynb` | Prepara renda pessoal por habitante. | 1.350 linhas. |
| `05_integracao.ipynb` | Junta as quatro fontes por estado e mesmo ano. | **1.350 linhas e 16 colunas**; 1.289 com taxa de homicídios. |
| `06_modelos.ipynb` | Ajusta um modelo de associação com estado, ano, desemprego e renda, e compara com o painel curto. | 1.289 observações; os dois intervalos passam pelo zero. |
| `07_revisao_rand.ipynb` | Confere as datas da RAND e refaz o modelo com outros dias de corte. | 613 registros novos entre 1998 e 2024; nenhum intervalo fora do zero. |
| `08_graficos.ipynb` | Faz os gráficos de homicídios e regras por estado e ano. | Cinco figuras em `reports/figures/`. |
| `09_previsao_treino.ipynb` | Monta a tabela de previsão, divide por ano e treina três modelos (entrega de 20/11). | 1.175 linhas; 675/200/300 em treino/validação/teste; nenhum modelo abaixo de 0,591 na validação. |
| `10_previsao_refino_erro.ipynb` | Refina os modelos, testa em 2019–2024 e analisa o erro (entrega de 27/11). Leva cerca de um minuto. | MAE 0,880 do modelo final contra 0,885 da referência; cinco figuras `previsao_*.png`. |

Os notebooks 01 a 08 têm **três blocos de código**; o 09 e o 10 têm quatro e cinco blocos. O resultado da previsão está em [reports/previsao_resultados.md](reports/previsao_resultados.md). O resumo do que achamos na semana 2 está em [reports/semana2_relatorio.md](reports/semana2_relatorio.md), e o que mudou com o período 1999–2024 está em [reports/ampliacao_1999_2024.md](reports/ampliacao_1999_2024.md). Execute os blocos na ordem, lendo o texto entre eles. Também é possível usar **Run → Run All Cells** em um notebook de cada vez, depois de concluir o anterior. Se o Jupyter já estava aberto quando o arquivo mudou, feche a aba sem salvar e reabra o notebook do disco.

## Arquivos necessários

- `01`: internet na primeira execução, para baixar a tabela `fpsi-y8tj` do CDC (fica salva em `data/raw/cdc_homicides_2019_2024.csv`). Os anos de 1999 a 2018 vêm de `reports/attachments/cdc_wonder_homicides_1999_2020.csv` e `cdc_wonder_terrorism_2001.csv`, já no repositório.
- `02`: `reports/attachments/TL-A243-2-v4 State Firearm Law Database 6.0.xlsx`, já no repositório.
- `03`: usa `data/raw/staadata/staadata.xlsx` (do ZIP do [BLS](https://www.bls.gov/lau/tables.htm)) se ele existir; senão, `reports/attachments/fred_bls_unemployment_1998_2024.csv`, já no repositório.
- `04`: usa `data/raw/bea/personal_income.csv` (tabela SAINC1, *Per capita personal income (dollars)*, do [BEA](https://apps.bea.gov/itable/?ReqID=70&step=1)) se ele existir e tiver os anos de 1998 a 2024; senão, `reports/attachments/fred_bea_income_per_capita_1998_2024.csv`.

Os arquivos brutos de BLS/BEA e os arquivos processados **não são enviados ao Git**. Com os anexos, uma cópia nova do repositório roda do 01 ao 10 sem baixar nada além da tabela do CDC. Os notebooks 03/04 informam na tela qual origem usaram.

## Abrir o JupyterLab

Na pasta raiz do projeto:

```bash
source .venv/bin/activate
jupyter lab
```

Se `.venv` não existir, crie o ambiente e instale `requirements.txt` antes. Abra a pasta `notebooks/` no navegador.

## Como interpretar o resultado

A variável de homicídios é uma **taxa por 100 mil habitantes**, não a contagem de todos os crimes. Cada `Law ID` é um registro RAND, não necessariamente uma lei aprovada distinta. Contamos registros `Implement` e `Modify` vigentes em **31 de dezembro** de cada ano, separados em `Restrictive` e `Permissive`.

O 06 compara mudanças **dentro do mesmo estado**, considera diferenças gerais entre anos e usa desemprego e renda do ano anterior. Isso controla algumas diferenças observadas e características estáveis do estado; **não mede cultura diretamente** nem elimina todos os fatores que podem influenciar homicídios e legislação. Os intervalos atuais das duas contagens incluem zero, com 2019–2024 e com 1999–2024: a direção da associação é inconclusiva. Não respondemos “as leis causam aumento ou queda” com um sim ou não.

O 09 e o 10 fazem outra pergunta: se as regras ajudam a **prever** a taxa do ano seguinte. Não ajudam: o melhor modelo empatou com repetir a taxa do ano anterior, com ou sem as leis. Prever bem ou mal também não é prova de causa.

O experimento anterior de previsão, com 2019–2024, foi preservado em `notebooks/arquivo/06_previsao_anterior.ipynb` e `reports/experiment_results.md`; seus resultados não são a resposta da pergunta atual.

Para executar os testes do código:

```bash
.venv/bin/python -m unittest discover -s tests -v
```
