# OECD female tertiary attainment dataset overview (1996–2025)

Overview of `data/raw/oecd/05_tertiary_attainment_oecd.csv`, the source of the "university education"
indicator of D-001. The figures below were read from the file itself; the step-by-step profile, tables
and charts are in `notebooks/oecd/old_notes/03_oecd_female_education_cleaning.ipynb`. Statements about the source are
taken from the OECD and from the pages linked in each section. Download details (exact query URL) are in
`data/README.md`.

## 1. What it is

- **Producer:** OECD, Directorate for Education and Skills (SDMX agency `OECD.EDU.IMEP`).
- **Publication:** *Education at a Glance* (EAG). The file's `QUESTIONNAIRE` column says `NEAC`
  (*LSO-NEAC regular data collection*).
- **Dataflow:** `DSD_EAG_LSO_EA@DF_LSO_NEAC_DISTR_EA` version 1.0, *Adults' educational attainment
  distribution, by age group and gender*.
- **Download page:** [OECD Data Explorer](https://data-explorer.oecd.org/vis?df[ds]=dsDisseminateFinalDMZ&df[id]=DSD_EAG_LSO_EA@DF_LSO_NEAC_DISTR_EA&df[ag]=OECD.EDU.IMEP&df[vs]=1.0).
  The full dataflow also has men, totals, other age groups and other education levels; this file is a
  filtered extract (section 2).
- **Indicator:** share of **women aged 25–34** and of **women aged 25–64** whose highest completed level
  of education is **tertiary** (ISCED 2011 levels 5–8), as a percentage of all women of that age
  (`UNIT_MEASURE = PT_POP_SEX_AGE`, *Percentage of population in the same sex and age*).
- **Unit of observation:** country × age group × year.
- **Period:** 1996–2025, annual.

## 2. File (`data/raw/oecd/`, in git)

| File | Level | Years | Rows | Columns | Countries | Unique key |
|---|---|---|---|---|---|---|
| `05_tertiary_attainment_oecd.csv` | Country × age group × year | 1996–2025 | 2,108 | 50 | 38 | `REF_AREA` + `AGE` + `TIME_PERIOD` |

- **Format:** SDMX-CSV, long format (one row per observation). Every code column is followed by a slot
  for its label, but **all label slots are empty** in this download (pandas names them `Unnamed: N`;
  `STRUCTURE_NAME` is empty too). Country names therefore come from `src/wmp/countries.py`.
- **Key:** no duplicated `REF_AREA` + `AGE` + `TIME_PERIOD`.
- **Filters of the extract:** `SEX = F`, `AGE = Y25T34 + Y25T64`, `ATTAINMENT_LEV = ISCED11A_5T8`,
  `STATISTICAL_OPERATION = OBS`, `FREQ = A`, the 38 member countries (no OECD aggregate).
- **Downloaded:** 2026-11-20 (commit `b6132af`). It replaced an earlier download
  (`FEMALE-EDUCATION-RATE-OECD-1996-2025.csv`, 2026-11-08) that had the three education levels for women
  aged 25–64, the OECD aggregate and filled label columns. **The 25–64 tertiary values and statuses are
  identical in both downloads** (1,054 rows compared).

## 3. Coverage

- **Countries:** the 38 OECD member countries.
- **Age groups:** 2 (`Y25T34`, `Y25T64`), 1,054 rows each. The 25–34 group is part of the 25–64 group.
- **Years:** 1996–2025 (30). The full grid would be 38 × 2 × 30 = 2,280 cells; 2,108 rows exist and
  1,974 have a value (986 for 25–34, 988 for 25–64).

Focus countries of the project (cells out of 60 = 2 age groups × 30 years; both groups miss the same
years):

| Country | Cells with a value | Gaps | Where (each year in both groups) |
|---|---|---|---|
| `KOR` Korea | 58 | 2 | 1996 (no row) |
| `SWE` Sweden | 58 | 2 | 1996 (no row) |
| `DNK` Denmark | 56 | 4 | 1996, 1997 (no row) |
| `FIN` Finland | 48 | 12 | 1996–1999, 2001, 2002 (no row) |
| `NOR` Norway | 42 | 18 | 1996–2004 (no row) |
| `ISL` Iceland | 42 | 18 | missing value (`O`) 1997–2002; no row in 1996, 2024 and 2025 |

## 4. Keys and linking

- **Country:** `REF_AREA` (ISO 3166 alpha-3, e.g. `KOR`) and **year:** `TIME_PERIOD` (integer). The other
  OECD CSVs in `data/raw/oecd/` have the same `REF_AREA`, `TIME_PERIOD` and `OBS_VALUE` columns. Their
  column order differs, so select columns by name, never by position.
- **Age group:** `AGE`. Pivot it to columns (one per group) before joining, otherwise a join repeats every
  country-year twice.

## 5. Codes

### Age groups (`AGE`)

| Code | Meaning |
|---|---|
| `Y25T34` | Women aged 25 to 34 |
| `Y25T64` | Women aged 25 to 64 |

### Education level (`ATTAINMENT_LEV`, constant)

`ISCED11A_5T8` = tertiary education: ISCED 2011 levels 5 (short-cycle tertiary), 6 (bachelor's), 7
(master's) and 8 (doctoral), or equivalent. The `A` in `ISCED11A` stands for *attainment* (completed
level). Level definitions: [UNESCO, ISCED 2011](https://uis.unesco.org/sites/default/files/documents/international-standard-classification-of-education-isced-2011-en.pdf).

### Observation status (`OBS_STATUS`)

The labels are not in this file; they are the SDMX code list labels (they were in the earlier download).

| Code | Label | Rows per age group | With a value |
|---|---|---|---|
| `A` | Normal value | 634 | 630 (25–34), 632 (25–64) |
| `B` | Time series break | 345 | 344 |
| `O` | Missing value | 63 | 0 |
| `W` | Includes data from another category | 12 | 12 |

### Other SDMX codes

`_T` = total (e.g. all fields of education), `_Z` = not applicable. `UNIT_MULT = 0` (values are in
units, not thousands) and `DECIMALS = 1` (display precision; the stored values have more decimals).

## 6. Columns

Of the 50 columns, **5 vary**, **21 are constant** and **24 are empty**.

| Column | Meaning |
|---|---|
| `REF_AREA` | Country |
| `AGE` | Age group (section 5) |
| `TIME_PERIOD` | Year |
| `OBS_VALUE` | Value, % of women in the age group |
| `OBS_STATUS` | Status flag (section 5) |

The constant columns describe the extract as a whole: the SDMX structure (`STRUCTURE`, `STRUCTURE_ID`,
`ACTION`), sex (female), education level (tertiary), measure (population) and unit (% of the same sex and
age), annual frequency, and dimensions fixed at total or not applicable (field of education, income,
place of birth, age at migration, education status, labour force status, unemployment duration, work time
arrangement), plus `UNIT_MULT` and `DECIMALS`. `CONF_STATUS` is only filled in 6 rows: `C` (*Confidential
statistical information*), see section 7.

## 7. Missing values

There are two kinds of gap, and both have to be handled:

- **Missing cells.** `OBS_VALUE` is empty in 134 rows (6.4%). 126 are flagged `O` (*Missing value*), but
  **8 are not**: Australia 2022–2023 (both groups, status `A`) and France 2011–2012 (25–34 only, status
  `A`), both withheld as confidential (`CONF_STATUS = C`), and New Zealand 1997 (both groups, status `B`).
  Use `OBS_VALUE.isna()`, not the status, to find missing values.
- **Missing rows.** 172 country-age-year combinations are not in the file at all (86 per age group). They
  only show up after building the full country × age group × year grid.

Together: 306 gaps out of 2,280 cells. The two age groups miss the same country-years, except France
2011–2012 (25–34 confidential, 25–64 present). **1996 is almost empty**: only Canada, Costa Rica, Greece,
Latvia and the United States have rows. Countries with the most gaps: Chile (44 of 60 cells), New Zealand
(36) and Colombia (28). No gap can be recovered from the other age group: the 25–64 share is a
population-weighted average of the 25–34 and 35–64 shares, and neither the 35–64 share nor the
populations are in the file.

Charts: `reports/figures/03_oecd_female_education_cleaning/A_coverage_map.svg` (country × year, per age
group), `B_gaps_per_country.svg` and `C_status_per_year.svg`.

## 8. Variables most relevant to this project

| Concept | Variable(s) |
|---|---|
| Share of women of childbearing age with tertiary education | `OBS_VALUE` where `AGE = Y25T34` |
| Share of all adult women with tertiary education ("university education", D-001) | `OBS_VALUE` where `AGE = Y25T64` |
| Whether a value can be compared with earlier years | `OBS_STATUS` (`B` = series break) |

## 9. Caveats

- **Series breaks (`B`).** 31 countries have `B` values, almost all in 1997–2013, and there are almost
  none from 2014 on. This matches the switch of attainment data from ISCED 1997 to ISCED 2011 in 2014
  ([Eurostat glossary](https://ec.europa.eu/eurostat/statistics-explained/index.php?title=Glossary:International_standard_classification_of_education_(ISCED)):
  "data as from 2014 according to ISCED 2011"; [NCES](https://nces.ed.gov/programs/coe/indicator/cac/intl-ed-attainment):
  ISCED 1997 data may not be directly comparable with ISCED 2011 data). It is not the whole story:
  Korea's `B` values stop in 2011, and Finland 2016 and Denmark 2025 are flagged in both groups. The file
  does not say what each country's break is; check the EAG notes before comparing values across a break.
- **Japan.** From 2014 both groups are flagged `W` (*includes data from another category*). In the earlier
  download Japan never reported its two lower levels separately.
- **Finland 2020–2021.** The share falls 6.1 points among the 25–34 (52.9% → 46.8%) and 5.9 among the 25–64
  (56.0% → 50.1%) with status `A`. The cause is not verified; check it before analysing Finland's trend.
  Finland is also the country where the 25–34 share is most often below the 25–64 share (11 years).
- **Status and missing values do not match** (section 7): 8 empty values are not flagged `O`.
- **Shares, not counts.** The values are percentages of women in each country and age group; they say
  nothing about population size and cannot be summed across countries or age groups.
- **"Tertiary" is broader than university.** `ISCED11A_5T8` includes short-cycle tertiary (ISCED 5),
  not only bachelor's degrees and above.
- **Cohorts.** The 25–64 band mixes generations: a rising share can come from younger, more educated women
  replacing older ones. In Korea the gap between the two groups is the largest in the OECD (22.2 points in
  2025, about 31–32 in 2010–2016).

## 10. Clean table (`data/processed/oecd/`, in git)

`oecd_female_education_attainment_1996_2025.csv`, built by
`notebooks/oecd/old_notes/03_oecd_female_education_cleaning.ipynb` (decisions in D-022). One row per country-year:
38 countries × 30 years = 1,140 rows.

| Column | Content |
|---|---|
| `country_code`, `country` | ISO3 code and name (names from `wmp.countries`) |
| `year` | 1996–2025 |
| `tertiary_25_34`, `tertiary_25_64` | % of women aged 25–34 / 25–64 with tertiary education (ISCED 5–8) |
| `tertiary_25_34_status`, `tertiary_25_64_status` | see below |

| Status | Meaning |
|---|---|
| `normal` | published value, status `A` |
| `break` | published value, time series break (`B`) |
| `other_category` | published value that includes another category (`W`, Japan 2014–2025) |
| `missing` | row in the raw file, no value |
| `confidential` | row in the raw file, value withheld (`CONF_STATUS = C`: Australia 2022–2023, France 2011–2012 for 25–34) |
| `no_row` | combination not in the raw file |

Every value is the published OECD value, unchanged: no imputation, interpolation or rounding. The 25–34
column has 986 values and 154 gaps; the 25–64 column 988 values and 152 gaps.
