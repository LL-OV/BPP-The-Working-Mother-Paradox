# KLoWF dataset overview (waves 1–10)

Overview of the KLoWF (Korean Longitudinal Survey of Women and Families) public files used in this
project. The figures below were read from the `.sav` metadata and the English person codebook
(`data/raw/klowf/klowf_p_01-10_codebook_260612.xlsx`). A household codebook is also available
(`data/raw/klowf/klowf_h_01-10_codebook_260612.xlsx`) but has not been reviewed for this document yet.
KWDI ships them as `(codebook) klowf_p_01-10(260612).xlsx` and `(codebook) klowf_h_01-10(260612).xlsx`;
they were renamed to drop spaces and brackets.

## 1. What it is

- **Producer:** Korean Women's Development Institute (KWDI).
- **Download page:** <https://gsis.kwdi.re.kr/klowf/portal/eng/dataSet/rdssFileEngListPage.do>.
  You must register and accept the data-use terms. The codebook is downloaded there as well.
- **Design:** nationwide household panel that started in 2007 with 9,068 households and 9,997
  women aged 19–64. A refreshment sample (additional panel) was added in wave 6.
- **Unit of observation:** one woman per wave (person file) and one household per wave (household file).
- **Period:** 10 waves, 2007–2025. Waves 1 and 2 were one year apart; after that the survey runs every two years.

## 2. Files (`data/raw/klowf/`, not in git)

Unzip each download from KWDI into `data/raw/klowf/` and keep the folder names below. The paths
are also defined in `src/wmp/paths.py` (`PERSON_SAV`, `HOUSEHOLD_SAV`, `PERSON_CODEBOOK`, `HOUSEHOLD_CODEBOOK`).

| File | Level | Rows | Columns | Unique key |
|---|---|---|---|---|
| `klowf_01_10_p_E_spss/klowf_01_10_p_L_E.sav` (4.7 GB) | Woman × wave | 89,680 | 2,584 | `OPID` + `Pwave` |
| `klowf_01_10_h_E_spss/klowf_01_10_h_L_E.sav` (0.6 GB) | Household × wave | 76,891 | 1,064 | `H00HHIDww` + `Hwave` |

Both files are in long format (stacked waves). The person file contains 15,319 distinct women.
The `_L_` in the file names means longitudinal. A variable that was not asked in a given wave is empty in that wave's rows.

## 3. Waves

| Wave | Fieldwork (`PDAY`) | Women | Households |
|---|---|---|---|
| 1 | 2007-10 → 2008-02 | 9,997 | 9,068 |
| 2 | 2008-10 → 2009-06 | 8,666 | 7,750 |
| 3 | 2010-07 → 2011-05 | 8,376 | 7,331 |
| 4 | 2012-05 → 2013-03 | 7,975 | 6,928 |
| 5 | 2014-06 → 2015-04 | 7,745 | 6,716 |
| 6 | 2016-10 → 2017-06 | 10,065 | 8,584 |
| 7 | 2018-08 → 2019-04 | 9,602 | 8,111 |
| 8 | 2020-09 → 2021-05 | 9,175 | 7,672 |
| 9 | 2022-11 → 2023-05 | 9,055 | 7,437 |
| 10 | 2024-07 → 2025-04 | 9,024 | 7,294 |

`PGUBUN` (person file) and `HGUBUN` (household file) mark the panel each case belongs to: 1 = existing panel, 2 = additional panel added in wave 6.

## 4. Keys and linking

- **Woman:** `OPID` (original person ID, stable across waves). `Pwave` = wave (1–10).
- **Household:** the household ID changes by wave.
  - Person file: `HwwHHID` = household ID in wave `ww` (`H01HHID` … `H10HHID`).
  - Household file: `H00HHIDww` = the same ID; `Hwave` = wave.
- **Person → household join:** for a person row with `Pwave = w`, join on
  `H{w:02d}HHID == H00HHID{w:02d}` together with `Hwave == w`. This matches all 89,680 person rows.
