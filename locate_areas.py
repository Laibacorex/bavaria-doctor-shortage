"""Find map coordinates for every planning area by matching its name to a town in GeoNames."""
import csv
from collections import defaultdict

import pandas as pd

from helpers import name_variants

# GeoNames codes for the seven Bavarian regions (Regierungsbezirke)
REGION_CODES = {"Oberbayern": "091", "Niederbayern": "092", "Oberpfalz": "093", "Oberfranken": "094",
                "Mittelfranken": "095", "Unterfranken": "096", "Schwaben": "097"}

# Load Bavarian towns and villages from GeoNames (feature class P = populated place, admin1 02 = Bavaria)
cols = ["id", "name", "ascii", "alt", "lat", "lon", "fclass", "fcode", "cc", "cc2",
        "admin1", "admin2", "admin3", "admin4", "population", "elev", "dem", "tz", "mod"]
places = pd.read_csv("data/raw/DE.txt", sep="\t", names=cols, dtype=str, quoting=csv.QUOTE_NONE)
# Also allow municipalities (feature code ADM4), e.g. Eckental, which is not a single town
places = places[((places["fclass"] == "P") | (places["fcode"] == "ADM4")) & (places["admin1"] == "02")].copy()
places["population"] = places["population"].astype(int)
places = places.sort_values("population", ascending=False).reset_index(drop=True)

# Index every name a town is known by (main name + alternative names such as 'München' for 'Munich')
by_name = defaultdict(list)
for i, row in places.iterrows():
    names = {row["name"]} | set(str(row["alt"]).split(","))
    for n in names:
        by_name[n].append(i)


def locate(area, region):
    """Return the best matching town row, preferring towns in the area's own region."""
    for name in name_variants(area):
        rows = places.loc[by_name.get(name, [])]
        in_region = rows[rows["admin2"] == REGION_CODES[region]]
        if len(in_region):
            return in_region.iloc[0]
        if len(rows):
            return rows.iloc[0]
    return None


areas = pd.read_csv("data/processed/risk_ranking.csv")
rows, missing = [], []
for area, region in zip(areas["area"], areas["region"]):
    town = locate(area, region)
    if town is None:
        missing.append(f"{area} ({region})")
    else:
        rows.append({"area": area, "region": region, "lat": float(town["lat"]), "lon": float(town["lon"]),
                     "matched_town": town["name"]})

pd.DataFrame(rows).to_csv("data/processed/area_locations.csv", index=False)
print("Located:", len(rows), "of", len(areas))
print("Not found:", missing)
