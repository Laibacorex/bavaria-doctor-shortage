"""Calculate a simple risk score for every planning area and draw a chart."""
import matplotlib.pyplot as plt
import pandas as pd

from helpers import worst_case_supply

# Below 75% supply, the official rules start an under-supply check for family doctors (Bedarfsplanungs-Richtlinie)
THRESHOLD = 75

df = pd.read_csv("data/processed/bavaria_areas.csv")

# Share of family doctors who are 60 or older
df["share_60_plus"] = df["doctors_60_plus"] / df["doctors"]

# Worst case: supply level if all doctors aged 60+ retired and nobody replaced them
df["supply_after_retirement_pct"] = worst_case_supply(df["supply_level_pct"], df["doctors_60_plus"], df["doctors"])

df["under_supplied_today"] = df["supply_level_pct"] < THRESHOLD
df["under_supplied_after"] = df["supply_after_retirement_pct"] < THRESHOLD

df = df.sort_values("supply_after_retirement_pct")
df.to_csv("data/processed/risk_ranking.csv", index=False)

print("Areas below 75% today:", df["under_supplied_today"].sum(), "of", len(df))
print("Areas below 75% if 60+ retire:", df["under_supplied_after"].sum(), "of", len(df))
print()
cols = ["area", "region", "supply_level_pct", "share_60_plus", "supply_after_retirement_pct"]
print(df[cols].head(15).round(2).to_string(index=False))

# Chart: the 15 most at-risk areas (most at risk on top)
top = df.head(15).iloc[::-1]
fig, ax = plt.subplots(figsize=(10, 7))
ax.barh(top["area"], top["supply_level_pct"], color="#b0c4de", label="Supply today")
ax.barh(top["area"], top["supply_after_retirement_pct"], color="#c0392b", label="If all doctors aged 60+ retire")
ax.axvline(THRESHOLD, color="black", linestyle="--", linewidth=1, label="75% under-supply line")
ax.set_xlabel("Family doctor supply level (%)")
ax.set_title("Bavaria: 15 planning areas most at risk of a family doctor shortage")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=3, frameon=False)
fig.text(0.01, 0.01, "Data: KVB Versorgungsatlas Hausaerzte, August 2026", fontsize=8, color="gray")
plt.tight_layout()
plt.savefig("figures/top15_risk.png", dpi=150)
print()
print("Chart saved to figures/top15_risk.png")
