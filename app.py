import pandas as pd
import streamlit as st
from src.decouple import decoupling_table, persistence

st.set_page_config(page_title="Decoupling Radar", layout="wide")


@st.cache_data
def load():
    return pd.read_csv("data/processed/slim.csv")


df = load()
st.title("Decoupling Radar")
st.caption("Which countries grew their economy while cutting CO2? "
           "Data: Our World in Data (CC BY 4.0), built on the Global Carbon Budget and the Maddison Project Database.")

end = int(df.dropna(subset=["gdp"]).year.max())
window = st.slider("Years in the trend window", 5, 15, 10)
tbl = decoupling_table(df, end, window)
start = end - window + 1
st.write(f"Window: {start} to {end}. {len(tbl)} countries have enough data.")

counts = tbl.category.value_counts()
for col, (name, n) in zip(st.columns(len(counts)), counts.items()):
    col.metric(name, int(n))

st.subheader("GDP growth vs CO2 growth (per year)")
st.scatter_chart(tbl, x="gdp_growth", y="co2_growth", color="category")
st.caption("Below zero on the vertical axis means emissions are falling. "
           "Right of zero on the horizontal axis means the economy is growing.")

st.subheader("Country explorer")
country = st.selectbox("Country", sorted(tbl.country), index=sorted(tbl.country).index("United States")
                       if "United States" in set(tbl.country) else 0)
g = df[(df.country == country) & (df.year >= start) & (df.year <= end)].dropna(subset=["gdp", "co2"]).set_index("year")
st.line_chart(pd.DataFrame({"GDP (index, start = 100)": g.gdp / g.gdp.iloc[0] * 100,
                            "CO2 (index, start = 100)": g.co2 / g.co2.iloc[0] * 100}))
row = tbl[tbl.country == country].iloc[0]
st.write(f"**{country}**: GDP {row.gdp_growth:+.1%} per year, CO2 {row.co2_growth:+.1%} per year, "
         f"so **{row.category}**.")

st.subheader("Do decouplers keep decoupling?")
prev_end = end - window
if prev_end - window + 1 >= int(df.year.min()):
    table, n = persistence(df, prev_end, end, window)
    st.write(f"Rows: category in {prev_end - window + 1} to {prev_end}. Columns: category of the same "
             f"{n} countries in {start} to {end}. Values are percent of each row.")
    st.dataframe((table * 100).round(0).astype(int))
else:
    st.caption("Shorten the window to compare with an earlier period.")

st.subheader("All countries")
st.dataframe(tbl.sort_values("co2_growth")[["country", "category", "gdp_growth", "co2_growth", "co2_mt"]]
             .rename(columns={"co2_mt": "CO2 (million tonnes)"}), hide_index=True)
