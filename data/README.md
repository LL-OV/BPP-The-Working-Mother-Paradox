# Data catalogue

One entry per raw or external file. Raw files are never edited: cleaning happens in
`notebooks/` and `src/wmp/`, and writes to `data/processed/`. Pending cleaning steps are
listed in [`CLEANING_TODO.md`](CLEANING_TODO.md).

**Layout**

```
data/
  raw/oecd/             OECD SDMX API downloads (CSV)
  raw/worldbank/        World Bank downloads
  raw/family_database/  OECD Family Database: full Excel workbooks + single-chart CSV exports
  raw/klowf/            KLoWF microdata (KWDI licence, git-ignored, see docs/datasets/)
  external/             hand-made reference tables
  interim/              intermediate files (git-ignored)
  processed/            clean tables for the analysis
```

**File names**: `<number>_<variable>_<source>.<ext>`, lowercase, no spaces. The number is the
dataset number in the project's dataset list (1 fertility … 14 house prices); `a`/`b` split one
number into two datasets. `_chart` marks a single-chart CSV export of a Family Database workbook.

**Conventions used below**
- *Filters* are the SDMX key (`<dimension>=<code>`), as found in the file.
- *Countries* count the 38 OECD members; *period* is the first and last year in the file.
- *URL*: the API query documented in the project's dataset list. Where the file does not match
  that query exactly, the entry says so. The exact query actually used was not recorded.
- *Downloaded*: date of the local file.
- All OECD SDMX files are `format=csvfilewithlabels`, but the label columns are **empty** (headers
  read `REF_AREA,,MEASURE,,…`; pandas names them `Unnamed: N`). The only labels are on the 60 USA
  rows of `03b_weekly_hours_oecd.csv`. `02_female_lfp_oecd.csv` has no label columns at all. Use the codes.
- Gaps in the OECD files are filled from the World Bank (`raw/worldbank/`) in the cleaning phase,
  never in the raw files.
- `raw/oecd/README.md` gives a short overview of the folder.

---

## OECD SDMX (`raw/oecd/`)

### `01_fertility_oecd.csv` — total fertility rate
- **Source / dataset**: OECD Regional Demography, `OECD.CFE.EDS:DSD_REG_DEMO@DF_FERTILITY(2.4)`
- **Filters**: `FREQ=A`, `TERRITORIAL_LEVEL=CTRY`, `MEASURE=FERT_RATIO`, `AGE=_T`, `SEX=F`
- **Unit**: live births per woman (`BR_L_W`)
- **Countries / period**: 37/38 (no COL), 1995–2024
- **Downloaded**: 2026-11-20
- **URL**: `https://sdmx.oecd.org/public/rest/data/OECD.CFE.EDS,DSD_REG_DEMO@DF_FERTILITY,/A.CTRY.AUS+AUT+BEL+CAN+CHL+CRI+CZE+DNK+EST+FIN+FRA+DEU+GRC+HUN+ISL+IRL+ISR+ITA+JPN+KOR+LVA+LTU+LUX+MEX+NLD+NZL+NOR+POL+PRT+SVK+SVN+ESP+SWE+CHE+TUR+GBR+USA..FERT_RATIO._T..?startPeriod=1996&endPeriod=2025&format=csvfilewithlabels`
- **Known issues**
  - Colombia is not in this dataset: it comes from the World Bank (`raw/worldbank/`).
  - Korea starts in 1997.
  - 1995 is included (28 countries) although the query starts in 1996.
  - Only 31 countries have 2024.

### `02_female_lfp_oecd.csv` — female labour force participation, 25–54
- **Source / dataset**: OECD LFS indicators, `OECD.ELS.SAE:DSD_LFS@DF_LFS_INDIC(1.1)`
- **Filters**: `MEASURE=LF_RATE`, `SEX=F`, `AGE=Y25T54`, `LABOUR_FORCE_STATUS=LF`
- **Unit**: % of the population in the same sex and age group (`PT_POP_SUB`)
- **Countries / period**: 38/38, 1960–2025
- **Downloaded**: 2026-11-20
- **URL**: not recorded. The project's dataset list gives a query for `DSD_LFS@DF_IALFS_LF_WAP_Q`,
  which is **not** the dataflow in this file. Add the real query here.
