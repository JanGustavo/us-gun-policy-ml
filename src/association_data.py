"""Preparação da base estado-ano para a pergunta principal da AV2."""

import pandas as pd


# 1998 entra só como "ano anterior" de 1999: não tem taxa de homicídios.
YEARS = range(1998, 2025)
HOMICIDE_YEARS = range(1999, 2025)
# Até 2018 a taxa vem do CDC WONDER; de 2019 em diante, da tabela fpsi-y8tj do CDC.
WONDER_LAST_YEAR = 2018
# Colunas que podem ficar vazias no painel (1998 e células suprimidas pelo CDC).
HOMICIDE_COLUMNS = ["homicide_rate", "homicide_count", "homicide_note"]


def _dates(table, prefix):
    parts = table[[f"{prefix} Year", f"{prefix} Month", f"{prefix} Day"]].copy()
    parts.columns = ["year", "month", "day"]
    return pd.to_datetime(parts, errors="coerce")


def count_rand_records(laws, states, years=YEARS, month=12, day=31):
    """Conta registros substantivos vigentes em 31/12, por estado e ano.

    Cada Law ID é um registro da RAND, não necessariamente uma lei distinta.
    Repeal e See note são eventos/notas, e não regras vigentes para esta medida.
    month e day mudam o dia de corte (padrão 31/12), para testar outras datas.
    """
    required = {
        "Law ID", "State", "Type of Change", "Effect",
        "Effective Date Year", "Effective Date Month", "Effective Date Day",
        "Supersession Date Year", "Supersession Date Month", "Supersession Date Day",
    }
    missing = required - set(laws.columns)
    if missing:
        raise ValueError(f"Colunas RAND ausentes: {sorted(missing)}")
    if laws["Law ID"].duplicated().any():
        raise ValueError("Law ID duplicado na base RAND")

    selected = laws[laws["Type of Change"].isin(["Implement", "Modify"])].copy()
    selected = selected[selected["State"].isin(states)]
    if not selected["Effect"].isin(["Restrictive", "Permissive"]).all():
        raise ValueError("Há registros RAND sem classificação de efeito conhecida")
    selected["start"] = _dates(selected, "Effective Date")
    selected["end"] = _dates(selected, "Supersession Date")
    if selected["start"].isna().any():
        raise ValueError("Há registros RAND sem data inicial válida")
    if selected["Supersession Date Year"].notna().sum() != selected["end"].notna().sum():
        raise ValueError("Há registros RAND com data de substituição incompleta")

    rows = []
    for year in years:
        cutoff = pd.Timestamp(year=year, month=month, day=day)
        active = selected[(selected["start"] <= cutoff) &
                          (selected["end"].isna() | (selected["end"] > cutoff))]
        counts = active.groupby(["State", "Effect"])["Law ID"].nunique().unstack(fill_value=0)
        for state in sorted(states):
            restrictive = int(counts.loc[state, "Restrictive"]) if state in counts.index and "Restrictive" in counts else 0
            permissive = int(counts.loc[state, "Permissive"]) if state in counts.index and "Permissive" in counts else 0
            rows.append({"state": state, "year": year,
                         "restrictive_records": restrictive,
                         "permissive_records": permissive,
                         "total_law_records": restrictive + permissive})
    return pd.DataFrame(rows).sort_values(["state", "year"]).reset_index(drop=True)


