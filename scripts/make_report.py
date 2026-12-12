"""Creates the charts and the numbers used in the README. Run: python -m scripts.make_report"""
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from src.decouple import decoupling_table, persistence

COLORS = {"Absolute decoupling": "#2e7d32", "Relative decoupling": "#f9a825",
          "Coupled": "#c62828", "Economy flat or shrinking": "#757575"}
LABELS = ["United States", "China", "India", "Germany", "United Kingdom", "Japan",
          "Brazil", "Indonesia", "Russia", "Estonia", "Vietnam"]

df = pd.read_csv("data/processed/slim.csv")
END = int(df.dropna(subset=["gdp"]).year.max())
tbl = decoupling_table(df, END, 10)

# chart 1: scatter of growth rates
fig, ax = plt.subplots(figsize=(8, 6))
for cat, g in tbl.groupby("category"):
    ax.scatter(g.gdp_growth * 100, g.co2_growth * 100, s=22, alpha=0.75, label=f"{cat} ({len(g)})", color=COLORS[cat])
for _, r in tbl[tbl.country.isin(LABELS)].iterrows():
    ax.annotate(r.country, (r.gdp_growth * 100, r.co2_growth * 100), fontsize=7, xytext=(3, 3), textcoords="offset points")
ax.axhline(0, color="black", lw=0.6); ax.axvline(0, color="black", lw=0.6)
ax.set_xlim(-8, 12); ax.set_ylim(-12, 12)
ax.set_xlabel("GDP growth (% per year)"); ax.set_ylabel("CO2 growth (% per year)")
ax.set_title(f"Economy vs emissions, {END - 9} to {END}")
ax.legend(fontsize=8, loc="lower right")
fig.tight_layout(); fig.savefig("reports/scatter.png", dpi=150); plt.close(fig)

# chart 2: persistence
table, n = persistence(df, END - 10, END, 10)
order = ["Absolute decoupling", "Relative decoupling", "Coupled", "Economy flat or shrinking"]
table = table.reindex(index=order, columns=order).fillna(0)
fig, ax = plt.subplots(figsize=(8, 4))
left = pd.Series(0.0, index=table.index)
for col in order:
    ax.barh(table.index, table[col] * 100, left=left * 100, label=col, color=COLORS[col])
    left += table[col]
ax.invert_yaxis(); ax.set_xlabel("% of countries")
ax.set_title(f"Where earlier groups ended up ({END - 19}-{END - 10} group, then {END - 9}-{END}), n={n}")
ax.legend(fontsize=7, ncol=2, loc="upper center", bbox_to_anchor=(0.5, -0.2))
fig.tight_layout(); fig.savefig("reports/persistence.png", dpi=150); plt.close(fig)

# numbers for the README
sens = {}
for w in (5, 8, 10, 12, 15):
    sens[w] = decoupling_table(df, END, w).category.value_counts().reindex(order).fillna(0).astype(int).to_dict()
no_covid = df.copy()
no_covid.loc[no_covid.year.isin([2020, 2021]), ["gdp", "co2"]] = float("nan")
t2 = decoupling_table(no_covid, END, 10).set_index("country").category
t1 = tbl.set_index("country").category
common = t1.index.intersection(t2.index)
changed = int((t1[common] != t2[common]).sum())
big = tbl[tbl.country.isin(LABELS)].sort_values("co2_growth")[["country", "gdp_growth", "co2_growth", "category"]]
out = {"end": END, "n": len(tbl), "counts": tbl.category.value_counts().reindex(order).to_dict(),
       "persistence": (table * 100).round(0).to_dict("index"), "persistence_n": n,
       "sensitivity": sens, "excl_2020_21_changed": changed, "excl_2020_21_compared": len(common),
       "examples": big.round(4).to_dict("records")}
json.dump(out, open("reports/summary.json", "w"), indent=2)
print(json.dumps(out, indent=2)[:2500])
