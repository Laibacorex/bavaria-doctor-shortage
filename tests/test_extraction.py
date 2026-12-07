"""Check every number in our table against a second, independent PDF reader.

build_table.py reads the KVB PDF with pdfplumber. This test reads the same PDF
again with pypdfium2, a different PDF engine that lays out the text differently,
and uses its own simpler way of finding the numbers. If both readers agree on
all eleven numbers for all 204 areas (incl. the five age bands), a reading mistake is very unlikely.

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
           "doctors_60_plus", "average_age",
           "age_under_45_pct", "age_45_49_pct", "age_50_54_pct", "age_55_59_pct", "age_60_plus_pct"]
AXIS_LABELS = ["unter 45", "45 bis 49", "50 bis 54", "55 bis 59", "60 Jahre"]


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


def read_age_chart(textpage):
    """Return the area's five age-band shares from the chart, using pypdfium2's text boxes.

    pypdfium2 returns each axis label as one piece ("45 bis 49") with its box. Every
    percentage above the axis belongs to the nearest label; left of its centre = the area.
    """
    pieces = []
    for i in range(textpage.count_rects()):
        left, bottom, right, top = textpage.get_rect(i)
        pieces.append((textpage.get_text_bounded(left, bottom, right, top).strip(), left, bottom, right))
    axis = {text: ((left + right) / 2, bottom) for text, left, bottom, right in pieces if text in AXIS_LABELS}
    centres = [axis[label][0] for label in AXIS_LABELS]
    axis_bottom = axis["unter 45"][1]
    shares = [None] * 5
    for text, left, bottom, right in pieces:
        if text.endswith("%") and bottom > axis_bottom:  # PDF y grows upwards: above the axis
            x = (left + right) / 2
            group = min(range(5), key=lambda i: abs(x - centres[i]))
            if x < centres[group]:
                shares[group] = to_number(text)
    printed = [v for v in shares if v is not None]
    if len(printed) < 5 and abs(sum(printed) - 100) <= 0.5:
        shares = [0.0 if v is None else v for v in shares]  # no bar printed = no doctors
    return dict(zip(COLUMNS[6:], shares))


def read_pdf_independently(path):
    """Read every area with pypdfium2. Returns {(region, area): {column: value}}."""
    areas = {}
    pdf = pdfium.PdfDocument(path)
    for index in range(len(pdf)):
        textpage = pdf[index].get_textpage()
        text = textpage.get_text_range()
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
                **read_age_chart(textpage),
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