- **Response flags:** `WAVE1` … `WAVE10` record whether the woman responded in each wave.
  `ROUNDF` = wave of first entry.

## 5. Naming convention and codes

Most variable names follow the pattern `<module><section><topic><number>`. For example,
`P15PG01` = person module, section 15, topic PG (pregnancy), question 01.

| Prefix | Meaning |
|---|---|
| `P01`–`P29` | Person questionnaire sections |
| `W01`–`W28` | Work questionnaire sections (person file) |
| `H01`–`H06` | Household questionnaire sections |
| `PP`, `HH`, `WW` (double letter) | Created/derived variable, e.g. `PP02ED01` |
| `JOB*`, `WC*` / `NC*` / `SC*` | Job-level variables (common / wage / non-wage / special-type worker) |
| `WM*`, `NM*`, `SM*`, `JOBMCH*` | Job-change intentions |
| `ECST01`–`ECST05` | Derived economic-activity status |
| `Pwei*`, `Hwei*` | Weights |

- **Missing codes:** `-9` = don't know / no response, `-8` = refused. These are the only negative
  codes used. Recode them to NaN before analysis. Structural "not applicable" values are empty.
- **Value labels** are stored in the `.sav` (`pyreadstat`: `meta.variable_value_labels`).
- **Codebook sheets:** `개방` = public (2,584 variables, which matches the person `.sav`) and `미개방` =
  restricted (2,705 variables; 121 extra ones that are not in the public file). Codebook columns:
  variable name, label, code, code label (in Korean and English), total frequency, and frequency by wave (`1차` … `10차` = waves 1 … 10).

## 6. Content by section

### Person file (2,584 variables)

| Section | Topic | Vars |
|---|---|---|
| ID / admin | IDs, wave flags, interview date, weights, `P99` completion | ~60 |
| P01–P04 | Childhood, schooling, first job, first marriage | 56 |
| P05 | Unmarried women | 64 |
| P06–P07, P11 | Job at first marriage, marriage and marital life, common-law marriage | 74 |
| P08 | Housework (time use, division with husband) | 44 |
| P09 | Husband's job | 37 |
| P10, P12–P14 | Temporarily absent husband, separated, divorced, widowed | 144 |
| **P15** | **Pregnancy, childbirth and family planning** | 119 |
| **P16–P17** | **Job change around 1st / 2nd childbirth** | 26 |
| **P18** | **Preschool children: childcare, costs, carers** | 404 |
| P19 | Primary/secondary school children: education, costs | 324 |
| P20–P25 | Adult children, own parents, parents-in-law, siblings | 180 |
| P26 | Disabled / long-term-patient family members | 23 |
| P27 | Family values | 63 |
| P28 | Health and leisure, life satisfaction | 118 |
| P29 | Retirement life, community safety | 37 |
| **W01, `JOB*`, `WC*`…** | **Current economic activity, main job (hours, pay, contract, benefits)** | ~210 |
| W02 | Job satisfaction | 14 |
| W03 | Education and training | 60 |
| W04 | Social insurance | 30 |
| W05, W28 | Work–family balance | 36 |
| W06 | Discrimination at work | 74 |
| **W07** | **Maternity protection (maternity/parental leave awareness and use)** | 23 |
| W09–W13 | Previous job, job search | 79 |
| W14 | Changes due to COVID-19 | 28 |

### Household file (1,064 variables)

| Section | Topic | Vars |
|---|---|---|
| A | Household members and family. A roster with up to ~15 member slots (relationship, sex, age, education, activity…) | 826 |
| B | Housing status | 27 |
| C | Household income: earned, transfers, social insurance, total (`HH03TI03`) | 63 |
| D | Household spending (`HH04LE17` = total living expenses) | 13 |
| E | Assets and debts | 38 |
| F | Changes in family life due to COVID-19 | 11 |
| Admin | IDs per wave, `Hwave`, `HDAY`, weights, `HH01HZ` = household size | ~85 |