- **Known issues**
  - Taken from `DF_LFS_INDIC` instead of the IALFS because the IALFS has no Chile for 25–54.
  - Years from 1960 (start differs by country): trim to 1996–2025.
  - Colombia starts in 2001 and has no 2006. Latvia, Lithuania and Slovenia start in 2000.
  - The OECD marks this dataflow as "non-production".

### `03a_annual_hours_oecd.csv` — average annual hours actually worked
- **Source / dataset**: `OECD.ELS.SAE:DSD_HW@DF_AVG_ANN_HRS_WKD(1.0)`
- **Filters**: `MEASURE=HW`, `LABOUR_FORCE_STATUS=EMP`, `HOURS_TYPE=ACTUAL`, `WORKER_STATUS=_T`, `JOB_COVERAGE=_T`
- **Unit**: hours per year per person in employment (`H_Y_PS`)
- **Countries / period**: 38/38, 1996–2025
- **Downloaded**: 2026-11-20
- **URL**: `https://sdmx.oecd.org/public/rest/data/OECD.ELS.SAE,DSD_HW@DF_AVG_ANN_HRS_WKD,/AUS+AUT+BEL+CAN+CHL+COL+CRI+CZE+DNK+EST+FIN+FRA+DEU+GRC+HUN+ISL+IRL+ISR+ITA+JPN+KOR+LVA+LTU+LUX+MEX+NLD+NZL+NOR+POL+PRT+SVK+SVN+ESP+SWE+CHE+TUR+GBR+USA........_T....?startPeriod=1996&endPeriod=2025&format=csvfilewithlabels`
- **Known issues**
  - The OECD says these data are for trends over time, **not for comparing levels between countries**.
  - Not split by sex.
  - One empty value: COL 2025.
  - Not the same measure as `03b` (actual hours per year vs usual hours per week): they cannot be
    converted into each other, so `03a` is kept as an independent dataset. Use it for changes within
    each country over time; use `03b` to compare countries.

### `03b_weekly_hours_oecd.csv` — average usual weekly hours, by sex, 25–54
- **Source / dataset**: `OECD.ELS.SAE:DSD_HW@DF_AVG_USL_WK_WKD(1.0)`
- **Filters**: `SEX=F+M`, `AGE=Y25T54`, `LABOUR_FORCE_STATUS=EMP`, `HOURS_TYPE=USUAL`, `WORK_TIME_ARNGMNT=_T`, `JOB_COVERAGE=MAIN`;
  `WORKER_STATUS=_T` (all workers) for 37 countries and `WORKER_STATUS=ICSE93_1` (employees) for the USA
- **Unit**: hours per week per person (`H_WK_PS`), main job
- **Countries / period**: 38/38, 1996–2025 (2,096 rows: 2,036 for the 37 countries, 60 for the USA)
- **Downloaded**: 2026-11-20, as two queries combined into this file (D-023):
  - 37 countries, all workers: `https://sdmx.oecd.org/public/rest/data/OECD.ELS.SAE,DSD_HW@DF_AVG_USL_WK_WKD,/AUS+AUT+BEL+CAN+CHL+COL+CRI+CZE+DNK+EST+FIN+FRA+DEU+GRC+HUN+ISL+IRL+ISR+ITA+JPN+KOR+LVA+LTU+LUX+MEX+NLD+NZL+NOR+POL+PRT+SVK+SVN+ESP+SWE+CHE+TUR+GBR+USA...F+M.Y25T54...._T._T...?startPeriod=1996&endPeriod=2025&format=csvfilewithlabels`
  - USA, employees (re-downloaded with `AGE=Y25T54` only; the first download also had `AGE=_T`): `https://sdmx.oecd.org/public/rest/data/OECD.ELS.SAE,DSD_HW@DF_AVG_USL_WK_WKD,/USA...F+M.Y25T54....ICSE93_1._T...?startPeriod=1996&endPeriod=2025&format=csvfilewithlabels`
- **Combined file**: the rows of the first download unchanged, then the 60 USA rows, sorted by sex
  and year. The header is the first download's (empty label columns); the USA rows keep their labels.
  The two original files are in the git history (before commit `6ae58cc`).
- **Known issues**
  - Two rows per country-year (F and M).
  - The USA has no `WORKER_STATUS=_T` series, so its rows are employees only (`ICSE93_1`).
    Employees ≠ total employment (excludes the self-employed): label the USA as "employees", and
    tell its rows apart by `WORKER_STATUS`.
  - Korea and Japan have no employees series (found when downloading; not re-checked here), so the
    USA cannot be compared with them on the same definition.
  - The OECD marks this dataflow as "non-production".

