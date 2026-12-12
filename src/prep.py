import pandas as pd

def make_slim(src="data/owid-co2-data.csv", dst="data/processed/slim.csv", since=1990):
    df = pd.read_csv(src)
    df = df[df.iso_code.notna() & ~df.iso_code.astype(str).str.startswith("OWID")]   # real countries only
    df = df[df.year >= since][["country", "iso_code", "year", "gdp", "co2", "population"]]
    df.to_csv(dst, index=False)
    print(len(df), "rows,", df.country.nunique(), "countries")

if __name__ == "__main__":
    make_slim()
