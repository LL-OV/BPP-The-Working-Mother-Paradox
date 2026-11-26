"""Readers for the raw OECD SDMX downloads in `data/raw/oecd/`.

The clean OECD tables (`data/processed/oecd/cleaned_tables/`) leave Korea out (D-024, proposed),
so comparisons between KLoWF and the OECD figures for Korea read the raw files. Values are
returned as published, with no gap filling.
"""

import pandas as pd

from wmp.paths import RAW_OECD

SDMX_COLUMNS = ["REF_AREA", "SEX", "AGE", "TIME_PERIOD", "OBS_VALUE"]


def raw_series(file_name, country="KOR", sex="F", age="Y25T54"):
    """One country's series from a raw OECD file, indexed by year (`TIME_PERIOD`).

    The filters must leave a single value per year; the function stops otherwise, so a file
    with several series for the same country, sex and age is never mixed up silently.
    """
    data = pd.read_csv(RAW_OECD / file_name, usecols=SDMX_COLUMNS)
    rows = data[(data["REF_AREA"] == country) & (data["SEX"] == sex) & (data["AGE"] == age)]
    series = rows.set_index("TIME_PERIOD")["OBS_VALUE"].sort_index()
    assert series.index.is_unique, f"{file_name}: more than one {country}/{sex}/{age} series"
    return series
