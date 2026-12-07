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


AGE_BANDS = ["age_under_45_pct", "age_45_49_pct", "age_50_54_pct", "age_55_59_pct", "age_60_plus_pct"]


def age_bands_from_words(words):
    """Read the age chart on an area's page B and return the area's five age-band shares (%).

    The chart has five groups of two bars (unter 45 ... 60 Jahre und älter). In each group
    the left bar is the planning area and the right bar is all of Bavaria; each bar has its
    percentage written above it. So a percentage belongs to the group whose axis label it is
    nearest to, and to the area if it sits left of that label's centre.
    `words` are pdfplumber words: dicts with 'text', 'x0', 'x1' and 'top'.
    """
    axis_top = next(w["top"] for w in words if w["text"] == "unter")
    axis_words = sorted((w for w in words if abs(w["top"] - axis_top) < 2), key=lambda w: w["x0"])

    # Group the axis label words into the five labels: a gap of more than 15 points starts a new one
    labels = [[axis_words[0]]]
    for w in axis_words[1:]:
        if w["x0"] - labels[-1][-1]["x1"] > 15:
            labels.append([w])
        else:
            labels[-1].append(w)
    centres = [(label[0]["x0"] + label[-1]["x1"]) / 2 for label in labels]
    if len(centres) != 5:
        raise ValueError(f"Expected 5 age groups on the axis, found {len(centres)}")

    shares = dict.fromkeys(AGE_BANDS)
    for w in words:
        if not w["text"].endswith("%") or w["top"] >= axis_top:
            continue  # not a bar label of the age chart
        x = (w["x0"] + w["x1"]) / 2
        group = min(range(5), key=lambda i: abs(x - centres[i]))
        if x < centres[group]:  # left bar = the planning area
            shares[AGE_BANDS[group]] = german_number(w["text"].rstrip("%"))

    # A band with no doctors has no bar and no printed number. Count it as 0% only when
    # the printed bands already add up to 100% (rounding allowed); otherwise leave it empty.
    printed = [v for v in shares.values() if v is not None]
    if len(printed) < 5 and abs(sum(printed) - 100) <= 0.5:
        shares = {band: (0.0 if v is None else v) for band, v in shares.items()}
    return shares
