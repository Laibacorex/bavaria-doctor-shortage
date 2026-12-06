"""Quality checks for the extracted table. Run this after build_table.py."""
import pandas as pd

df = pd.read_csv("results/bavaria_areas.csv")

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

print("All checks passed:", len(df), "areas")
