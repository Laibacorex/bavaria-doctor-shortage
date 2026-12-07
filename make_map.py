"""Draw a map of Bavaria with one dot per planning area, coloured by worst-case supply level."""
import json
import math

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.colors import TwoSlopeNorm

THRESHOLD = 75

risk = pd.read_csv("data/processed/risk_ranking.csv")
loc = pd.read_csv("data/processed/area_locations.csv")
df = risk.merge(loc[["area", "region", "lat", "lon"]], on=["area", "region"])

# Areas that share one town (e.g. Eggenfelden Nord and Sued) are spread in a small circle so all dots show
for _, group in df.groupby(["lat", "lon"]):
    if len(group) > 1:
        for k, idx in enumerate(group.index):
            angle = 2 * math.pi * k / len(group)
            df.loc[idx, "lat"] += 0.05 * math.sin(angle)
            df.loc[idx, "lon"] += 0.07 * math.cos(angle)


def outlines(geometry):
    """Yield the outer ring of every polygon in a GeoJSON geometry."""
    polygons = geometry["coordinates"] if geometry["type"] == "MultiPolygon" else [geometry["coordinates"]]
    for polygon in polygons:
        yield polygon[0]


fig, ax = plt.subplots(figsize=(10, 10))

# District borders (light) and the Bavarian border (dark)
for feature in json.load(open("data/raw/kreise.geojson"))["features"]:
    if feature["properties"]["NAME_1"] == "Bayern":
        for ring in outlines(feature["geometry"]):
            ax.plot([p[0] for p in ring], [p[1] for p in ring], color="#dddddd", linewidth=0.5, zorder=1)
for feature in json.load(open("data/raw/bundeslaender.geojson"))["features"]:
    if feature["properties"]["name"] == "Bayern":
        for ring in outlines(feature["geometry"]):
            ax.plot([p[0] for p in ring], [p[1] for p in ring], color="#555555", linewidth=1.2, zorder=2)

# One dot per area: red = below the 75% line in the worst case, green = above it
norm = TwoSlopeNorm(vmin=20, vcenter=THRESHOLD, vmax=130)
dots = ax.scatter(df["lon"], df["lat"], c=df["supply_after_retirement_pct"].clip(20, 130), cmap="RdYlGn",
                  norm=norm, s=45, edgecolor="#333333", linewidth=0.4, zorder=3)

# Name the five areas most at risk (label offsets in points, so close neighbours do not overlap)
OFFSETS = {"Dinkelsbühl": (-7, 2), "Wassertrüdingen": (7, 5), "Oettingen": (7, -10)}
for _, row in df.nsmallest(5, "supply_after_retirement_pct").iterrows():
    dx, dy = OFFSETS.get(row["area"], (7, 4))
    ax.annotate(row["area"], (row["lon"], row["lat"]), xytext=(dx, dy), textcoords="offset points",
                ha="right" if dx < 0 else "left", fontsize=9, fontweight="bold", zorder=4)

bar = fig.colorbar(dots, ax=ax, shrink=0.6, pad=0.02)
bar.set_label("Supply level if all doctors aged 60+ retire (%)")
bar.ax.axhline(THRESHOLD, color="black", linewidth=1.5)
bar.set_ticks([20, 40, 60, THRESHOLD, 100, 120])
bar.set_ticklabels(["20", "40", "60", "75 = under-supply line", "100", "120"])

ax.set_aspect(1 / math.cos(math.radians(df["lat"].mean())))
ax.set_axis_off()
ax.set_title("Bavaria: where family doctor supply is most at risk", fontsize=14, fontweight="bold")
ax.text(0, -0.01, "Data: KVB Versorgungsatlas Hausaerzte (Aug 2026). Places: GeoNames. Borders: deutschlandGeoJSON. "
         "Dots mark the main town of each planning area.", fontsize=7, color="gray",
        transform=ax.transAxes, va="top")
plt.savefig("figures/risk_map.png", dpi=150, bbox_inches="tight")
print("Map saved to figures/risk_map.png with", len(df), "areas")
