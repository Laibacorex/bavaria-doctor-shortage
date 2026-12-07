"""Checks for the hand-collected official decisions (data/manual/) and the status table.

    python -m unittest tests/test_official_status.py
"""
import unittest

import pandas as pd

EVENTS = {"under_supply", "threatened_under_supply", "finding_lifted", "admission_restriction"}


class TestOfficialStatus(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.areas = set(pd.read_csv("data/processed/bavaria_areas.csv")["area"])
        cls.decisions = pd.read_csv("data/manual/official_decisions.csv")
        cls.funded = pd.read_csv("data/manual/kvb_funded_areas.csv")
        cls.status = pd.read_csv("data/processed/official_status.csv")

    def test_names_are_real_planning_areas(self):
        for name in set(self.decisions["area"]) | set(self.funded["area"]):
            self.assertIn(name, self.areas)

    def test_every_decision_has_type_date_and_source(self):
        self.assertTrue(self.decisions["event"].isin(EVENTS).all())
        dates = pd.to_datetime(self.decisions["date"], format="%Y-%m-%d")  # fails on a bad date
        self.assertTrue((dates <= "2026-12-31").all())
        self.assertTrue(self.decisions["source_url"].str.startswith("https://www.kvb.de/").all())

    def test_no_duplicate_decisions(self):
        self.assertFalse(self.decisions.duplicated(["area", "date", "event"]).any())

    def test_status_table_covers_all_204_areas(self):
        self.assertEqual(len(self.status), 204)
        self.assertEqual(set(self.status["area"]), self.areas)

    def test_every_active_finding_still_has_a_funding_programme(self):
        """An active finding is only counted when the KVB still funds the area."""
        active = self.status[self.status["official_status"].str.contains("official finding")]
        self.assertTrue(active["kvb_funding_programme"].all())

    def test_known_decisions(self):
        """Spot checks against the source documents."""
        by_area = self.status.set_index("area")
        self.assertEqual(by_area.loc["Oettingen", "official_status"], "under-supply (official finding)")
        self.assertEqual(by_area.loc["Oettingen", "decision_date"], "2026-05-19")
        self.assertEqual(by_area.loc["Dinkelsbühl", "official_status"],
                         "threatened under-supply (official finding)")
        self.assertEqual(by_area.loc["Ansbach Nord", "decision_date"], "2025-11-13")
        self.assertEqual(by_area.loc["Gerolzhofen", "official_status"],
                         "oversupplied (admission restrictions)")


if __name__ == "__main__":
    unittest.main()
