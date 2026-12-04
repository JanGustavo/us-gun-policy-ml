"""Previsão da taxa de homicídios de um estado no ano t com dados até t-1.

Tudo o que entra como variável de entrada é conhecido no fim do ano anterior:
taxas de homicídio de t-1 e t-2, economia de t-1 e regras RAND em vigor em
31/12 de t-1. A divisão é por ano (treino antes, teste depois) para imitar uma
previsão de verdade.
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

TARGET = "homicide_rate"

HISTORY = ["rate_lag1", "rate_lag2", "change_lag1", "national_rate_lag1", "national_change_lag1"]
ECONOMY = ["unemployment_lag1", "income_10k_lag1"]
LAWS = ["restrictive_lag1", "permissive_lag1", "ccw_permitless_lag1", "ccw_may_issue_lag1",
        "ccw_prohibited_lag1", "background_handgun_lag1", "background_longgun_lag1"]

FEATURE_SETS = {
    "histórico": HISTORY,
    "histórico + economia": HISTORY + ECONOMY,
    "histórico + economia + leis": HISTORY + ECONOMY + LAWS,
}

TRAIN_END = 2014   # treino: 2001–2014
VALID_END = 2018   # validação: 2015–2018; teste: 2019–2024


def build_prediction_table(panel):
    """Uma linha por estado-ano com a resposta do ano t e entradas de t-1 e t-2.

    `change_lag1` é a mudança da taxa do estado de t-2 para t-1, e
    `national_change_lag1` a mesma mudança na média dos estados.

    Linhas sem resposta ou sem as taxas de t-1/t-2 (1998–2000 e vizinhas das
    células suprimidas pelo CDC) ficam de fora.
    """
    needed = {"state", "year", TARGET, "homicide_count", "unemployment_rate", "income_per_capita",
              "restrictive_records", "permissive_records", "ccw_permitless", "ccw_may_issue",
              "ccw_prohibited", "background_handgun", "background_longgun"}
    missing = needed - set(panel.columns)
    if missing:
        raise ValueError(f"Colunas ausentes: {sorted(missing)}")
    data = panel.sort_values(["state", "year"]).reset_index(drop=True)
    if data.duplicated(["state", "year"]).any():
        raise ValueError("Estado-ano duplicado")
    if not data.groupby("state")["year"].diff().dropna().eq(1).all():
        raise ValueError("Anos não consecutivos dentro de um estado")

    # média nacional (simples, entre estados com taxa) do ano anterior
    national = data.groupby("year")[TARGET].mean().rename("national_rate")
    data = data.join(national, on="year")

    by_state = data.groupby("state")
    lagged = pd.DataFrame({
        "rate_lag1": by_state[TARGET].shift(1),
        "rate_lag2": by_state[TARGET].shift(2),
        "count_lag1": by_state["homicide_count"].shift(1),
        "national_rate_lag1": by_state["national_rate"].shift(1),
        "national_rate_lag2": by_state["national_rate"].shift(2),
        "unemployment_lag1": by_state["unemployment_rate"].shift(1),
        "income_10k_lag1": by_state["income_per_capita"].shift(1) / 10000,
        "restrictive_lag1": by_state["restrictive_records"].shift(1),
        "permissive_lag1": by_state["permissive_records"].shift(1),
        "ccw_permitless_lag1": by_state["ccw_permitless"].shift(1),
        "ccw_may_issue_lag1": by_state["ccw_may_issue"].shift(1),
        "ccw_prohibited_lag1": by_state["ccw_prohibited"].shift(1),
        "background_handgun_lag1": by_state["background_handgun"].shift(1),
        "background_longgun_lag1": by_state["background_longgun"].shift(1),
    })
    lagged["change_lag1"] = lagged["rate_lag1"] - lagged["rate_lag2"]
    lagged["national_change_lag1"] = lagged["national_rate_lag1"] - lagged["national_rate_lag2"]
    table = pd.concat([data[["state", "year", TARGET, "homicide_count"]], lagged], axis=1)
    all_features = FEATURE_SETS["histórico + economia + leis"]
    table = table.dropna(subset=[TARGET, *all_features]).reset_index(drop=True)
    return table


def split_by_year(table, train_end=TRAIN_END, valid_end=VALID_END):
    """Treino até train_end, validação até valid_end, teste depois."""
    train = table[table["year"] <= train_end]
    valid = table[(table["year"] > train_end) & (table["year"] <= valid_end)]
    test = table[table["year"] > valid_end]
    return train.reset_index(drop=True), valid.reset_index(drop=True), test.reset_index(drop=True)


def make_model(name, **params):
    if name == "Ridge":
        return Pipeline([("escala", StandardScaler()), ("modelo", Ridge(alpha=params.get("alpha", 1.0)))])
    if name == "Floresta aleatória":
        return RandomForestRegressor(n_estimators=params.get("n_estimators", 300),
                                     min_samples_leaf=params.get("min_samples_leaf", 5),
                                     max_features=params.get("max_features", 1.0),
                                     random_state=0, n_jobs=-1)
    if name == "Gradient boosting":
        return GradientBoostingRegressor(n_estimators=params.get("n_estimators", 300),
                                         learning_rate=params.get("learning_rate", 0.05),
                                         max_depth=params.get("max_depth", 3),
                                         subsample=params.get("subsample", 0.8),
                                         random_state=0)
    raise ValueError(f"Modelo desconhecido: {name}")


MODEL_NAMES = ["Ridge", "Floresta aleatória", "Gradient boosting"]


def fit_predict(name, train, test, features, target_mode="nivel", **params):
    """Treina em `train` e prevê `test`.

    target_mode="nivel" prevê a taxa; "variacao" prevê a mudança em relação a
    t-1 e soma de volta. A segunda forma deixa as árvores prever valores fora
    da faixa vista no treino.
    """
    if target_mode not in {"nivel", "variacao"}:
        raise ValueError("target_mode deve ser 'nivel' ou 'variacao'")
    y = train[TARGET] - train["rate_lag1"] if target_mode == "variacao" else train[TARGET]
    model = make_model(name, **params).fit(train[features], y)
    prediction = model.predict(test[features])
    if target_mode == "variacao":
        prediction = prediction + test["rate_lag1"].to_numpy()
    return model, prediction


def naive_prediction(test):
    """Referência: repete a taxa do ano anterior."""
    return test["rate_lag1"].to_numpy(dtype=float)


def metrics(y_true, y_pred):
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    return {
        "MAE": mean_absolute_error(y_true, y_pred),
        "RMSE": float(np.sqrt(mean_squared_error(y_true, y_pred))),
        "viés": float(np.mean(y_pred - y_true)),
        "n": int(len(y_true)),
    }


def expanding_window(table, name, features, years, target_mode="nivel", **params):
    """Para cada ano de teste, treina com todos os anos anteriores e prevê esse ano."""
    pieces = []
    for year in years:
        train = table[table["year"] < year]
        test = table[table["year"] == year]
        _, prediction = fit_predict(name, train, test, features, target_mode, **params)
        pieces.append(test.assign(previsto=prediction))
    return pd.concat(pieces, ignore_index=True)


PARAM_GRID = {
    "Ridge": [{"alpha": a} for a in (0.1, 1, 10, 100, 1000, 10000)],
    "Floresta aleatória": [{"min_samples_leaf": leaf, "max_features": mf}
                           for leaf in (1, 5, 20) for mf in (0.33, 1.0)],
    "Gradient boosting": [{"max_depth": d, "learning_rate": lr, "n_estimators": 200}
                          for d in (2, 3) for lr in (0.02, 0.05)],
}


def grid_search(train, valid, features, grid=PARAM_GRID, modes=("nivel", "variacao")):
    """Testa cada combinação no treino e mede na validação. Não toca no teste."""
    rows = []
    for name, options in grid.items():
        for params in options:
            for mode in modes:
                _, prediction = fit_predict(name, train, valid, features, mode, **params)
                rows.append({"modelo": name, "alvo": mode, "parametros": params,
                             **metrics(valid[TARGET], prediction)})
    return pd.DataFrame(rows).sort_values("MAE", ignore_index=True)
