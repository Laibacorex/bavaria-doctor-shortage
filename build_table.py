"""Read the KVB Versorgungsatlas PDF and build one table row per planning area."""
import csv
import os
import re

import pdfplumber

PDF_FILE = "data/raw/kvb_hausaerzte_2026.pdf"
OUTPUT_FILE = "data/processed/bavaria_areas.csv"


def german_number(text):
    """Turn German numbers like '41.643' or '95,24' into Python numbers."""
    if text is None:
        return None
    return float(text.replace(".", "").replace(",", "."))


def find(pattern, text):
    """Return the first match of the pattern, or None if it is not there."""
    match = re.search(pattern, text)
    return match.group(1) if match else None


areas = {}

with pdfplumber.open(PDF_FILE) as pdf:
    for page in pdf.pages:
        text = page.extract_text() or ""
        page.close()  # free memory after reading each page
        lines = text.split("\n")
        if len(lines) < 3:
            continue
        region = lines[0].split(" - ")[0].strip()

        # Page A: key numbers (Kennzahlen)
        if "Kennzahlen" in text and "Versorgungsgrad" in text:
            title = re.match(r"^\d+\.\d+\s+(.+)$", lines[1].strip())
            if not title:
                continue
            name = title.group(1).strip()
            areas[(region, name)] = {
                "region": region,
                "area": name,
                "inhabitants": german_number(find(r"Einwohner\s*([\d.,]+)", text)),
                "doctors": german_number(find(r"Personenzählung\s*([\d.,]+)", text)),
                "doctors_fte": german_number(find(r"Bedarfsplanung\s*([\d.,]+)", text)),
                "supply_level_pct": german_number(find(r"Versorgungsgrad\s*([\d.,]+)\s*%", text)),
            }

        # Page B: age information (Alter)
        elif "Informationen zu Alter" in text:
            name = lines[1].strip()
            if (region, name) in areas:
                areas[(region, name)]["doctors_60_plus"] = german_number(find(r"ab\s*60\s*Jahre\s*:\s*(\d+)", text))
                areas[(region, name)]["average_age"] = german_number(find(r"Durchschnittsalter\s*der\s*Ärzte\s*([\d,]+)\s*Jahre", text))

columns = ["region", "area", "inhabitants", "doctors", "doctors_fte",
           "supply_level_pct", "doctors_60_plus", "average_age"]

os.makedirs("data/processed", exist_ok=True)
with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=columns)
    writer.writeheader()
    for row in areas.values():
        writer.writerow(row)

missing_age = [a["area"] for a in areas.values() if a.get("doctors_60_plus") is None]
print("Areas found:", len(areas))
print("Areas without age data:", len(missing_age), missing_age[:10])
print("Saved to", OUTPUT_FILE)
