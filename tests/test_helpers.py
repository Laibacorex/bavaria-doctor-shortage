"""Unit tests: check each small function with inputs where we know the right answer.

These run in under a second and need no downloaded files:
    python -m unittest tests/test_helpers.py
"""
import unittest

from helpers import age_bands_from_words, find, german_number, name_variants, worst_case_supply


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


def word(text, x0, x1, top):
    return {"text": text, "x0": x0, "x1": x1, "top": top}


# Axis labels and bar labels with the positions they have on the Eggenfelden Süd page
AXIS = [word("unter", 80, 104, 549), word("45", 107, 118, 549),
        word("45", 177, 189, 549), word("bis", 192, 205, 549), word("49", 208, 219, 549),
        word("50", 277, 288, 549), word("bis", 291, 304, 549), word("54", 307, 319, 549),
        word("55", 376, 387, 549), word("bis", 390, 404, 549), word("59", 406, 418, 549),
        word("60", 476, 488, 549), word("Jahre", 491, 516, 549)]
AREA_BARS = [word("18,5%", 70, 97, 482), word("11,1%", 169, 196, 498), word("3,7%", 272, 294, 514),
             word("11,1%", 368, 395, 498), word("55,6%", 467, 494, 403)]
BAVARIA_BARS = [word("21,5%", 101, 128, 476), word("13,1%", 201, 228, 494), word("13,1%", 300, 327, 494),
                word("15,2%", 399, 426, 489), word("37,1%", 499, 525, 443)]
GENDER_CHART = [word("52%", 85, 109, 679)]  # below the axis: must be ignored


class TestAgeBands(unittest.TestCase):

    def test_eggenfelden_sued(self):
        shares = age_bands_from_words(AXIS + AREA_BARS + BAVARIA_BARS + GENDER_CHART)
        self.assertEqual(list(shares.values()), [18.5, 11.1, 3.7, 11.1, 55.6])

    def test_band_without_doctors_is_zero(self):
        # Like Dinkelsbühl: no bar printed for 45-49 and 50-54, the rest adds up to 100%
        bars = [word("11,8%", 70, 97, 482), word("11,8%", 368, 395, 498), word("76,4%", 467, 494, 403)]
        shares = age_bands_from_words(AXIS + bars + BAVARIA_BARS)
        self.assertEqual(list(shares.values()), [11.8, 0.0, 0.0, 11.8, 76.4])

    def test_missing_number_is_not_guessed(self):
        # Printed bands add up to only 44.4%: a number was not read, so it stays empty
        shares = age_bands_from_words(AXIS + AREA_BARS[:4] + BAVARIA_BARS)
        self.assertIsNone(shares["age_60_plus_pct"])


if __name__ == "__main__":
    unittest.main()