def build_homicide_table(fpsi, wonder, terrorism):
    """Junta as duas séries do CDC em uma taxa por estado e ano (1999–2024).

    fpsi: tabela fpsi-y8tj (colunas name, period, rate, count_sup), usada de 2019 em diante.
    wonder: exportação do CDC WONDER (state, year, deaths, population, crude_rate, flag),
    usada até 2018. A taxa é recalculada com mortes/população para cobrir as linhas que o
    WONDER marca como "Unreliable" (menos de 20 mortes) e não mostra a taxa.
    terrorism: mortes por terrorismo em 2001 (state, year, terrorism_deaths). O WONDER conta
    o 11 de setembro (*U01) como homicídio; tiramos essas mortes para não misturar o ataque
    com a violência comum. Células suprimidas pelo CDC (1 a 9 mortes) ficam sem taxa.
    """
    recent = fpsi.rename(columns={"name": "state", "period": "year",
                                  "rate": "homicide_rate", "count_sup": "homicide_count"})
    recent = recent[["state", "year", "homicide_rate", "homicide_count"]].copy()
    recent["year"] = recent["year"].astype(int)
    recent = recent[recent["year"] > WONDER_LAST_YEAR]
    recent["homicide_source"] = "CDC fpsi-y8tj"
    recent["terrorism_removed"] = 0

    old = wonder[wonder["year"] <= WONDER_LAST_YEAR].merge(
        terrorism, on=["state", "year"], how="left", validate="one_to_one")
    old["terrorism_removed"] = old["terrorism_deaths"].fillna(0).astype(int)
    old["homicide_count"] = old["deaths"] - old["terrorism_removed"]
    old["homicide_rate"] = (old["homicide_count"] / old["population"] * 100_000).round(1)
    old["homicide_source"] = "CDC WONDER"
    if old.loc[old["flag"].eq("Suppressed"), "deaths"].notna().any():
        raise ValueError("Linha suprimida do WONDER com contagem preenchida")

    columns = ["state", "year", "homicide_rate", "homicide_count", "homicide_source", "terrorism_removed"]
    result = pd.concat([old[columns], recent[columns]], ignore_index=True)
    result["homicide_count"] = result["homicide_count"].astype("Int64")
    notes = pd.Series("", index=result.index)
    notes[result["homicide_count"].isna()] = "suprimido pelo CDC (1 a 9 mortes)"
    notes[result["homicide_count"].lt(20).fillna(False)] = "menos de 20 mortes (taxa instável)"
    notes[result["terrorism_removed"].gt(0)] = "sem as mortes de 11/09/2001"
    result["homicide_note"] = notes.replace("", pd.NA)

    if result.duplicated(["state", "year"]).any():
        raise ValueError("Estado-ano repetido na série de homicídios")
    years = sorted(result["year"].unique())
    if years != list(range(years[0], years[-1] + 1)):
        raise ValueError(f"Anos faltando na série de homicídios: {years}")
    per_year = result.groupby("year")["state"].nunique()
    if per_year.nunique() != 1:
        raise ValueError("Nem todo ano tem os mesmos estados na série de homicídios")
    return result.sort_values(["state", "year"]).reset_index(drop=True)


def build_association_table(homicide, counts):
    """Une homicídios e contagem RAND pelo mesmo estado e ano; não cria alvo futuro.

    A grade de estados e anos vem da contagem RAND. Anos anteriores à série de homicídios
    (1998) e células suprimidas ficam com a taxa vazia. Um estado-ano que falte na série
    de homicídios dentro do período dela é erro.
    """
    if counts.duplicated(["state", "year"]).any():
        raise ValueError("Estado-ano repetido na contagem RAND")
    states, years = counts["state"].nunique(), counts["year"].nunique()
    if states != 50 or len(counts) != states * years:
        raise ValueError(f"Cobertura inesperada: {len(counts)} linhas e {states} estados na RAND")

    homicide = homicide[homicide["state"].isin(counts["state"])].copy()
    homicide["year"] = homicide["year"].astype(int)
    keep = [c for c in ["state", "year", *HOMICIDE_COLUMNS] if c in homicide.columns]
    result = counts.merge(homicide[keep], on=["state", "year"], how="left",
                          validate="one_to_one", indicator=True)
    expected = result["year"] >= homicide["year"].min()
    lost = result[expected & result["_merge"].eq("left_only")]
    if len(lost):
        raise ValueError(f"Cobertura inesperada: {len(lost)} estado-anos sem linha de homicídios")
    result = result.drop(columns="_merge").sort_values(["state", "year"]).reset_index(drop=True)
    if not (result["total_law_records"] == result["restrictive_records"] + result["permissive_records"]).all():
        raise ValueError("Contagem RAND inconsistente")
    return result


def build_policy_panel(homicide, counts, ccw, background, unemployment, income):
    """Integra as quatro fontes do projeto por estado e mesmo ano."""
    result = build_association_table(homicide, counts)
    for other in (ccw, background, unemployment, income):
        result = result.merge(other, on=["state", "year"], how="inner", validate="one_to_one")
    result = result.sort_values(["state", "year"]).reset_index(drop=True)
    if len(result) != len(counts) or result["state"].nunique() != 50:
        raise ValueError("Cobertura incompleta após integrar as quatro fontes")
    predictors = result.drop(columns=[c for c in HOMICIDE_COLUMNS if c in result.columns])
    if predictors.isna().any().any():
        raise ValueError("Há valores ausentes nas regras ou na economia do painel")
    return result
