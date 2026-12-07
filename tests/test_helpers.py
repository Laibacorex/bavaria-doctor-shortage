"""Unit tests: check each small function with inputs where we know the right answer.

These run in under a second and need no downloaded files:
    python -m unittest tests/test_helpers.py
"""
import unittest

from helpers import find, german_number, name_variants, worst_case_supply


class TestGermanNumber(unittest.TestCase):

    def test_thousands_dot(self):
        self.assertEqual(german_number("41.643"), 41643)

    def test_decimal_comma(self):
        self.assertEqual(german_number("95,24"), 95.24)

    def test_both(self):
        self.assertEqual(german_number("1.234,5"), 1234.5)

    def test_plain_number(self):
        self.assertEqual(german_number("27"), 27)

    def test_nothing_stays_nothing(self):
        self.assertIsNone(german_number(None))


class TestFind(unittest.TestCase):

    def test_finds_number_after_word(self):
        self.assertEqual(find(r"Einwohner\s*([\d.,]+)", "Anzahl der Einwohner 41.643"), "41.643")

    def test_works_without_spaces(self):
        # The PDF sometimes loses spaces: "davonab60Jahre:15"
        self.assertEqual(find(r"ab\s*60\s*Jahre\s*:\s*(\d+)", "davonab60Jahre:15"), "15")

    def test_missing_gives_none(self):
        self.assertIsNone(find(r"Einwohner\s*([\d.,]+)", "no number here"))


class TestWorstCaseSupply(unittest.TestCase):
    """Calculated by hand, see the code walkthrough."""

    def test_half_retire(self):
        # 80% supply, 10 of 20 doctors are 60+: 80 x (1 - 0.5) = 40
        self.assertAlmostEqual(worst_case_supply(80, 10, 20), 40)

    def test_ansbach_nord(self):
        # Real area: 72.89% supply, 7 of 11 doctors 60+: 72.89 x 4/11 = 26.505...
        self.assertAlmostEqual(worst_case_supply(72.89, 7, 11), 72.89 * 4 / 11)

    def test_nobody_60_plus(self):
        self.assertAlmostEqual(worst_case_supply(95.24, 0, 27), 95.24)

    def test_everybody_60_plus(self):
        self.assertAlmostEqual(worst_case_supply(84, 17, 17), 0)


class TestNameVariants(unittest.TestCase):
    """Tricky planning area names and the town names we must try for the map."""

    def test_area_part_is_removed(self):
        self.assertEqual(name_variants("Ansbach Nord")[0], "Ansbach")
        self.assertEqual(name_variants("Schweinfurt Stadt")[0], "Schweinfurt")

    def test_first_town_of_several(self):
        self.assertEqual(name_variants("Leipheim/Günzburg")[0], "Leipheim")

    def test_abbreviations_written_out(self):
        self.assertIn("Neustadt bei Coburg", name_variants("Neustadt b. Coburg"))
        self.assertIn("Pfaffenhofen an der Ilm", name_variants("Pfaffenhofen a.d.Ilm"))
        self.assertIn("Au in der Hallertau", name_variants("Au i.d.Hallertau"))

    def test_short_name_as_last_resort(self):
        self.assertIn("Neustadt", name_variants("Neustadt b. Coburg"))

    def test_brackets_removed(self):
        self.assertIn("Lindenberg", name_variants("Lindenberg (Allgäu)"))


if __name__ == "__main__":
    unittest.main()
