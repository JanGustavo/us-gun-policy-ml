import unittest

import pandas as pd

from src.association_data import (build_association_table, build_homicide_table,
                                   build_policy_panel, count_rand_records)


class AssociationDataTests(unittest.TestCase):
    def test_count_uses_full_dates_and_excludes_repeals_and_notes(self):
        laws = pd.DataFrame([
            ["A", "Alabama", "Implement", "Restrictive", 2019, 1, 1, 2021, 12, 31],
            ["B", "Alabama", "Modify", "Permissive", 2021, 12, 31, None, None, None],
            ["C", "Alabama", "Repeal", "Restrictive", 2020, 1, 1, None, None, None],
            ["D", "Alabama", "See note", "Restrictive", 2019, 1, 1, None, None, None],
        ], columns=["Law ID", "State", "Type of Change", "Effect",
                    "Effective Date Year", "Effective Date Month", "Effective Date Day",
                    "Supersession Date Year", "Supersession Date Month", "Supersession Date Day"])
        result = count_rand_records(laws, {"Alabama"}, years=range(2020, 2023)).set_index("year")
        self.assertEqual(result.loc[2020, "total_law_records"], 1)
        self.assertEqual(result.loc[2021, "restrictive_records"], 0)
        self.assertEqual(result.loc[2021, "permissive_records"], 1)
        self.assertEqual(result.loc[2022, "total_law_records"], 1)

    def test_count_accepts_other_cutoff_day(self):
        laws = pd.DataFrame([
            ["A", "Alabama", "Implement", "Restrictive", 2020, 3, 1, 2020, 9, 1],
            ["B", "Alabama", "Modify", "Restrictive", 2020, 9, 1, None, None, None],
            ["C", "Alabama", "Implement", "Permissive", 2020, 8, 15, None, None, None],
        ], columns=["Law ID", "State", "Type of Change", "Effect",
                    "Effective Date Year", "Effective Date Month", "Effective Date Day",
                    "Supersession Date Year", "Supersession Date Month", "Supersession Date Day"])
        meio = count_rand_records(laws, {"Alabama"}, years=[2020], month=7, day=1).iloc[0]
        fim = count_rand_records(laws, {"Alabama"}, years=[2020]).iloc[0]
        self.assertEqual((meio["restrictive_records"], meio["permissive_records"]), (1, 0))
        self.assertEqual((fim["restrictive_records"], fim["permissive_records"]), (1, 1))

    def _keys(self, years):
        rows = [(f"State {i}", year) for i in range(50) for year in years]
        return pd.DataFrame(rows, columns=["state", "year"])

    def _counts(self, years):
        counts = self._keys(years)
        counts["restrictive_records"] = 1
        counts["permissive_records"] = 1
        counts["total_law_records"] = 2
        return counts

    def _homicide(self, years):
        homicide = self._keys(years)
        homicide["homicide_rate"] = 5.0
        homicide["homicide_count"] = 100
        return homicide

    def test_integration_rejects_lost_state_years(self):
        homicide = self._homicide(range(2019, 2025))
        with self.assertRaisesRegex(ValueError, "Cobertura inesperada"):
            build_association_table(homicide.iloc[:-1], self._counts(range(2019, 2025)))

    def test_year_before_homicide_series_stays_without_rate(self):
        result = build_association_table(self._homicide(range(2019, 2025)), self._counts(range(2018, 2025)))
        self.assertEqual(len(result), 50 * 7)
        self.assertTrue(result.loc[result.year.eq(2018), "homicide_rate"].isna().all())
        self.assertTrue(result.loc[result.year.ge(2019), "homicide_rate"].notna().all())

    def test_full_panel_rejects_missing_economic_row(self):
        keys = self._keys(range(2019, 2025))
        ccw = keys.copy()
        ccw["ccw_permitless"] = 0
        background = keys.copy()
        background["background_handgun"] = 0
        unemployment = keys.copy()
        unemployment["unemployment_rate"] = 3.0
        income = keys.iloc[:-1].copy()
        income["income_per_capita"] = 50000
        with self.assertRaisesRegex(ValueError, "Cobertura incompleta"):
            build_policy_panel(self._homicide(range(2019, 2025)), self._counts(range(2019, 2025)),
                               ccw, background, unemployment, income)

    def test_homicide_table_switches_source_and_removes_terrorism(self):
        wonder = pd.DataFrame([
            ["Alabama", 2017, 400, 4_000_000, 10.0, None],
            ["Alabama", 2018, 300, 4_000_000, 7.5, None],
            ["Alabama", 2019, 999, 4_000_000, 25.0, None],
            ["Vermont", 2017, None, None, None, "Suppressed"],
            ["Vermont", 2018, 12, 600_000, None, "Unreliable"],
            ["Vermont", 2019, 999, 600_000, 166.5, None],
        ], columns=["state", "year", "deaths", "population", "crude_rate", "flag"])
        fpsi = pd.DataFrame([["Alabama", 2019, 9.0, 360], ["Vermont", 2019, 2.0, 12]],
                            columns=["name", "period", "rate", "count_sup"])
        terrorism = pd.DataFrame([["Alabama", 2018, 100]], columns=["state", "year", "terrorism_deaths"])
        result = build_homicide_table(fpsi, wonder, terrorism).set_index(["state", "year"])
        self.assertEqual(result.loc[("Alabama", 2018), "homicide_count"], 200)
        self.assertEqual(result.loc[("Alabama", 2018), "homicide_rate"], 5.0)
        self.assertEqual(result.loc[("Alabama", 2019), "homicide_rate"], 9.0)
        self.assertEqual(result.loc[("Alabama", 2019), "homicide_source"], "CDC fpsi-y8tj")
        self.assertTrue(pd.isna(result.loc[("Vermont", 2017), "homicide_rate"]))
        self.assertIn("suprimido", result.loc[("Vermont", 2017), "homicide_note"])
        self.assertEqual(result.loc[("Vermont", 2018), "homicide_rate"], 2.0)
        self.assertIn("menos de 20", result.loc[("Vermont", 2018), "homicide_note"])


if __name__ == "__main__":
    unittest.main()