### `04_gender_wage_gap_oecd.csv` — gender wage gap
- **Source / dataset**: `OECD.ELS.SAE:DSD_EARNINGS@GENDER_WAGE_GAP(1.1)`
- **Filters**: `MEASURE=GWP`, `AGGREGATION_OPERATION=MEDIAN`, `SEX=_T`
- **Unit**: gap in median earnings of full-time employees, % of men's earnings (`PT_WG_SAL_M_D`)
- **Countries / period**: 38/38, 1970–2025
- **Downloaded**: 2026-11-20
- **URL**: `https://sdmx.oecd.org/public/rest/data/OECD.ELS.SAE,DSD_EARNINGS@GENDER_WAGE_GAP,/AUS+AUT+BEL+CAN+CHL+COL+CRI+CZE+DNK+EST+FIN+FRA+DEU+GRC+HUN+ISL+IRL+ISR+ITA+JPN+KOR+LVA+LTU+LUX+MEX+NLD+NZL+NOR+POL+PRT+SVK+SVN+ESP+SWE+CHE+TUR+GBR+USA.....MEDIAN._T?startPeriod=1996&endPeriod=2025&format=csvfilewithlabels`
  (the file starts in 1970, so it was not downloaded with this `startPeriod`)
- **Known issues**
  - Median only.
  - Luxembourg, Iceland, Ireland, Netherlands, Greece, Portugal and Türkiye have only 6 years of
    data; Estonia and Lithuania 7, Latvia 8.

### `05_tertiary_attainment_oecd.csv` — female tertiary educational attainment
- **Source / dataset**: Education at a Glance, `OECD.EDU.IMEP:DSD_EAG_LSO_EA@DF_LSO_NEAC_DISTR_EA(1.0)`
- **Filters**: `SEX=F`, `AGE=Y25T34+Y25T64`, `ATTAINMENT_LEV=ISCED11A_5T8`, `STATISTICAL_OPERATION=OBS`, `FREQ=A`
- **Unit**: % of women in the age group (`PT_POP_SEX_AGE`)
- **Countries / period**: 38/38, 1996–2025
- **Downloaded**: 2026-11-20
- **URL**: `https://sdmx.oecd.org/public/rest/data/OECD.EDU.IMEP,DSD_EAG_LSO_EA@DF_LSO_NEAC_DISTR_EA,/AUS+AUT+BEL+CAN+CHL+COL+CRI+CZE+DNK+EST+FIN+FRA+DEU+GRC+HUN+ISL+IRL+ISR+ITA+JPN+KOR+LVA+LTU+LUX+MEX+NLD+NZL+NOR+POL+PRT+SVK+SVN+ESP+SWE+CHE+TUR+GBR+USA.F.Y25T34+Y25T64.ISCED11A_5T8..........OBS...A?startPeriod=1996&endPeriod=2025&format=csvfilewithlabels`
- **Known issues**
  - It is attainment (share holding a tertiary degree), **not enrolment**.
  - Two age groups (25–34 and 25–64): two rows per country-year.
  - Series breaks (`OBS_STATUS=B`): 690 values in 31 countries, almost all in **1996–2013**
    (plus 2 in 2016 and 2 in 2025). The break is linked to the change to ISCED 2011, but the flags
    are on the years before it, not "from 2012".
  - 134 empty values (`OBS_STATUS=O`, missing).
  - Only the tertiary level (the earlier download also had the two lower levels). The 25–64 values
    are identical to the earlier download.
  - The label columns are empty: country names come from `src/wmp/countries.py`.
  - Clean table: `processed/oecd/oecd_female_education_attainment_1996_2025.csv`, one column per age
    group (`notebooks/oecd/old_notes/03_oecd_female_education_cleaning.ipynb`, D-022).

