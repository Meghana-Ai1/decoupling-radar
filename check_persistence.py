import pandas as pd
from src.decouple import decoupling_table

df = pd.read_csv("data/processed/slim.csv")

# Earlier period: 2003–2012
earlier = decoupling_table(df, 2012, 10)

# Later period: 2013–2022
later = decoupling_table(df, 2022, 10)

# Compare countries available in both periods
both = earlier[["country", "category"]].merge(
    later[["country", "category"]],
    on="country",
    suffixes=("_earlier", "_later")
)

# Categories considered decoupling
decoupling = [
    "Absolute decoupling",
    "Relative decoupling"
]

# Countries that decoupled in the earlier period
previous = both[
    both["category_earlier"].isin(decoupling)
]

# Countries that continued decoupling
continued = previous[
    previous["category_later"].isin(decoupling)
]

percentage = len(continued) / len(previous) * 100

print("Earlier decouplers:", len(previous))
print("Continued decoupling:", len(continued))
print("Persistence percentage:", round(percentage, 2), "%")