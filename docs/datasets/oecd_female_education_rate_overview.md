# OECD female educational attainment dataset overview (1996–2025)

Overview of `data/raw/oecd/FEMALE-EDUCATION-RATE-OECD-1996-2025.csv`, the source of the "university
education" indicator of D-001. The figures below were read from the file itself; the step-by-step
profile, tables and charts are in `notebooks/03_oecd_female_education_cleaning.ipynb` (step 1).
Statements about the source are taken from the OECD and from the pages linked in each section.

## 1. What it is

- **Producer:** OECD, Directorate for Education and Skills (SDMX agency `OECD.EDU.IMEP`).
- **Publication:** *Education at a Glance* (EAG). The file's `QUESTIONNAIRE` column says
  `NEAC` = *LSO-NEAC regular data collection*.
- **Dataflow:** `DSD_EAG_LSO_EA@DF_LSO_NEAC_DISTR_EA` version 1.0, *Adults' educational attainment
  distribution, by age group and gender*.
- **Download page:** [OECD Data Explorer](https://data-explorer.oecd.org/vis?df[ds]=dsDisseminateFinalDMZ&df[id]=DSD_EAG_LSO_EA@DF_LSO_NEAC_DISTR_EA&df[ag]=OECD.EDU.IMEP&df[vs]=1.0).
  The full dataflow also has men, totals, other age groups and finer
  education levels; this file is a filtered extract (see section 2).
- **Indicator:** share of **women aged 25–64** whose highest completed level of education is a given
  ISCED 2011 level, as a percentage of all women of that age (`UNIT_MEASURE = PT_POP_SEX_AGE`,
  *Percentage of population in the same sex and age*). The three levels add up to 100% (section 9).
- **Unit of observation:** area × education level × year.
- **Period:** 1996–2025, annual.

## 2. File (`data/raw/oecd/`, in git)

| File | Level | Years | Rows | Columns | Areas | Unique key |
|---|---|---|---|---|---|---|
| `FEMALE-EDUCATION-RATE-OECD-1996-2025.csv` (1.8 MB) | Area × level × year | 1996–2025 | 3,252 | 50 | 39 | `REF_AREA` + `ATTAINMENT_LEV` + `TIME_PERIOD` |

- **Format:** SDMX-CSV with labels, long format (one row per observation). Every dimension comes twice:
  a code column (`REF_AREA`) followed by a label column (`Reference area`). UTF-8 (e.g. `Türkiye`).
- **Key:** no duplicated `REF_AREA` + `ATTAINMENT_LEV` + `TIME_PERIOD`.
- **Filters of the extract:** `SEX = F`, `AGE = Y25T64`, the three aggregated levels, the 38 member
  countries plus the OECD aggregate. The file was added to the repository on 2026-11-08 (commit
  `96f3da5`); the exact Data Explorer query and the download date were not recorded.

## 3. Coverage

- **Areas:** 39 = the 38 OECD member countries + `OECD` (the OECD aggregate, not a country).
- **Education levels:** 3 (section 5), 1,084 rows each.
- **Years:** 1996–2025 (30). The full grid would be 39 × 3 × 30 = 3,510 cells; 3,252 rows exist and
  3,008 have a value.

Focus countries of the project (cells out of 90 = 3 levels × 30 years):

| Area | Cells with a value | Gaps | Where |
|---|---|---|---|
| `KOR` Korea | 87 | 3 | 1996 (no row) |
| `SWE` Sweden | 87 | 3 | 1996 (no row) |
| `DNK` Denmark | 84 | 6 | 1996–1997 (no row) |
| `FIN` Finland | 72 | 18 | 1996–1999 and 2001–2002 (no row) |
| `NOR` Norway | 63 | 27 | 1996–2004 (no row) |
| `ISL` Iceland | 63 | 27 | missing value (`O`) 1997–2002; no row in 1996, 2024 and 2025 |

## 4. Keys and linking

- **Country:** `REF_AREA` (ISO 3166 alpha-3, e.g. `KOR`) and **year:** `TIME_PERIOD` (integer).
  The other OECD CSVs in `data/raw/oecd/` have the same `REF_AREA`, `TIME_PERIOD` and `OBS_VALUE`
  columns, so they can be joined on `REF_AREA` + `TIME_PERIOD` once each one has one row per
  country-year. Their column order differs, so select columns by name, never by position.
- **Education level:** `ATTAINMENT_LEV`. Pivot it to columns (one per level) before joining, otherwise a
  join repeats every country-year three times.
- **`OECD` aggregate:** drop it or keep it apart before joining country-level tables.

## 5. Codes

### Education levels (`ATTAINMENT_LEV`, ISCED 2011)

| Code | Label in the file | ISCED 2011 levels included |
|---|---|---|
| `ISCED11A_0T2` | Below upper secondary education | 0 early childhood, 1 primary, 2 lower secondary |
| `ISCED11A_3_4` | Upper secondary or post-secondary non-tertiary education | 3 upper secondary, 4 post-secondary non-tertiary |
| `ISCED11A_5T8` | Tertiary education | 5 short-cycle tertiary, 6 bachelor's, 7 master's, 8 doctoral (or equivalent) |

The `A` in `ISCED11A` stands for *attainment* (completed level), as opposed to programmes.
Level definitions: [UNESCO, ISCED 2011](https://uis.unesco.org/sites/default/files/documents/international-standard-classification-of-education-isced-2011-en.pdf).

### Observation status (`OBS_STATUS`)

| Code | Label | Rows | With a value |
|---|---|---|---|
| `A` | Normal value | 2,003 | 1,997 |
| `B` | Time series break | 1,035 | 999 |
| `O` | Missing value | 202 | 0 |
| `W` | Includes data from another category | 12 | 12 |

### Other SDMX codes

`_T` = total (e.g. all fields of education), `_Z` = not applicable. `UNIT_MULT = 0` (values are in
units, not thousands) and `DECIMALS = 1` (display precision; the stored values have more decimals).

## 6. Columns

Of the 50 columns, **8 vary**, **40 are constant** and **2 are empty**.

| Column (code / label) | Meaning |
|---|---|
| `REF_AREA` / `Reference area` | Country (or `OECD`) |
| `ATTAINMENT_LEV` / `Educational attainment level` | Education level (section 5) |
| `TIME_PERIOD` | Year |
| `OBS_VALUE` | Value, % of women aged 25–64 |
| `OBS_STATUS` / `Observation status` | Status flag (section 5) |

The constant columns describe the extract as a whole: the SDMX structure (`STRUCTURE`, `STRUCTURE_ID`,
`STRUCTURE_NAME`, `ACTION`), sex (female), age (25–64), measure (population) and unit (% of the same sex
and age), annual frequency, and dimensions fixed at total or not applicable (field of education,
income, place of birth, age at migration, education status, labour force status, unemployment duration,
work time arrangement). The label columns `Time period` and `Observation value` are empty.
`CONF_STATUS` / `Confidentiality status` is only filled in 6 rows: `C` (*Confidential statistical
information*), the Australian rows of 2022–2023 (section 7).

## 7. Missing values

There are two kinds of gap, and both have to be handled:

- **Missing cells.** `OBS_VALUE` is empty in 244 rows (7.5%). 202 are flagged `O` (*Missing value*), but
  **42 are not**: Japan (34, status `B`, the two non-tertiary levels, 1997–2013), Australia (6, status `A`,
  all three levels, 2022–2023: withheld as confidential, `CONF_STATUS = C`) and New Zealand (2, status `B`, 1997). Use `OBS_VALUE.isna()`, not the
  status, to find missing values.
- **Missing rows.** 258 area-level-year combinations are not in the file at all (86 per level). They
  only show up after building the full area × level × year grid.

Together: 502 gaps out of 3,510 cells. **1996 is almost empty**: only 6 areas have rows (Canada, Costa
Rica, Greece, Latvia, the United States and the OECD aggregate). Areas with the most gaps: Chile (66 of
90 cells), Japan (60), Colombia (42) and New Zealand (37).

Charts: `reports/figures/03_oecd_female_education_cleaning/A_coverage_map.svg` (area × year, per level)
and `B_gaps_per_area.svg`.

## 8. Variables most relevant to this project

| Concept | Variable(s) |
|---|---|
| Share of women 25–64 with tertiary education ("university education", D-001) | `OBS_VALUE` where `ATTAINMENT_LEV = ISCED11A_5T8` |
| Share with upper secondary / below upper secondary | `OBS_VALUE` where `ATTAINMENT_LEV = ISCED11A_3_4` / `ISCED11A_0T2` |
| Whether a value can be compared with earlier years | `OBS_STATUS` (`B` = series break) |

## 9. Caveats

- **Series breaks (`B`).** 31 areas have `B` values, almost all in 1997–2013, and there are almost none
  from 2014 on. This matches the switch of attainment data from ISCED 1997 to ISCED 2011 in 2014
  ([Eurostat glossary](https://ec.europa.eu/eurostat/statistics-explained/index.php?title=Glossary:International_standard_classification_of_education_(ISCED)):
  "data as from 2014 according to ISCED 2011"; [NCES](https://nces.ed.gov/programs/coe/indicator/cac/intl-ed-attainment):
  ISCED 1997 data may not be directly comparable with ISCED 2011 data). It is not the whole story:
  Korea's `B` values stop in 2011, Denmark has `B` in 1998–2007 and 2025, and Finland in 2016. The file
  does not say what each country's break is; check the EAG notes before comparing values across a break.
- **Japan.** The two non-tertiary levels are never reported separately. The only upper secondary value
  (2025) plus tertiary adds up to exactly 100.000000, so it also includes the level below; working out
  *below upper secondary* as 100 − the other two would give 0%. From 2014 the tertiary values are flagged
  `W` (*includes data from another category*). The tertiary series itself is complete from 1997.
- **Finland 2020–2021.** The tertiary share falls 5.9 points (56.0% → 50.1%) with status `A`. The cause is
  not verified; check it before analysing Finland's trend.
- **Status and missing values do not match** (section 7): 42 empty values are not flagged `O`.
- **Shares, not counts.** The values are percentages of women 25–64 in each country; they say nothing
  about population size and cannot be summed across countries.
- **"Tertiary" is broader than university.** `ISCED11A_5T8` includes short-cycle tertiary (ISCED 5),
  not only bachelor's degrees and above.
- **Levels add up to 100%.** In the 987 country-years with all three levels, the sum is between 99.998
  and 100.49 (mean 100.01).
- **Age band 25–64** mixes cohorts: a rising share can come from younger, more educated women replacing
  older ones, not from women studying more later in life.

## 10. Clean table (`data/processed/oecd/`, in git)

`oecd_female_education_attainment_1996_2025.csv`, built by
`notebooks/03_oecd_female_education_cleaning.ipynb` (decisions in D-017). One row per country-year:
38 countries × 30 years = 1,140 rows, OECD aggregate removed.

| Column | Content |
|---|---|
| `country`, `country_name` | ISO3 code and name |
| `year` | 1996–2025 |
| `below_upper_secondary`, `upper_secondary`, `tertiary` | % of women aged 25–64 (ISCED 0–2, 3–4, 5–8) |
| `below_upper_secondary_status`, `upper_secondary_status`, `tertiary_status` | see below |

| Status | Meaning |
|---|---|
| `normal` | published value, status `A` |
| `break` | published value, time series break (`B`) |
| `other_category` | published value that includes another level (`W`, and Japan 2025 upper secondary) |
| `missing` | row in the raw file, no value |
| `confidential` | row in the raw file, value withheld (`CONF_STATUS = C`, Australia 2022–2023) |
| `no_row` | combination not in the raw file |

Every value is the published OECD value, unchanged: no imputation, interpolation or rounding. The
tertiary column has 988 values and 152 gaps.
