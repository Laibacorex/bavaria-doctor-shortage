"""Work out each planning area's official status on the atlas date (7 August 2026).

Reads two hand-collected tables in data/manual/ (every row has its source document):
  official_decisions.csv  one row per published decision about an area
  kvb_funded_areas.csv    areas with a KVB family-doctor funding programme
and writes data/processed/official_status.csv with one row for each of the 204 areas.

Rule: the latest published decision on or before the atlas date counts. Nothing is
guessed: if an area's latest finding is (threatened) under-supply but it no longer has
a funding programme and no lifting was found, it is marked "not confirmed".
"""
import pandas as pd

ATLAS_DATE = "2026-08-07"
LABELS = {
    "under_supply": "under-supply (official finding)",
    "threatened_under_supply": "threatened under-supply (official finding)",
    "finding_lifted": "finding lifted",
    "admission_restriction": "oversupplied (admission restrictions)",
}

areas = pd.read_csv("data/processed/bavaria_areas.csv")[["region", "area"]]
decisions = pd.read_csv("data/manual/official_decisions.csv")
funded = set(pd.read_csv("data/manual/kvb_funded_areas.csv")["area"])

unknown = (set(decisions["area"]) | funded) - set(areas["area"])
if unknown:
    raise SystemExit(f"Stop: these names are not planning areas in the atlas: {sorted(unknown)}")

latest = (decisions[decisions["date"] <= ATLAS_DATE]
          .sort_values("date").groupby("area").tail(1).set_index("area"))

rows = []
for region, area in zip(areas["region"], areas["area"]):
    row = {"region": region, "area": area, "kvb_funding_programme": area in funded}
    if area not in latest.index:
        row.update(official_status="no published finding found")
    else:
        d = latest.loc[area]
        status = LABELS[d["event"]]
        if d["event"] in ("under_supply", "threatened_under_supply") and area not in funded:
            status = "earlier finding, current status not confirmed"
        row.update(official_status=status, decision_date=d["date"], source_url=d["source_url"])
    rows.append(row)

out = pd.DataFrame(rows)
out.to_csv("data/processed/official_status.csv", index=False)
print(f"Official status on {ATLAS_DATE}:")
print(out["official_status"].value_counts().to_string())
