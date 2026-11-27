import unittest

import numpy as np
import pandas as pd

from src.association_model import fit_within_state


class AssociationModelTests(unittest.TestCase):
    def _panel(self):
        rng = np.random.default_rng(8)
        rows = []
        for state in range(50):
            for year in range(2019, 2025):
                rows.append({
                    "state": f"State {state}", "year": year,
                    "homicide_rate": 5 + state / 20 + (year - 2019) / 10 + rng.normal(0, 0.2),
                    "restrictive_records": state % 5 + (year - 2019) * (state % 3),
                    "permissive_records": state % 4 + ((year - 2019) // 2) * (state % 2),
                    "unemployment_rate": 3 + rng.normal(0, 0.5),
                    "income_per_capita": 40000 + 200 * state + 500 * (year - 2019) + rng.normal(0, 100),
                })
        return pd.DataFrame(rows)

    def test_current_year_law_count_does_not_enter_current_year_outcome(self):
        panel = self._panel()
        before = fit_within_state(panel)
        panel.loc[panel.year.eq(2024), "restrictive_records"] += 100
        after = fit_within_state(panel)
        np.testing.assert_allclose(before["estimate"], after["estimate"])

    def test_row_without_outcome_still_serves_as_previous_year(self):
        panel = self._panel()
        panel.loc[panel.state.eq("State 3") & panel.year.eq(2021), "homicide_rate"] = np.nan
        before = fit_within_state(panel)
        self.assertEqual(before["n_obs"].iloc[0], 50 * 5 - 1)
        panel.loc[panel.state.eq("State 3") & panel.year.eq(2021), "restrictive_records"] += 10
        after = fit_within_state(panel)
        self.assertFalse(np.allclose(before["estimate"], after["estimate"]))


if __name__ == "__main__":
    unittest.main()