## 7. Weights

| Var | Type |
|---|---|
| `PweiC` | Cross-sectional person weight (waves 1–10) |
| `PweiL` | Longitudinal person weight (waves 2–10) |
| `PweiCA` | Integrated cross-sectional weight, existing + additional panel (waves 6–10) |
| `Hwei`, `HweiA` | Household cross-sectional / integrated weight |

The codebook labels the `Pwei*` variables "household weight", but they are stored at person level.

## 8. Variables most relevant to this project

| Concept | Variable(s) | Waves |
|---|---|---|
| Ever given birth / number of children born | `P15PG01`, `P15PG02`, `PP15PG02` | asked at panel entry (wave 1, and wave 6 for the additional panel); few cases in other waves |
| Number of children (created) | `PP15CN`; living with her / apart: `PP15CN14`, `P15CN13` | 7–10 |
| Number of preschool children at home | `P18CN02` | 1–10 |
| Childcare arrangements (who cares for the child) | `PP18CA07A`… | some waves only |
| Employment status | `ECST02` (1-month basis), `ECST03`/`ECST04` (employed yes/no) | 1–10 |
| Weekly working hours (main job) | `JOBWH` | 1–10 |
| Monthly wage (main job) | `JOBSAL` | 1–10 |
| Regular / non-regular, full / part-time | `WCSEL01`, `WCSEL03` | wage workers |
| Workplace childbirth, maternity and parental leave, childcare support | `WCBE05*`, `WCBE07*`, `WCBE08*`, `WCBE14*`, `WCBE15*`, `WCBE21*` (suffix 1 = provided by employer, 2 = respondent benefits) | wage workers |
| Maternity-protection awareness/use | `W07MP*` | mostly waves 1–2 |
| Job change around childbirth | `P16WC*`, `P17WC*` | — |
| Education | `PP02ED01` (attainment), `PP99ED15` (years) | 1–10 |
| Marital status | `PP07ML02B` | 1–10 |
| Lives apart from husband (married women) / reason | `P10LA01`, `P10LA02` | 1–10 |
| Lives with spouse or not / reason (all women) | `P99LT01`, `P99LT10` | 1–2 |
| Husband's working hours | `P09WH*` | — |
| Household size | `HH01HZ` (household file) | 1–10 |
| Relationship of each member to the household head (to derive family type) | `HH01RHC*` (existing members), `HH01RHD*` (new members) (household file) | 1–10 |
| Housework time | `PP08HW*` | 7+ waves |
| Household income | `HH03TI03` (household file) | — |

`JOBWH` and `JOBSAL` are labelled "(1st–7th wave)", but the file has valid values in all 10 waves
(about 4,000–5,600 per wave). Check comparability across waves before pooling them.

There is no ready-made family-type variable. `H00TYPEww` is the household *panel* type (original
or split-off household), not the family type. Family type has to be derived from the household roster.

## 9. Caveats

- **Uneven coverage:** only 690 of the 2,584 person variables have responses in all 10 waves. 445 appear in a single wave, and 229 have no counted responses in the codebook. Before using a variable, check its per-wave frequency in the codebook.
- **Panel change in wave 6:** the jump in sample size is the additional panel. Use `PweiCA` for
  cross-sections that pool both panels, and `PGUBUN` to separate them.
- **Skip logic:** many sections only apply to subgroups (married, mothers of preschool children, wage
  workers…). An empty value usually means "not asked", not missing at random.
- **Size:** the person file is 4.7 GB. Read only the columns you need:
  `pyreadstat.read_sav(path, usecols=[...])`, or `metadataonly=True` to list the variables.
- **Licence:** the raw data and codebook are distributed under KWDI terms. Do not commit them, or any
  person-level data derived from them. `data/raw/klowf/`, `data/interim/` and `data/processed/klowf/`
  are git-ignored.