### `06b_family_spending_socx_oecd.csv` — public family spending (SOCX)
- **Source / dataset**: `OECD.ELS.SPD:DSD_SOCX_AGG@DF_SOCX_AGG(1.0)`
- **Filters**: `FREQ=A`, `UNIT_MEASURE=PT_B1GQ`, `EXPEND_SOURCE=ES10` (public), `SPENDING_TYPE=_T+K`, `PROGRAMME_TYPE=TP51` (family)
- **Unit**: % of GDP
- **Countries / period**: 38/38, 1994–2023
- **Downloaded**: 2026-11-20
- **URL**: `https://sdmx.oecd.org/public/rest/data/OECD.ELS.SPD,DSD_SOCX_AGG@DF_SOCX_AGG,/AUS+AUT+BEL+CAN+CHL+COL+CRI+CZE+DNK+EST+FIN+FRA+DEU+GRC+HUN+ISL+IRL+ISR+ITA+JPN+KOR+LVA+LTU+LUX+MEX+NLD+NZL+NOR+POL+PRT+SVK+SVN+ESP+SWE+CHE+TUR+GBR+USA.A..PT_B1GQ.ES10._T+K.TP51.?startPeriod=1996&endPeriod=2025&format=csvfilewithlabels`
  (the file starts in 1994, so it was not downloaded with this `startPeriod`)
- **Known issues**
  - Two series: total (`_T`, cash + in kind) and in kind (`K`, services): two rows per country-year.
  - `TP51` is all family benefits, not only childcare: robustness check, the main childcare
    variable is `06a`.
  - Very few values after 2021: 13 countries in 2022, 5 in 2023 (38 every year up to 2021).
  - 98 empty values.

### `07_trends_in_leave_entitlements_around_childbirth.csv` — leave entitlements around childbirth
- **Source / dataset**: OECD Family Database, PF2.5. **Not an SDMX file**: it is a CSV export of the
  `Time-Series` sheet of `family_database/07a_leave_trends_family_database.xlsx` (checked: same
  2,166 rows and the same values).
- **Format**: `;`-separated, `,` as the decimal mark, UTF-8 with BOM, `..` for missing values.
  Line 1 has the 18 variable codes (e.g. `Maternity_paid`, `Total_paid`, `Patleave`), line 2 their
  descriptions, lines 3–7 are empty, line 8 is a `Country;Year;Figure;…` header, data start on line 9.
- **Unit**: weeks
- **Countries / period**: 38/38 (country names, not ISO codes), 1970–2026, one row per country-year
- **Added**: 2026-11-21 (commit `175a843`)
- **Known issues**
  - 11,141 cells are `..` (not applicable or missing).
  - Trim to 1996–2025.
- **Use**: for now, this file is the source for leave entitlements; the `family_database/` files are
  not used. If more detail is needed, the Family Database has it: `07a` (the full workbook),
  `07b` (parental leave systems, latest year only) and `13` (use of childbirth leave).
  `notebooks/oecd/old_notes/06_leave_entitlements_data_cleaning.ipynb` still reads the `07a` workbook (same values).

### `08_gdp_per_capita_oecd.csv` — GDP per capita
- **Source / dataset**: `OECD.SDD.NAD:DSD_NAMAIN10@DF_TABLE1_EXPENDITURE_HCPC(2.0)`
- **Filters**: `FREQ=A`, `TRANSACTION=B1GQ_POP`, `UNIT_MEASURE=USD_PPP_PS`, `PRICE_BASE=V`
- **Unit**: US dollars per person, PPP, **current prices**
- **Countries / period**: 38/38, 1996–2025
- **Downloaded**: 2026-11-20
- **URL**: `https://sdmx.oecd.org/public/rest/data/OECD.SDD.NAD,DSD_NAMAIN10@DF_TABLE1_EXPENDITURE_HCPC,/A.AUS+AUT+BEL+CAN+CHL+COL+CRI+CZE+DNK+EST+FIN+FRA+DEU+GRC+HUN+ISL+IRL+ISR+ITA+JPN+KOR+LVA+LTU+LUX+MEX+NLD+NZL+NOR+POL+PRT+SVK+SVN+ESP+SWE+CHE+TUR+GBR+USA...B1GQ_POP.......?startPeriod=1996&endPeriod=2025&format=csvfilewithlabels`
- **Known issues**: current prices include inflation (use logs and year effects).

---

## World Bank (`raw/worldbank/`)

### `01_fertility_worldbank.csv` (+ `_metadata_country.csv`, `_metadata_indicator.csv`)
- **Source / dataset**: World Development Indicators, `SP.DYN.TFRT.IN` (fertility rate, total,
  births per woman); bulk CSV `API_SP.DYN.TFRT.IN_DS2_en_csv_v2_61105` (last updated 2026-11-11)
