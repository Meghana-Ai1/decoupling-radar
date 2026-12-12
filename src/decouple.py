import numpy as np
import pandas as pd

TOL = 0.005          # 0.5% per year counts as "flat"


def growth_rate(years, values):
    """Average yearly growth: slope of log(values) against year (0.02 means about 2% per year)."""
    return float(np.polyfit(years, np.log(values), 1)[0])


def classify(gdp_growth, co2_growth, tol=TOL):
    if gdp_growth < tol:
        return "Economy flat or shrinking"
    if co2_growth <= -tol:
        return "Absolute decoupling"          # economy up, emissions clearly down
    if co2_growth < gdp_growth:
        return "Relative decoupling"          # emissions up (or flat) but slower than the economy
    return "Coupled"                          # emissions grow as fast or faster


def decoupling_table(df, end_year, window=10, min_points=None):
    """One row per country for the years (end_year - window + 1) .. end_year.
    By default a country needs data for at least 80% of the years in the window."""
    if min_points is None:
        min_points = max(4, round(0.8 * window))
    sub = df[(df.year > end_year - window) & (df.year <= end_year)]
    rows = []
    for (country, iso), g in sub.groupby(["country", "iso_code"]):
        g = g.dropna(subset=["gdp", "co2"])
        g = g[(g.gdp > 0) & (g.co2 > 0)]
        if len(g) < min_points:
            continue
        gg, eg = growth_rate(g.year, g.gdp), growth_rate(g.year, g.co2)
        rows.append({"country": country, "iso_code": iso, "gdp_growth": gg, "co2_growth": eg,
                     "category": classify(gg, eg), "co2_mt": g.co2.iloc[-1]})
    return pd.DataFrame(rows)


def persistence(df, mid_year, end_year, window=10):
    """Do countries keep their category? Compare two consecutive windows."""
    a = decoupling_table(df, mid_year, window).set_index("country").category
    b = decoupling_table(df, end_year, window).set_index("country").category
    both = pd.concat([a.rename("earlier"), b.rename("later")], axis=1).dropna()
    return pd.crosstab(both.earlier, both.later, normalize="index").round(2), len(both)
