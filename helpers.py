"""Small functions shared by the scripts, kept here so tests/test_helpers.py can test them."""
import re

# Endings that name a part of a planning area, not a town (e.g. 'Ansbach Nord')
SUFFIXES = r"\s+(Nord|Süd|Ost|West|Mitte|Nordost|Nordwest|Südost|Südwest|Stadt|Land|Umland)$"
# Short forms in German place names, written out in full
ABBREVIATIONS = [(r"\bi\.d\.\s*", "in der "), (r"\ba\.d\.\s*", "an der "),
                 (r"\bb\.\s*", "bei "), (r"\bi\.\s*", "im "), (r"\ba\.\s*", "am ")]


def german_number(text):
    """Turn German numbers like '41.643' or '95,24' into Python numbers."""
    if text is None:
        return None
    return float(text.replace(".", "").replace(",", "."))


def find(pattern, text):
    """Return the first match of the pattern, or None if it is not there."""
    match = re.search(pattern, text)
    return match.group(1) if match else None


def worst_case_supply(supply_level_pct, doctors_60_plus, doctors):
    """Supply level if every doctor aged 60+ retired and nobody replaced them.

    Works on single numbers and on whole pandas columns.
    """
    share_60_plus = doctors_60_plus / doctors
    return supply_level_pct * (1 - share_60_plus)


def name_variants(area):
    """'Leipheim/Günzburg' -> 'Leipheim'; 'Neustadt b. Coburg' -> 'Neustadt bei Coburg', then 'Neustadt'."""
    name = area.split("/")[0].strip()
    no_brackets = re.sub(r"\s*\(.*?\)", "", name).strip()
    name = re.sub(SUFFIXES, "", name)
    expanded = name
    for pattern, word in ABBREVIATIONS:
        expanded = re.sub(pattern, word, expanded)
    short = re.split(r"\s+(bei|an der|am|im|in der|in)\s+", expanded)[0]
    return [name, expanded, short, no_brackets]
