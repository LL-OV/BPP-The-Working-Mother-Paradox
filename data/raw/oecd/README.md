# OECD raw data

Country-level indicators for the 38 OECD members, downloaded from the OECD Data Explorer
(SDMX API). One file per dataset, named `<number>_<variable>_oecd.csv`, numbered as in the
project's dataset list. Full details for each file (exact query, filters, coverage, known
issues) are in the catalogue, [`data/README.md`](../../README.md).

## How to read these files

- They are raw downloads: do not edit them. Cleaning happens in `notebooks/` and `src/wmp/` and
  writes to `data/processed/oecd/`. Gaps are filled from the World Bank (`data/raw/worldbank/`)
  in the cleaning phase, not here.
- Every file except `07` is SDMX-CSV (`format=csvfilewithlabels`): one row per observation, with
  code columns such as `REF_AREA` (ISO3 country code), `TIME_PERIOD` (year), `OBS_VALUE` (value)
  and `OBS_STATUS` (observation status: `A` is a normal value; other codes flag series breaks,
  estimates, provisional or missing values). The label columns next to each code are empty (except
  on the USA rows of `03b`; `02` has none), so read the codes.
- Some files have more than one row per country-year (by sex, age group or spending type): filter
  on that dimension before using them.

## Datasets

| File | Indicator | Unit | Breakdown |
|---|---|---|---|
| `01_fertility_oecd.csv` | Total fertility rate | births per woman | country × year (no Colombia) |
| `02_female_lfp_oecd.csv` | Female labour force participation, ages 25–54 | % of women 25–54 | country × year |
| `03a_annual_hours_oecd.csv` | Average annual hours actually worked | hours per year per worker | country × year, both sexes |
| `03b_weekly_hours_oecd.csv` | Average usual weekly hours, main job, ages 25–54 | hours per week | country × sex × year |
| `04_gender_wage_gap_oecd.csv` | Gender gap in median earnings of full-time employees | % of men's earnings | country × year |
| `05_tertiary_attainment_oecd.csv` | Women with a tertiary degree | % of women in the age group | country × age group (25–34, 25–64) × year |
| `06b_family_spending_socx_oecd.csv` | Public spending on family benefits (SOCX) | % of GDP | country × spending type (total, in kind) × year |
| `07_trends_in_leave_entitlements_around_childbirth.csv` | Leave entitlements around childbirth (maternity, parental, paternity) | weeks | country × year, 18 indicators as columns |
| `08_gdp_per_capita_oecd.csv` | GDP per capita, current prices, PPP | US dollars per person | country × year |

## Exceptions

- **`03a` and `03b` are two different measures**, not one dataset in two parts: actual hours per
  year (all workers, comparable over time within a country only) versus usual hours per week (by
  sex, comparable between countries). They cannot be converted into each other.
- **`03b` combines two downloads** of the same dataflow (decision D-023): 37 countries for all
  workers (`WORKER_STATUS=_T`), and the USA for employees only (`WORKER_STATUS=ICSE93_1`), the only
  series the OECD has for it. Tell them apart by `WORKER_STATUS`.
- **`07` is not an SDMX file**: it is a copy, as CSV, of the time-series sheet of the OECD Family
  Database workbook PF2.5, with its own layout (`;`-separated, country names instead of codes; see
  the catalogue for how to read it).
- **Leave entitlements**: for now, use `07` and not the files in `data/raw/family_database/`. If
  more detail is needed, the Family Database has it: the full PF2.5 workbook (`07a`), parental
  leave systems (`07b`, latest year only) and use of childbirth leave (`13`).
- **Childcare spending**: `06b` is all public family benefits. Public spending on early childhood
  education and care alone (`06a`) is a different indicator, in `data/raw/family_database/`.
