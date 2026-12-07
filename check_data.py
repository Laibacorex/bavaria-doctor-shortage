"""Quality checks for the extracted table. Run this after build_table.py."""
import hashlib
import os
import sys

import pandas as pd

PDF_FILE = "data/raw/kvb_hausaerzte_2026.pdf"
CHECKSUM_FILE = "checksums.sha256"

# 0. The PDF must be exactly the edition this project was built on (see SOURCES.md)
if not os.path.exists(CHECKSUM_FILE):
    sys.exit(f"Stop: {CHECKSUM_FILE} is missing. Run record_sources.py once (see SOURCES.md).")
if not os.path.exists(PDF_FILE):
    sys.exit(f"Stop: {PDF_FILE} is missing. Download it first (see README).")

expected_hash = None
with open(CHECKSUM_FILE, encoding="utf-8") as f:
    for line in f:
        if line.strip().endswith(PDF_FILE):
            expected_hash = line.split()[0]
if expected_hash is None:
    sys.exit(f"Stop: no fingerprint for {PDF_FILE} in {CHECKSUM_FILE}. Run record_sources.py.")

digest = hashlib.sha256()
with open(PDF_FILE, "rb") as f:
    for chunk in iter(lambda: f.read(1024 * 1024), b""):
        digest.update(chunk)
if digest.hexdigest() != expected_hash:
    sys.exit(
        f"Stop: {PDF_FILE} is a different file than the one this project was built on.\n"
        "The KVB has probably published a new edition. See SOURCES.md before going on."
    )

df = pd.read_csv("data/processed/bavaria_areas.csv")

# 1. Every planning area was found, and none twice
assert len(df) == 204, f"Expected 204 areas, found {len(df)}"
assert not df.duplicated(["region", "area"]).any(), "Some areas appear twice"

# 2. No empty cells
empty = df.isna().sum()
assert empty.sum() == 0, f"Empty cells found:\n{empty[empty > 0]}"

# 3. Values are in a sensible range
assert df["inhabitants"].gt(0).all(), "Some areas have no inhabitants"
assert df["doctors_60_plus"].le(df["doctors"]).all(), "More doctors aged 60+ than doctors in total"
assert df["average_age"].between(30, 75).all(), "Average age out of range"
assert df["supply_level_pct"].between(0, 300).all(), "Supply level out of range"

# 4. Spot check: Eggenfelden Sued must match the numbers in the PDF (pages 321-322)
row = df[df["area"] == "Eggenfelden Süd"].iloc[0]
expected = {"inhabitants": 41643, "doctors": 27, "doctors_fte": 23.25,
            "supply_level_pct": 95.24, "doctors_60_plus": 15, "average_age": 57.9}
for column, value in expected.items():
    assert abs(row[column] - value) < 0.001, f"Eggenfelden Süd {column}: {row[column]} != {value}"

print("All checks passed:", len(df), "areas, PDF fingerprint matches SOURCES.md")
