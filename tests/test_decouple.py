import numpy as np
import pandas as pd
from src.decouple import growth_rate, classify, decoupling_table


def test_growth_rate_recovers_known_rate():
    years = np.arange(10)
    assert abs(growth_rate(years, 100 * np.exp(0.03 * years)) - 0.03) < 1e-9


def test_classify_all_four_cases():
    assert classify(0.03, -0.02) == "Absolute decoupling"
    assert classify(0.03, 0.01) == "Relative decoupling"
    assert classify(0.03, 0.04) == "Coupled"
    assert classify(-0.01, -0.02) == "Economy flat or shrinking"


def test_table_on_toy_data():
    years = np.arange(2013, 2023)
    t = years - 2013
    rows = []
    for name, iso, ge, ce in [("Alpha", "AAA", 0.03, -0.02), ("Beta", "BBB", 0.03, 0.04)]:
        for y, k in zip(years, t):
            rows.append({"country": name, "iso_code": iso, "year": y,
                         "gdp": 100 * np.exp(ge * k), "co2": 50 * np.exp(ce * k)})
    out = decoupling_table(pd.DataFrame(rows), 2022, 10).set_index("country")
    assert out.loc["Alpha", "category"] == "Absolute decoupling"
    assert out.loc["Beta", "category"] == "Coupled"


def test_short_window_still_returns_countries():
    years = np.arange(2013, 2023)
    rows = [{"country": "Alpha", "iso_code": "AAA", "year": y,
             "gdp": 100 * np.exp(0.03 * (y - 2013)), "co2": 50 * np.exp(-0.02 * (y - 2013))}
            for y in years]
    for w in (5, 6, 10):
        assert len(decoupling_table(pd.DataFrame(rows), 2022, w)) == 1
