"""Check every number in our table against a second, independent PDF reader.

build_table.py reads the KVB PDF with pdfplumber. This test reads the same PDF
again with pypdfium2, a different PDF engine that lays out the text differently,
and uses its own simpler way of finding the numbers. If both readers agree on
all six numbers for all 204 areas, a reading mistake is very unlikely.

Run it from the project folder:
    python -m unittest tests/test_extraction.py
"""
import os
import unittest

import pandas as pd
import pypdfium2 as pdfium

PDF_FILE = "data/raw/kvb_hausaerzte_2026.pdf"
TABLE_FILE = "data/processed/bavaria_areas.csv"
COLUMNS = ["inhabitants", "doctors", "doctors_fte", "supply_level_pct",
           "doctors_60_plus", "average_age"]


def to_number(text):
    """'41.643' -> 41643.0, '95,24%' -> 95.24, '57,9 Jahre (in ...)' -> 57.9"""
    first_word = text.split()[0].rstrip("%")
    return float(first_word.replace(".", "").replace(",", "."))


def line_after(lines, label):
    """Return the line that comes right after the first line containing label."""
    for i, line in enumerate(lines):
        if label in line:
            return lines[i + 1]
    raise ValueError(f"'{label}' not found")


def after_colon(lines, label):
    """Return the number after the colon on the line containing label."""
    for line in lines:
        if label in line:
            return to_number(line.split(":")[1])
    raise ValueError(f"'{label}' not found")


def read_pdf_independently(path):
    """Read every area with pypdfium2. Returns {(region, area): {column: value}}."""
    areas = {}
    pdf = pdfium.PdfDocument(path)
    for index in range(len(pdf)):
        text = pdf[index].get_textpage().get_text_range()
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        if len(lines) < 3:
            continue
        region = lines[0].split(" - ")[0]

        if "Kennzahlen" in lines and any("Versorgungsgrad" in l for l in lines):
            number, _, name = lines[1].partition(" ")
            if not number.replace(".", "").isdigit():
                continue  # a region summary page, not a planning area
            areas.setdefault((region, name), {}).update({
                "doctors_fte": to_number(line_after(lines, "Anrechnung in der Bedarfsplanung")),
                "doctors": to_number(line_after(lines, "Personenzählung")),
                "inhabitants": to_number(line_after(lines, "Anzahl der Einwohner")),
                "supply_level_pct": to_number(line_after(lines, "Versorgungsgrad")),
            })
        elif "Informationen zu Alter und Geschlecht" in lines:
            name = lines[1]
            areas.setdefault((region, name), {}).update({
                "doctors_page_b": after_colon(lines, "Anzahl der Ärzte:"),
                "doctors_60_plus": after_colon(lines, "davon ab 60 Jahre:"),
                "average_age": to_number(line_after(lines, "Durchschnittsalter der Ärzte")),
            })
    pdf.close()
    return areas


@unittest.skipUnless(os.path.exists(PDF_FILE), f"{PDF_FILE} not downloaded (see SOURCES.md)")
class TestExtraction(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.pdf_areas = read_pdf_independently(PDF_FILE)
        table = pd.read_csv(TABLE_FILE)
        cls.table = {(r["region"], r["area"]): r for _, r in table.iterrows()}

    def test_same_204_areas(self):
        self.assertEqual(len(self.pdf_areas), 204)
        self.assertEqual(set(self.pdf_areas), set(self.table))

    def test_all_numbers_match(self):
        mismatches = []
        for key, pdf_values in self.pdf_areas.items():
            for column in COLUMNS:
                ours = self.table[key][column]
                theirs = pdf_values[column]
                if abs(ours - theirs) > 0.001:
                    mismatches.append(f"{key[1]} {column}: table {ours} vs PDF {theirs}")
        self.assertEqual(mismatches, [], "\n".join(mismatches))
        print(f"\n  {len(self.pdf_areas)} areas x {len(COLUMNS)} numbers "
              f"= {len(self.pdf_areas) * len(COLUMNS)} values checked, all match")

    def test_doctor_count_same_on_both_pages(self):
        """Page A and page B of each area both state the number of doctors."""
        different = [key[1] for key, v in self.pdf_areas.items()
                     if v["doctors"] != v["doctors_page_b"]]
        self.assertEqual(different, [])


if __name__ == "__main__":
    unittest.main()
