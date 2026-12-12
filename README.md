# Decoupling Radar

**Which countries grew their economy while cutting CO2, and do they keep doing it?**

An interactive data app built on open data from Our World in Data. It classifies 164 countries by how their GDP and CO2 emissions moved together over a chosen window of years, and checks whether countries that decoupled in one decade kept decoupling in the next.

**Live app:** _add your Streamlit link here after deploying_

![Economy vs emissions](reports/scatter.png)

_A few extreme points (for example economies that shrank sharply) fall outside the plotted axes._

## Key findings (2013 to 2022)

| Category | Countries |
|---|---|
| Absolute decoupling (GDP up, CO2 clearly down) | 35 |
| Relative decoupling (CO2 flat or rising, but slower than GDP) | 51 |
| Coupled (CO2 grows as fast as or faster than GDP) | 49 |
| Economy flat or shrinking (decoupling not meaningful) | 29 |

Examples (average yearly growth over the window):

| Country | GDP | CO2 | Category |
|---|---|---|---|
| United Kingdom | +0.9% | -4.4% | Absolute decoupling |
| Germany | +1.1% | -2.7% | Absolute decoupling |
| United States | +2.0% | -1.2% | Absolute decoupling |
| China | +5.9% | +1.8% | Relative decoupling |
| India | +5.1% | +3.3% | Relative decoupling |
| Vietnam | +5.9% | +8.9% | Coupled |

### 1. Absolute decoupling tends to last
Of the countries that showed absolute decoupling in 2003 to 2012, **70%** were still in that category in 2013 to 2022. 17% slipped to relative decoupling, 10% to a flat or shrinking economy, and 3% became coupled. Coupled countries were stickier than relative decouplers: 50% stayed coupled.

![Persistence](reports/persistence.png)

_Rows may not add up to exactly 100% because of rounding._

### 2. The answer depends on the window you choose
Number of countries per category by trend-window length (years ending 2022):

| Window | Absolute | Relative | Coupled | Flat or shrinking |
|---|---|---|---|---|
| 5 | 40 | 34 | 39 | 51 |
| 8 | 36 | 45 | 46 | 37 |
| 10 | 35 | 51 | 49 | 29 |
| 12 | 36 | 59 | 45 | 24 |
| 15 | 36 | 66 | 44 | 18 |

Absolute decoupling stays at roughly 35 to 40 countries for every window, but many countries move between the other categories as the window changes. Treat any single label as approximate.

### 3. The COVID years matter, but not hugely
Removing 2020 and 2021 from the 2013 to 2022 window changed the category of 19 of 164 countries.

## How it works

1. Keep real countries only (rows for the World, continents and income groups are dropped).
2. For each country and window, compute the average yearly growth of GDP and of CO2 as the slope of log(value) against year. This is steadier than comparing only the first and last year.
3. Classify with a simple, documented rule (tolerance of 0.5% per year counts as flat):
   - GDP growth below 0.5% per year: economy flat or shrinking
   - otherwise CO2 growth at or below -0.5% per year: absolute decoupling
   - otherwise CO2 growth below GDP growth: relative decoupling
   - otherwise: coupled
4. For persistence, classify the same countries in two consecutive windows and cross-tabulate.

A country needs data for at least 80% of the years in a window (and at least 4 points) to be included.

## Run it

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
streamlit run app.py               # the app
pytest -q                          # the tests
python -m scripts.make_report      # regenerates the charts and reports/summary.json
```

The small trimmed data file is already included (`data/processed/slim.csv`). To rebuild it from the original, download `owid-co2-data.csv` into `data/` from the Our World in Data CO2 repository on GitHub and run `python -m src.prep`.

With Docker:

```bash
docker build -t decoupling-radar .
docker run -p 8501:8501 decoupling-radar
```

## Deploy for free (Streamlit Community Cloud)

1. Push this repository to your GitHub account.
2. Sign in at share.streamlit.io with GitHub and choose **Create app**.
3. Select the repository, branch `main` and main file `app.py`, then deploy.
4. Paste the resulting link at the top of this README.

Free hosting may put the app to sleep when idle, so the first load can be slow, and free-tier limits can change.

## Project layout

```
app.py                     Streamlit app
src/prep.py                trims the raw file to the columns needed
src/decouple.py            growth rates, classification, persistence
tests/test_decouple.py     unit tests (including a regression test for short windows)
scripts/make_report.py     charts and numbers used in this README
data/processed/slim.csv    trimmed data (credit below)
reports/                   charts and summary.json
```

## Limitations

- CO2 figures are **territorial** (emissions inside a country's borders, excluding land-use change). A country can look better partly by importing carbon-heavy goods.
- GDP data ends in 2022, so the latest window ends there even though CO2 data continues.
- The 0.5% per year tolerance and the window length are judgment calls, and results near the thresholds are sensitive (see finding 2).
- Trends over 2013 to 2022 include the 2020 pandemic shock.
- Decoupling here means emissions are not rising with GDP. It does not mean emissions are falling fast enough to meet climate goals, and the analysis does not show that any policy caused the change.

## Data credit

Data from [Our World in Data](https://github.com/owid/co2-data), licensed under Creative Commons BY 4.0. Emissions come from the Global Carbon Budget, and GDP (inflation-adjusted international dollars) comes from the Maddison Project Database. Please follow Our World in Data's citation guidance when reusing the data.
