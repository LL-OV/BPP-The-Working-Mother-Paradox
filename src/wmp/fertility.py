"""Complete OECD fertility panel, with gaps filled from the World Bank.

The OECD download (`data/raw/oecd/01_fertility_oecd.csv`) misses 106 of the 38 x 29
country-years: Colombia entirely, most of Chile, and some years at the start or end of other
series. The World Bank's `SP.DYN.TFRT.IN` is the same indicator (births per woman) and covers
all of them; where both sources have a value the median difference is 0.00.

Rules:
- keep the OECD value whenever it is valid;
- otherwise take the World Bank value, unchanged, and say so in `source`;
- the OECD United Kingdom series repeats 1.48 in every year except 2013-2018 (already in the
  raw download), so those 1.48 values are treated as invalid and replaced too.

Run `python -m wmp.fertility` to write `data/processed/oecd/oecd_fertility_rate_1996_2024.csv`
(this replaces the unfilled table that `notebooks/oecd/old_notes/05_fertility-rate-cleaning.ipynb` saves).
"""

import pandas as pd

from wmp.countries import OECD_COUNTRIES
from wmp.paths import PROCESSED_OECD, RAW_OECD, RAW_WORLDBANK

OECD_FILE = RAW_OECD / "01_fertility_oecd.csv"
WORLDBANK_FILE = RAW_WORLDBANK / "01_fertility_worldbank.csv"
OUTPUT = PROCESSED_OECD / "oecd_fertility_rate_1996_2024.csv"
YEARS = range(1996, 2025)

# The download has no label column for OBS_STATUS (SDMX observation status codes)
STATUS_LABELS = {"A": "Normal value", "B": "Time series break", "E": "Estimated value",
                 "P": "Provisional value"}

# OECD values known to be wrong in the source, as (country_code, value)
INVALID_OECD = {("GBR", 1.48)}


def load_worldbank():
    """World Bank fertility for the OECD countries, long: country_code, year, fertility_rate_wb."""
    wb = pd.read_csv(WORLDBANK_FILE, skiprows=4)  # 4 metadata lines above the header
    wb = wb[wb["Country Code"].isin(OECD_COUNTRIES)]
    return (wb.melt(id_vars="Country Code", value_vars=[str(y) for y in YEARS],
                    var_name="year", value_name="fertility_rate_wb")
              .rename(columns={"Country Code": "country_code"})
              .astype({"year": "int64"}))


def load_oecd():
    """OECD fertility, long: country_code, year, fertility_rate_oecd, status_code, status_label."""
    oecd = pd.read_csv(OECD_FILE)
    oecd = oecd[oecd["TIME_PERIOD"].isin(YEARS)]  # the download also has 1995
    return (oecd[["REF_AREA", "TIME_PERIOD", "OBS_VALUE", "OBS_STATUS"]]
                .rename(columns={"REF_AREA": "country_code", "TIME_PERIOD": "year",
                                 "OBS_VALUE": "fertility_rate_oecd", "OBS_STATUS": "status_code"})
                .assign(status_label=lambda d: d["status_code"].map(STATUS_LABELS))
                .astype({"year": "int64"}))


def build_filled_fertility():
    """One row per OECD country x year 1996-2024, with value, source and OECD status."""
    oecd = load_oecd()
    grid = pd.MultiIndex.from_product([list(OECD_COUNTRIES), YEARS],
                                      names=["country_code", "year"]).to_frame(index=False)
    panel = (grid.merge(oecd, how="left")
                 .merge(load_worldbank(), how="left"))
    panel.insert(1, "country", panel["country_code"].map(OECD_COUNTRIES))

    invalid = pd.Series([(c, v) in INVALID_OECD for c, v in
                         zip(panel["country_code"], panel["fertility_rate_oecd"])])
    use_oecd = panel["fertility_rate_oecd"].notna() & ~invalid
    panel["fertility_rate"] = panel["fertility_rate_oecd"].where(use_oecd, panel["fertility_rate_wb"])
    panel["source"] = "oecd"
    panel.loc[~use_oecd & panel["fertility_rate_oecd"].isna(), "source"] = "worldbank_gap"
    panel.loc[invalid, "source"] = "worldbank_invalid_oecd"

    assert panel["fertility_rate"].notna().all(), "World Bank does not cover every gap"
    assert not panel.duplicated(["country_code", "year"]).any()
    columns = ["country_code", "country", "year", "fertility_rate", "source", "status_code",
               "status_label", "fertility_rate_oecd", "fertility_rate_wb"]
    return panel[columns].sort_values(["country_code", "year"]).reset_index(drop=True)


if __name__ == "__main__":
    filled = build_filled_fertility()
    filled.to_csv(OUTPUT, index=False)
    print(OUTPUT)
    print(filled["source"].value_counts().to_string())
