# Estado do projeto e próximos passos

## Pergunta principal

**Os registros de regras estaduais sobre armas da RAND têm relação com a taxa de homicídios nos estados americanos?** A taxa é por 100 mil habitantes. Usamos 50 estados e os anos 1999–2024 (regras e economia de 1998 a 2023, sempre do ano anterior).

## Concluído

- [x] Fontes CDC, RAND, BLS e BEA preparadas localmente.
- [x] Contagem reproduzível dos registros RAND vigentes em 31 de dezembro, separando restritivos e permissivos.
- [x] Painel integrado por estado e ano: 300 linhas e 15 colunas.
- [x] Modelo inicial que usa regras e economia do ano anterior e considera diferenças fixas entre estados e anos.
- [x] Testes de datas, cobertura da integração e ordem temporal do modelo.
- [x] Notebook v1.0 no Colab que abre CDC e RAND com Pandas.
- [x] Semana 2: execução repetida em ambiente limpo, com os mesmos coeficientes. Faltava `openpyxl` no `requirements.txt`.
- [x] Semana 2: revisão das datas de vigência e da contagem RAND (notebook 07).
- [x] Semana 2: gráficos por estado e ano (notebook 08) e [relatório](semana2_relatorio.md) com método, resultado e limitações.
- [x] Previsão (entregas de 20/11 e 27/11): divisão por ano, seleção e treino de três modelos (notebook 09), refino, teste em 2019–2024 e análise do erro (notebook 10). As regras não melhoram a previsão ([resultados](previsao_resultados.md)).
- [x] Período ampliado para 1999–2024 com o CDC WONDER e as séries do BLS e do BEA no FRED: 1.289 observações no modelo, em vez de 250 ([detalhes](ampliacao_1999_2024.md)).

## Próximos passos

1. Baixar de novo os brutos do BLS e do BEA em uma máquina nova e rodar o 03 e o 04 pelo caminho "bruto". Na semana 2 eles rodaram a partir dos CSVs processados.
2. Testar um tipo de regra por vez (por exemplo, só checagem de antecedentes ou só porte velado), decidindo antes quais tipos olhar para não escolher só o que der resultado.
3. Trocar a taxa de homicídios totais pela de homicídios por arma de fogo, tanto no modelo de associação quanto na previsão. O WONDER tem a série por estado desde 1999 (item `Assault (homicide) by discharge of firearms` da lista 113).
4. Voltar antes de 1999 exigiria a base do CDC com CID-9 (1979–1998), que usa outros códigos para homicídio. Só vale a pena se a quebra entre as duas classificações for tratada.
5. Montar os slides da apresentação a partir do relatório da semana 2, da [ampliação](ampliacao_1999_2024.md) e da [previsão](previsao_resultados.md).
6. Na previsão, testar outro período de validação (por exemplo, 2011–2014) para ver se a escolha do modelo muda.

O experimento antigo de previsão está preservado em `notebooks/arquivo/06_previsao_anterior.ipynb` e `reports/experiment_results.md`.
