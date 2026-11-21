# Pending for the cleaning phase

Items marked `[x]` are done. File details are in [`README.md`](README.md).

## All datasets
- [ ] Trim every dataset to 1996–2025 (fertility starts in 1995, female LFP in 1960, wage gap in
      1970, SOCX in 1994; the Family Database sheets start in 1960–2005).
- [ ] Read SDMX files by code columns: the label columns are empty (pandas names them `Unnamed: N`).
- [ ] Re-run notebooks 05 (fertility) and 06 (GDP) on the new raw downloads. Their processed
      files were built from earlier downloads with label columns (e.g. `Reference area`); the new
      raw files may break them. Country names are in `src/wmp/countries.py`.
- [x] Re-run notebook 03 (education) on the new raw download (D-022).

## Per dataset
- [ ] **Fertility**: take Colombia from the World Bank (`raw/worldbank/01_fertility_worldbank.csv`,
      skip 4 header lines, keep only `Country Code == "COL"`; no 2025).
- [ ] **Weekly hours (3b)**: the USA rows are already in `03b_weekly_hours_oecd.csv` (D-023); mark
      them as "employees" using `WORKER_STATUS` (`ICSE93_1`, vs `_T` for the other 37 countries).
- [ ] **Gender wage gap**: decide what to do with the gaps (interpolate, or accept fewer
      observations); seven countries have only 6 years.
- [x] **Education**: split the two age groups (`Y25T34`, `Y25T64`) into separate columns, and decide
      how to treat the series-break flags (`OBS_STATUS=B`): kept as the `break` status (D-022).
- [ ] **SOCX**: split the two spending types (`_T` total, `K` in kind) into separate columns.
- [ ] **Family Database**: read the `_chart.csv` files with `sep=";"`, `decimal=","` and
      `encoding="cp1252"`, or (better, for the country-year panel) use the time-series sheets of
      the `.xlsx` workbooks. `07b` (PF2.1) has no time series.
- [ ] **Welfare regimes**: cite a source for the 10 countries with `ambiguous = yes`.