- **Filters**: none (all countries and aggregates, 1960–2025, wide format, 4 header lines to skip)
- **Unit**: births per woman
- **Countries / period**: 266 rows. Colombia: 1960–2024 (no 2025).
- **Downloaded**: 2026-11-20
- **URL**: not recorded (bulk download). The project's dataset list gives the API query for Colombia
  only: `https://api.worldbank.org/v2/country/COL/indicator/SP.DYN.TFRT.IN?format=json&date=1996:2025&per_page=200`
- **Known issues**: only Colombia is used, to fill the gap in `01_fertility_oecd.csv`.

---

## OECD Family Database (`raw/family_database/`)

The `.xlsx` files are the full workbooks; the `_chart.csv` files are exports of one chart, i.e.
one year (or a few reference years) per country. **The `_chart.csv` files are not usable for the
country-year model**: use the time-series sheets of the workbooks. They are `;`-separated, with
`,` as the decimal mark, in `cp1252`, and have title lines above the header.

All workbooks: `https://webfs.oecd.org/Els-com/Family_Database/<original name>.xlsx`.

| File | Indicator | Original name | Downloaded | Time-series sheets (country × year) |
|---|---|---|---|---|
| `06a_childcare_spending_family_database.xlsx` | PF3.1 public spending on ECEC, % of GDP | `PF3_1_Public_spending_on_childcare_and_early_education` | 2026-11-20 | `Time-series` (1980–…) |
| `07a_leave_trends_family_database.xlsx` | PF2.5 leave entitlements around childbirth | `PF2_5_Trends_in_leave_entitlements_around_childbirth` | 2026-11-08 | `Time-Series` (used by notebook 06; CSV copy in `raw/oecd/07_…csv`, the source in use) |
| `07b_leave_systems_family_database.xlsx` | PF2.1 parental leave systems (incl. full-rate equivalent weeks) | `PF2_1_Parental_leave_systems` | 2026-11-20 | **none**: tables and charts for the latest year only |
| `10_maternal_employment_family_database.xlsx` | LMF1.2 maternal employment rates | `LMF_1_2_Maternal_Employment` | 2026-11-20 | `MER-PT-FT-15-64`, `MER-Child-Age-15-64`, `MER-Child-Num-15-64`, `MER-Education-15-64`, `MER-Leave-Status-15-64`, and the same five for `25-54` (1998–…, several rows per country) |
| `11_childcare_enrolment_family_database.xlsx` | PF3.2 enrolment in ECEC | `PF3_2_Enrolment_childcare_preschool` | 2026-11-20 | `Enrolment_0-2-year-olds`, `Enrolment_3-5-year-olds` (2005–…) |
| `12_mother_age_birth_family_database.xlsx` | SF2.3 mean age of mothers at childbirth | `SF_2_3_Age_mothers_childbirth` | 2026-11-20 | `Mean-age-birth` (1960–…), `Mean-age-first-birth` (1960–2020), `Fertility-by-age` (1960–…, one row per age group) |
| `13_leave_use_family_database.xlsx` | PF2.2 use of childbirth leave | `PF2-2-Use-childbirth-leave` | 2026-11-20 | `Maternity_leave`, `Paternity_leave`, `Parental_leave` (2005–…) |

Chart CSV exports (one chart, one year): `06a_…_chart.csv` (Chart PF3.1.A), `07b_…_chart.csv`
(Table PF2.1.A), `10_…_chart.csv` (Chart LMF1.2.A), `11_…_chart.csv` (Chart PF3.2.A),
`12_…_chart.csv` (Chart SF2.3.A), `13_…_chart.csv` (sheet `Parental_leave`, 2005–2024), all
downloaded 2026-11-20.

**Known issues (all workbooks)**: layouts differ between workbooks and between sheets (title rows,
a `Note` column, `..` for missing values, footnote letters in country names such as
`Luxembourg (b)`). Inspect each sheet before parsing. The last year of each time series was not
checked yet.

---

## External (`external/`)

### `09_welfare_regimes_manual.csv` — welfare-regime typology
- **Source**: made by hand from the literature (Esping-Andersen 1990; Ferrera 1996; Holliday 2000;
  Fenger 2007). Not a download.
- **Columns**: `iso3`, `country`, `welfare_regime`, `ambiguous`, `note`
- **Countries**: 38 OECD members (one row each); time-invariant.
- **Created**: 2026-11-20
- **Known issues**: **draft**. The 10 countries with `ambiguous = yes` need a cited source
  before they are used in the report. Absorbed by country fixed effects.
