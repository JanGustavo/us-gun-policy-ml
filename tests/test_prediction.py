import unittest

import numpy as np
import pandas as pd

from src.prediction import (FEATURE_SETS, TARGET, build_prediction_table, fit_predict,
                            naive_prediction, split_by_year)


def _panel(years=range(1998, 2025), states=6):
    rng = np.random.default_rng(3)
    rows = []
    for s in range(states):
        for year in years:
            rows.append({
                "state": f"S{s}", "year": year,
                "homicide_rate": 4 + s / 2 + rng.normal(0, 0.3),
                "homicide_count": 100 + s,
                "unemployment_rate": 5 + rng.normal(0, 0.5),
                "income_per_capita": 40000 + 300 * (year - 1998),
                "restrictive_records": s + (year - 1998) // 5,
                "permissive_records": s % 3,
                "ccw_permitless": 0, "ccw_may_issue": int(s == 1), "ccw_prohibited": 0,
                "background_handgun": int(s % 2 == 0), "background_longgun": 0,
            })
    panel = pd.DataFrame(rows)
    panel.loc[panel.year.eq(1998), "homicide_rate"] = np.nan
    return panel


ALL = FEATURE_SETS["histórico + economia + leis"]


class PredictionTableTests(unittest.TestCase):
    def test_features_only_use_previous_years(self):
        panel = _panel()
        before = build_prediction_table(panel).set_index(["state", "year"])
        changed = panel.copy()
        mask = changed.year.eq(2010)
        for column in ["homicide_rate", "unemployment_rate", "income_per_capita",
                       "restrictive_records", "permissive_records", "ccw_may_issue"]:
            changed.loc[mask, column] += 7
        after = build_prediction_table(changed).set_index(["state", "year"])
        pd.testing.assert_frame_equal(before.xs(2010, level="year")[ALL],
                                      after.xs(2010, level="year")[ALL])
        self.assertFalse(np.allclose(before.xs(2011, level="year")["rate_lag1"],
                                     after.xs(2011, level="year")["rate_lag1"]))

    def test_rows_without_two_previous_rates_are_dropped(self):
        panel = _panel()
        panel.loc[panel.state.eq("S2") & panel.year.eq(2005), "homicide_rate"] = np.nan
        table = build_prediction_table(panel)
        self.assertEqual(table.year.min(), 2001)
        years_s2 = set(table.loc[table.state.eq("S2"), "year"])
        self.assertFalse({2005, 2006, 2007} & years_s2)
        self.assertIn(2008, years_s2)

    def test_split_is_ordered_in_time(self):
        train, valid, test = split_by_year(build_prediction_table(_panel()))
        self.assertLess(train.year.max(), valid.year.min())
        self.assertLess(valid.year.max(), test.year.min())
        self.assertEqual((train.year.min(), valid.year.min(), test.year.min(), test.year.max()),
                         (2001, 2015, 2019, 2024))

    def test_naive_repeats_previous_rate_and_change_mode_adds_it_back(self):
        table = build_prediction_table(_panel())
        train, _, test = split_by_year(table)
        np.testing.assert_allclose(naive_prediction(test), test["rate_lag1"])
        _, level = fit_predict("Ridge", train, test, ALL, "nivel", alpha=1e9)
        _, change = fit_predict("Ridge", train, test, ALL, "variacao", alpha=1e9)
        # com regularização enorme o modelo vira uma constante: média do treino
        np.testing.assert_allclose(level, train[TARGET].mean(), atol=1e-3)
        expected = test["rate_lag1"] + (train[TARGET] - train["rate_lag1"]).mean()
        np.testing.assert_allclose(change, expected, atol=1e-3)


if __name__ == "__main__":
    unittest.main()
