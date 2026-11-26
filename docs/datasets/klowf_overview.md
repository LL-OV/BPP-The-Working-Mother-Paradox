# KLoWF dataset overview (waves 1–10)

Overview of the KLoWF (Korean Longitudinal Survey of Women and Families) public files used in this
project. The figures below were read from the data files themselves and from the English person and
household codebooks (`data/raw/klowf/klowf_p_01-10_codebook_260612.xlsx`,
`data/raw/klowf/klowf_h_01-10_codebook_260612.xlsx`).
KWDI ships them as `(codebook) klowf_p_01-10(260612).xlsx` and `(codebook) klowf_h_01-10(260612).xlsx`;
they were renamed to drop spaces and brackets. The birth-history and job-history files (section 7)
come without a codebook; their description comes from the variable and value labels stored in the files.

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
are also defined in `src/wmp/paths.py` (`PERSON_SAV`, `HOUSEHOLD_SAV`, `PERSON_CODEBOOK`,
`HOUSEHOLD_CODEBOOK`, `BIRTH_HISTORY_SAV`, `JOB_HISTORY_DTA`).

| File | Level | Waves | Rows | Columns | Women | Unique key |
|---|---|---|---|---|---|---|
| `klowf_01_10_p_E_spss/klowf_01_10_p_L_E.sav` (4.7 GB) | Woman × wave | 1–10 | 89,680 | 2,584 | 15,319 | `OPID` + `Pwave` |
| `klowf_01_10_h_E_spss/klowf_01_10_h_L_E.sav` (0.6 GB) | Household × wave | 1–10 | 76,891 | 1,064 | — | `H00HHIDww` + `Hwave` |
| `KLOWF_birth_history_01-08(220419)_eng_SPSS/KLOWF_birth_history_01-08(220419)_EN.sav` (2 MB) | Birth (one row per child) | 1–8 | 24,066 | 44 | 10,905 | `OPID` + `BTNUM` (= `OPIDBN`) |
| `KLoWF_08_job history(220422)_eng_STATA/KLoWF_08_job history(220422)_eng_STATA.dta` (86 MB) | Job × wave | 1–8 | 45,322 | 236 | 9,657 | `OPID` + `JOBWAVE` + `JOBSEQ` |

The person and household files are in long format (stacked waves). The `_L_` in their file names
means longitudinal. A variable that was not asked in a given wave is empty in that wave's rows.
The two history files are older releases (April 2022) and stop at wave 8 (2020–21); the folder
names are kept as they come out of the KWDI zips, spaces and brackets included.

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
- **Woman → her slot in the household roster:** the roster stores each member's original PID in
  `O01ID01C1`…`C15` (existing members) and `O01ID07D1`…`D5` (new members). Every woman is found by
  her `OPID` in one of those slots of her own household row (≥ 99.98% in every wave), so the
  variables of that slot (e.g. `H01AGC*`, `H01JH01C*`) can be attached to her. The variables on
  members who left or died (`H01MO*`, `H01PA*`) use letters instead: `A`…`I`, `A0` = existing
  members 1…10 (codebook label "Existing household member 1…10"; counts match `H01LT02C`). Members
  11–15 have no such variables.
- **What happened to a member since the last wave:** `H01LT02C*` = 1 lives in the household,
  2 temporarily lives apart (reason `H01LA02C*`: work, study, medical treatment…), 3 moved out
  (reason `H01MO03*`: marriage, divorce, economic independence, other), 4 died (date `H01PA01*`).
  A woman who answered wave `w` but not `w+1` can be looked up in the roster of `w+1` this way
  (see `notebooks/klowf/02_klowf_attrition.ipynb`).
- **Household follow-up:** the household file only contains households that were surveyed in that
  wave. A row of wave `w+1` carries the household's earlier IDs (`H00HHID{w}`), so the household of a
  woman seen in wave `w` can be looked up in wave `w+1`; if it is not there, the whole household was
  not surveyed. A household that split carries the same earlier ID in two or more rows of wave `w+1`
  (4 to 63 such IDs per transition): look her up in all of them, as `wmp.klowf.roster_status`
  does (D-014). `H00ANww` (1 = Success, 2 = Non-success) records the household's response history.
- **Response flags:** `WAVE1` … `WAVE10` record whether the woman responded in each wave.
  `ROUNDF` = wave in which she entered the sample. It is not always her first interview: in 12% of
  the person rows her first row in the file is a later wave (e.g. women listed in a wave-1
  household who were first interviewed in wave 2). Use her first row for the first interview.
- **History files → person file:** every `OPID` in the birth-history and job-history files is
  in the person file (100%). Join on `OPID`; for the job history, `JOBWAVE` corresponds to `Pwave`.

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

Counts by variable-name prefix (`H01`/`HH01`/`O01`/`E01` = A, `H02` = B, …; `H00` and the unprefixed ones = Admin).

| Section | Topic | Vars |
|---|---|---|
| A | Household members and family: a roster with 15 slots for existing members (suffix `C1`…`C15`) and 5 for new members (`D1`…`D5`); also `HH01HZ` = household size | 854 |
| B | Housing status: tenure, housing type, value/rent, moved since the last survey (`H02HS15`) and reason for moving (`H02HS15B`, waves 7–10) | 35 |
| C | Household income: earned, financial, property, social insurance (incl. maternity-leave pay `H03SI03H` and parental-leave benefit `H03SI03R`), public/private transfers, total (`HH03TI03`) | 72 |
| D | Household spending (incl. children's public/private education `H04LE03`/`H04LE04`; `HH04LE17` = total living expenses), savings | 14 |
| E | Assets and debts | 40 |
| F | Changes in family life due to COVID-19 | 11 |
| Admin | IDs per wave, `H00TYPEww` (original / split-off household), `H00ANww` (surveyed or not), `HGUBUN`, `H00INYY` (year of entry), `H00CI01` (region, 17 cities/provinces), `Hwave`, `HDAY`, weights | 38 |

Roster variables, one per slot (`…C1`…`C15` / `…D1`…`D5`):

| Block | Variables |
|---|---|
| Identity | original PID `O01ID01C*` / `O01ID07D*`, PID and member number in each wave (`H01IDwwC*`, `H01MNwwC*`), wave of first entry (`E01ID01C*`) |
| Demographics | relationship to head (`H01RHC*`, created `HH01RHC*`), sex (`H01SXC*`), age (`H01AGC*`), year/month of birth (`H01BT02C*`, `H01BT03C*`) |
| Education and work | highest school and completion (`H01ED01C*`, `H01ED02C*`), has a job (`H01JH01C*`), type of job (`H01CJC*`) |
| Living arrangements | marital status (`H01ML01C*`), lives in the household or not (`H01LT02C*`), reason for temporarily living apart (`H01LA02C*`); new members: when and why they moved in (`H01JF01D*`–`H01JF03D*`) |
| Members who left (letters `A`…`I`, `A0` = members 1…10) | year/month and reason for moving out (`H01MO01*`–`H01MO03*`: marriage, divorce, economic independence, other), year/month of death (`H01PA01*`, `H01PA02*`) |
| Other | long-term patients and who cares for them (`H01LP*`), members from abroad (`H01FO*`) |

Only 135 of the 826 variables labelled "A. Household Members and Family" have values in all 10 waves; check the per-wave counts in the codebook.

## 7. History files (waves 1–8)

Both files were released by KWDI in April 2022 and cover waves 1–8 only. They have no codebook:
variable and value labels are stored in the files (`meta.column_labels`, `meta.variable_value_labels`).
Recode `-9` / `-8` to NaN as in the main files.

### Birth history (`BIRTH_HISTORY_SAV`)

One row per child ever born, for the 10,905 women with at least one birth (1–9 births each,
median 2). Read with `pyreadstat.read_sav`; labels are in English.

| Block | Variables |
|---|---|
| Survey info | `OPID`, `ENTERW` (wave of first entry), `PwaveB_1`…`_8` (new/existing response by wave), `FIRST` / `LAST` (first / last birth) |
| Birth | `BTNUM` (birth order), `BTY` / `BTM` (year / month, 1958–2021), `BTSEX`; `WBOD` = where the birth was recorded: 1–8 = retrospective record at her first interview, in that wave; `w1`…`w4` (e.g. 21, 84) = new birth reported in wave `w`, so after her previous interview. `wmp.klowf.history_birth_dates` uses it to put the births dated on the 15th on the right side of an interview (D-025) |
| After the birth | breastfeeding `LACTA`, child's and mother's health `HTHBABY` / `HTHMOM` (wave 6+), postnatal depression `HTHDEP` (wave 7+) — few cases (≤ 1,243) |
| Mother | birth year/month `MOMBTY` / `MOMBTM`, death `MOMDTY` / `MOMDTM`, first marriage `MLY` / `MLM` |
| **Job around the birth** | `WSTAT` job changed in the year before/after the birth (1 = yes, 2 = no); if not, `WCONS` (kept the same job / stayed jobless); if yes, `WCHNG` (got a new job / quit); start of new job `WNY` / `WNM`; quit date `WSY` / `WSM`; **`WSR` main reason for quitting** (15 codes, e.g. "to devote myself to childcare", "no one to take care of the child"); job held: occupation `WCJ`, wage/non-wage `WRJ`, regular/non-regular `WES`, contract length `WET`; `WORKW` = wave the job information comes from |

**The job block is asked only for the first and second births:** all 4,116 births of order 3 or
more (`BTNUM` ≥ 3) have it empty, with no −9/−8 codes either, so nothing is known about her job
around a third or later birth (1,347 of the 1,606 births since 1990 without an answer; D-027).
`WSTAT` is answered for 19,689 births of all years (10,779 first and 8,910 second births), and for
11,005 of the 12,611 births since 1990 (87%); −9/−8 codes are not counted as answers. 1,036
births are followed by quitting a job (903 since 1990), and 1,034 of them have a quit reason in `WSR`. `WES` and `WET` are asked only of wage
workers (`WRJ` = 1).

`wmp.klowf.childbirth_job_change()` gives one row per birth since 1990 with her job in the year
around it: whether she had a job before (she kept it or quit it; a new job after the birth does
not say), whether she quit, the reason in four groups, whether the job was a wage job and a
non-regular one (as the panel's `non_regular`), the birth order, year and five-year period, and
her age at the birth (D-026, correction of 2026-11-25).

The birth history stops at wave 8. For births after it, `wmp.klowf.reported_birth_dates()` dates
each live birth reported in a wave by the end of that pregnancy (`P15PG10*`/`P15PG11*` for
pregnancies 1–3, `P15CB01DA`/`P15CB02DA` and `P15CB01EA`/`P15CB02EA` for 4–5). In waves 2–8 all
1,243 dated reports fall in the same month as a birth of the same woman in the history.
`P15CB01A`–`E` (child 1–5 birth dates) are almost all lifetime answers at a first interview (waves 1
and 6) and are not used. `dated_births()` joins the history and the reports of waves 9–10 (47 more
births), each put on the right side of the interviews around it (`align_to_record`: `WBOD` for the
history, the wave of the report for waves 9–10; 2 of the 47 move), and `next_wave_births()` gives
one row per woman and wave with the births between two interviews for model B (D-027): a birth
within 9 months of the interview comes from a pregnancy under way at it, and one after 9 months is
`birth_next`.

### Job history (`JOB_HISTORY_DTA`)

One row per job and wave (45,322 rows, 9,657 women): every job held at the survey, or held at the
previous survey or started since and quit before this one. Each woman-wave has exactly one main job
(`JOBMAIN = 1`). The number of women per wave (4,285 in wave 1 … 5,853 in wave 8) is close to the
number of employed women in the person file. Read with `pyreadstat.read_dta`. **The value labels
are in Korean** (despite `_eng_` in the name); the variable labels are in English.

| Block | Variables |
|---|---|
| IDs | `OPID`, `JOBID` (person + job number), `JOBWAVE`, `JOBSEQ`, `JOBNUM` (= wave × 100 + sequence), household / person IDs per wave (`H100HHID`…, `P100ID01`…), `WAVE1`…`WAVE8`, `GUBUN` |
| Job status | `JOBCENS` / `JOBCLASS` (previous-wave job kept or quit; new job since the last survey kept or quit; by job type), `JOBTYPE` (wage / own business / unpaid family worker / special-type), `JOBOX` (has a job at the survey), `ECST01`–`ECST05` |
| Dates | start `JOBSTARTY` / `JOBSTARTM`, end `JOBENDY` / `JOBENDM` |
| Job | industry `JOB_IND*`, occupation `JOB_OCC*`, weekly hours `JOBWH`, monthly pay `JOBSAL`, workplace location and commuting `JOBLO` / `JOBST`, social insurance `JOBSI*`, job search and reason for taking the job (`JOBSEARCH*`, `JOBREASON`) |
| Wage workers | regular/non-regular `WCSEL01`, full/part-time `WCSEL03`, contract (`WCT*`), company type and size `WCKD` / `WCEMP`, union `WCUNI*`, **benefits `WCBE*`** (maternity leave `WCBE05*`, parental leave `WCBE07*`, father's parental leave `WCBE08*`, childbirth subsidy, childcare cost support, workplace childcare, shorter hours for childcare…; suffix 1 = provided, 2 = received, 3 = days used) |
| Non-wage / special-type | `NC*`, `NF*`, `SC*` |
| Intentions | keep or change the job (`JOBMCH*` waves 6–8; `WM*`, `NM*`, `SM*` waves 1–5) |
| **Reasons for quitting** | waves 1–5, one question per kind of job (a quit job answers at most one): wage jobs `WRED01` (employer's demand / own will) and `WRED02` (21 reasons, incl. pregnancy or childbirth, no one to look after the children, children's education, housework), special-type jobs `SRED01` (employer's decision / contract not renewed / own will) and `SRED02` (the 21 codes of `WRED02`), own business `NRED01`, unpaid family work `NRED02`; `wmp.klowf.quit_reasons` groups them all; waves 6–8: `JOBRED` (workplace / personal / work–family reconciliation), with details in `JOBRED01`, `JOBRED02` and `JOBRED03` (no childcare, marriage, pregnancy or childbirth, childcare, children's education…); severance and unemployment benefit (`WROUT*`, `JOBROUT*`) |

## 8. Weights

| Var | Type |
|---|---|
| `PweiC` | Cross-sectional person weight (waves 1–10) |
| `PweiL` | Longitudinal person weight (waves 2–10) |
| `PweiCA` | Integrated cross-sectional weight, existing + additional panel (waves 6–10) |
| `Hwei`, `HweiA` | Household cross-sectional / integrated weight |

The codebook labels the `Pwei*` variables "household weight", but they are stored at person level.

**The cross-sectional weights are not comparable between waves 2–3 and 4–5:** weighted series
step there while the unweighted ones stay flat. See the D-013 note for the rule and
`notebooks/klowf/04_klowf_panel.ipynb` (section 4.2) for the evidence.

## 9. Variables most relevant to this project

| Concept | Variable(s) | Waves |
|---|---|---|
| Pregnancy since the last survey / live births / result of each pregnancy | `P15PG01`, `PP15PG02`, `P15PG05A`–`E` (1 birth, 2 stillbirth, 3 miscarriage, 4 abortion, 5 still pregnant) | 1–10, all women. Follow-up waves: **pregnancy** since the last survey, not "has given birth"; first interview: lifetime births. Use `wmp.klowf.reported_births` (D-025) |
| Number of children (created) | `PP15CN`; living with her / apart: `PP15CN14`, `P15CN13` | 7–10 |
| Number of preschool children living with her | `P18CN02`; preschool child 1: relationship `P18RCA` (1 her own child, 2 grandchild, labelled "paternal grandmother", 3 relative or other), child's parents in the household `P18LT05A` (1 yes, 2 no; asked when the child is not hers) | 1–10 (`P18RCA`, `P18LT05A`: 2–10). The children who **live with her**, not only her own: in waves 2–10, child 1 is her own child in 7,905 of the 8,671 rows with `P18CN02` ≥ 1, a grandchild in 652 and a relative or other child in 113. Waves 1–9: filled only when a preschool child lives with her (empty = none); wave 10: everyone (0 = none). `P18CN02` ≥ 1 means "a preschool child lives with her" in every wave. The childcare-service questions (`P18CC01A`…) are not asked when the child's parents live in the household (`P18LT05A` = 1, 687 rows); for a child that is not hers they are answered only when its parents live elsewhere (59 rows) |
| Childcare arrangements (who cares for the child) | `PP18CA07A`… | some waves only |
| Employment status | `ECST02` (1-month basis), `ECST03`/`ECST04` (employed yes/no) | 1–10 |
| Type of job | `JOBTYPE` (wage worker / own business / unpaid family worker / special-type worker) | 1–10, employed women |
| Weekly working hours (main job) | `JOBWH` | 1–10 |
| Monthly pay (main job), in 10,000 KRW | `JOBSAL` | 1–10, employed women (0 for unpaid family workers) |
| Regular / non-regular, full / part-time | `WCSEL01`, `WCSEL03` | 1–10, wage workers (`JOBTYPE` = 1) |
| Workplace maternity leave, parental leave, father's parental leave, childcare support | `WCBE05*` (출산휴가), `WCBE07*` (육아휴직, labelled "maternity leave" in English), `WCBE08*`, `WCBE14*`, `WCBE15*`, `WCBE21*` (suffix 1 = provided by employer, 2 = respondent benefits) | wage workers |
| Maternity-protection awareness/use | `W07MP*` | mostly waves 1–2 |
| Job change around childbirth | `P16WC*`, `P17WC*` | — |
| Education | `PP02ED01` (attainment), `PP99ED15` (years) | 1–10 |
| Marital status | `PP07ML02B` | 1–10 |
| Lives apart from husband (married women) / reason | `P10LA01`, `P10LA02` | 1–10 |
| Lives with spouse or not / reason (all women) | `P99LT01`, `P99LT10` | 1–2 |
| Husband has a job | `P09JH01` | 1–10, married women |
| Husband's working hours, days and monthly income | `P09WH07` (hours **per day**, despite its label "average working hours"), `P09WD` (days a week), `P09IN02` (10,000 KRW, like `JOBSAL`) | 3–10, married women whose husband has a job. Waves 1–2 ask weekly hours and pay by type of job instead (`P09WH01K`, `PP09WH01L`, `P09WH01N`; `PP09IN02F`, `P09IN02L`, `P09IN02N`), not comparable at 52 hours (D-026) |
| Household size | `HH01HZ` (household file) | 1–10 |
| Relationship of each member to the household head (to derive family type) | `HH01RHC*` (existing members), `HH01RHD*` (new members) (household file) | 1–10 |
| Weekday housework minutes, her own and her husband's | `PP08HW17F`, `PP08HW17FF` (created; care work `PP08HW18*` from wave 4) | 1–10. Her own: women who have ever been married in waves 1–6, all women from wave 7; husband's: married women |
| Her parents and her husband's: alive, live with her, distance | `P22AP`, `P22LT03`, `P22HF06`; `P23AP`, `P23LT04`, `P23HF07` | 1–10; distance 3–10 (asked if they do not live with her). `P22AP` codes 2 and 3 are both "only father alive" in English (3 is only the mother) |
| Work-family conflict ("my working hours are too long and disrupt my family life") | `W05WF05` | 1–10, employed women |
| Fertility intention / reason for not planning a child | `P15FP01`, `P15FP05` | 2–10 married women aged 49 or less (wave 2: all women); wave 1 asked with an undocumented filter, not used (D-026) |
| "Having children is necessary" | `P27FV05` | 2–10 |
| Services used by preschool child 1 / public or private | `P18CC01A`–`P18CC09A` (up to 9 answers), `P18NP01A` (kindergarten), `P18NP02A` (daycare centre) | 1–10, women living with a preschool child; for a child that is not hers, only when its parents live elsewhere (see `P18CN02` above) |
| Household income | `HH03TI03` (household file) | 1–10 |
| Maternity-leave pay / parental-leave benefit received by the household | `H03SI03H`, `H03SI03R` (육아휴직급여, labelled "maternity leave allowances" in English) (household file) | 3 / 4 waves |
| Region | `H00CI01` (household file, 17 cities/provinces) | 1–10 |
| Moved since the last survey / reason | `H02HS15`, `H02HS15B` (household file) | 9 / 7–10 |
| Full birth history: date, order, sex of each child | `BTY`, `BTM`, `BTNUM`, `BTSEX` (birth history) | 1–8 |
| Job change around each birth and reason for quitting | `WSTAT`, `WCONS`, `WCHNG`, `WSY`, **`WSR`** (birth history) | 1–8 |
| Job held at the birth | `WCJ`, `WRJ`, `WES`, `WET` (birth history) | 1–8 |
| Start and end date of every job | `JOBSTARTY`/`M`, `JOBENDY`/`M` (job history) | 1–8 |
| Reason for quitting a job (incl. pregnancy, childbirth, childcare) | `WRED01`, `WRED02`, `SRED02`, `NRED01`, `NRED02` (waves 1–5, by kind of job); `JOBRED`, `JOBRED01`–`03` (waves 6–8) (job history) | 1–8 |

`JOBWH` and `JOBSAL` are labelled "(1st–7th wave)", but the file has valid values in all 10 waves
(about 4,000–5,600 per wave). `JOBWH` was checked against the OECD series for Korea (usual weekly
hours of employed women aged 25–54, main job): the weighted means differ from it by 2.2 hours at
most and by less than 1 hour in 7 of the 10 waves, so it is used in all 10 waves
(`notebooks/klowf/04_klowf_panel.ipynb`, section 4.1).
`JOBSAL` has no unit in the codebook. Checked against the legal minimum wage, it is in 10,000 KRW:
read that way, the median full-time wage is 1.24–1.59 times the minimum wage in every wave, while
in units of 1,000 KRW 99.9–100% of full-time wage workers would earn less than it
(`notebooks/klowf/04_klowf_panel.ipynb`, section 4.3). The husband's pay, `P09IN02`, passes the
same test: in 10,000 KRW the median husband with a wage job earns 2.10–3.15 times the minimum
wage per hour, while in 1,000 KRW 98.74–99.82% would earn less than it
(`notebooks/klowf/03_klowf_mechanisms.ipynb`, section 4).

There is no ready-made family-type variable. `H00TYPEww` is the household *panel* type (original
or split-off household), not the family type. Family type has to be derived from the household roster.

## 10. Clean woman × wave panel

`wmp.klowf.build_panel()` combines the person file, the household file and the birth history
into one row per woman and wave (89,680 rows, 32 columns). `notebooks/klowf/04_klowf_panel.ipynb`
builds it, checks it and saves it as `data/processed/klowf/klowf_panel.parquet` (`KLOWF_PANEL`,
about 2.7 MB, git-ignored: it is person-level data). The job history is not used yet.

| Column | Definition |
|---|---|
| `OPID`, `Pwave`, `interview_date` | Keys and interview date (`PDAY`, format `YYYY-MM-DD`) |
| `age`, `panel`, `education`, `region` | `P99AG`; `PGUBUN` (exists from wave 6; earlier rows are all the existing panel); `PP02ED01`; `H00CI01` |
| `children` | Children ever born by the interview. Waves 1–8: birth history (births dated on or before the interview). Waves 9–10: previous count + live births reported since then (`births_reported`, D-025); in the first interview these questions give lifetime births |
| `pregnancy_reported`, `births_reported` | `P15PG01` (pregnant since the last survey; lifetime births at a first interview) and the live births reported in the wave (`reported_births`: 0 for a pregnancy not ended in a birth) |
| `pregnant` | Pregnant at the interview: a pregnancy reported since the last survey is still going on (`P15PG05A`–`E` = 5). Unknown (NaN) at every first interview; misses many pregnancies (`pregnant_at_interview`, notebook 04 section 3.2) |
| `children_pp15cn` | `PP15CN` as is (waves 7–10); differs from the birth history in 13–16% of rows and is not used for `children` |
| `employment_status`, `employed` | `ECST02` (employed / unemployed / inactive), `ECST03` (employed yes/no) |
| `weekly_hours` | `JOBWH`, employed women only (`ECST03` = 1) |
| `job_type`, `monthly_earnings_krw` | Employed women only: `JOBTYPE` (codes 3 and 4, unpaid family work, merged); `JOBSAL` × 10,000, in nominal won (0 for unpaid family workers) |
| `non_regular`, `part_time` | Wage workers only: `WCSEL01`, the regular / non-regular split (비정규직), which is not a temporary contract (93.2% of part-time jobs are non-regular); `WCSEL03` |
| `employer_parental_leave`, `employer_childcare_cost`, `employer_childcare_facility` | Wage workers only: the employer offers it (`WCBE071`, `WCBE141`, `WCBE151`; "does not know" is missing). `WCBE141` was not asked in wave 2 |
| `marital_status`, `spousal_arrangement`, `spouse_apart_reason` | `PP07ML02B`; lives with spouse / lives apart from spouse (`P10LA01`) / separated / no spouse; `P10LA02` |
| `family_type` | Household seen from its head (`HH01RHC*`, `HH01RHD*`): one person, couple only, couple with children, single parent, extended family, other |
| `household_size`, `household_coresident` | `HH01HZ` (members living there or temporarily apart); members living there now |
| `weight_cross`, `weight_cross_pooled`, `weight_long` | `PweiC`, `PweiCA`, `PweiL`; `wmp.klowf.cross_section_weight` picks the cross-sectional weight by wave (D-013) |

Value labels to know: `PP02ED01` = 2 is labelled "Preschool" in English but 초졸 (primary school
graduate) in Korean; the panel uses "primary school". `JOBTYPE` codes 3 and 4 (unpaid family
work) swap "18 hours a week or more" and "less than 18 hours" between the English and Korean
labels, so the panel merges them. `WCBE071` is 육아휴직 (parental leave), although its English label
says "maternity leave". `HH01HZ` counts the members who live in the
household **or temporarily live apart** (status 1 or 2 in `H01LT02C*`/`H01LT02D*`), not only those
living there.

### The mechanisms table

`wmp.klowf.build_mechanisms()` builds a second table with the same rows and key as the panel
(89,680 rows, 18 columns): the variables of the hypothesis map (D-026) that are not about the
woman's own job. `notebooks/klowf/03_klowf_mechanisms.ipynb` builds it, checks who was asked
each question and saves it as `data/processed/klowf/klowf_mechanisms.parquet`
(`KLOWF_MECHANISMS`, about 0.6 MB, git-ignored like the panel). Join it to the panel on `OPID` and
`Pwave` (one to one).

| Column | Definition |
|---|---|
| `husband_employed` | Married women: her husband has a job (`P09JH01`) |
| `husband_weekly_hours`, `husband_monthly_earnings_krw` | Waves 3–10, husbands with a job: `P09WH07` (hours per day) × `P09WD` (days a week); `P09IN02` × 10,000, nominal won |
| `wife_earnings_share` | Her pay over the couple's, `JOBSAL / (JOBSAL + P09IN02)`: married employed women, both amounts above 0 (waves 3–10) |
| `wife_housework_min`, `husband_housework_min` | Weekday minutes of housework (`PP08HW17F`, `PP08HW17FF`); hers is not asked of never-married women in waves 1–6 |
| `grandparents_coresident`, `grandparents_near` | Her parents or her husband's live with her (waves 1–10); live with her or within 30 minutes by car (waves 3–10). A side with no parent alive counts as no |
| `work_family_conflict` | Employed women: `W05WF05`, strongly agree … strongly disagree |
| `fertility_intention`, `no_plan_reason` | Waves 2–10: `P15FP01` (yes / no / does not know), `P15FP05` (asked after "no") |
| `values_children_necessary` | Waves 2–10: `P27FV05`, strongly agree … strongly disagree |
| `preschool_care`, `preschool_uses_daycare` | Preschool child 1, from all 9 answers: kindergarten or daycare / other services only (private institutes, private lessons, other) / none; yes/no compares the first with the last |
| `preschool_public_kindergarten`, `preschool_public_daycare` | The kindergarten (`P18NP01A`) or the daycare centre (`P18NP02A`) she uses is public |
| (all four `preschool_*`) | Missing when preschool child 1 is not hers (`P18RCA` 2 or 3: 59 rows in waves 2–10); wave 1 does not ask the relationship, so its children are taken as hers |

### The dated births table

`wmp.klowf.build_births()` gives one row per dated birth (24,051 rows): the 24,004 births of the
birth history (waves 1–8) and the 47 live births reported in waves 9–10 with the end date of the
pregnancy (`dated_births`). Columns: `OPID`, `birth_date` (the 15th of the birth month, except 23
births in the month of an interview, moved to its right side by `align_to_record`) and
`month_known` (19 births have no month). It needs the person file, so
`notebooks/klowf/06_klowf_fertility_models.ipynb` saves it once as
`data/processed/klowf/klowf_births.parquet` (`KLOWF_BIRTHS`, about 0.1 MB, git-ignored like the
panel) and the models read that file.

### The sample of the birth models

`wmp.klowf.model_frame(panel, mechanisms, births)` gives one row per woman and wave w = 1–9
after which she answers again, with the outcome of D-027 (`birth_next`), the variables at w and
the longitudinal weight of her next interview (`weight_next`). It adds the model variables:
`work_status` (not employed, or employed under 35 / 35–40 / 41–52 / over 52 hours a week, D-026),
`education_level` (three levels, D-027), `parity` (0 / 1 / 2 or more children), `period` (waves
1–3, 4–6, 7–9), `husband_long_hours` (over 52 hours a week; no job counts as no, from wave 3) and
`husband_does_housework`. Each sample rule of model B is a True/False column, and
`wmp.klowf.sample_flow` applies them in order (`B_SAMPLE`) and counts the rows, women and births
left and dropped at each step:

| Step | Rows | Births |
|---|---|---|
| All transitions (w = 1–9, she answers again) | 74,361 | 683 |
| Next interview at w + 1 | 71,777 | 520 |
| Married, living with her husband at w | 52,305 | 420 |
| Aged 25–49 at w | 26,765 | 413 |
| Not pregnant at w | 26,196 | 397 |
| Positive longitudinal weight at w + 1 (D-027) | 26,028 | 386 |
| Work status known (employed women with hours) | 25,967 | 383 |
| Intention known (waves 2–9) | 25,951 | 383 |
| Controls known | 25,937 | 383 |

The models fit with `wmp.regression` (`fit_linear`, `fit_logit`, `marginal_effects`): probability
weights and standard errors clustered by woman, as Stata's `[pweight], vce(cluster)`. The fits
refuse missing or zero weights, so a weighted model and its unweighted check use the same rows,
and they refuse a model under the power rule of D-027 (10 events per parameter).

### Why the panel file is not shared

The panel, the mechanisms table and the births table are not in git and must not be sent to
anyone, even inside the team or in a private repository:

- **Licence.** It has one row per woman and wave with her interview date, age, region, marital
  status, children and household composition. That is person-level data derived from KLoWF, and
  the KWDI terms do not allow redistributing it (D-005).
- **It cannot be taken back.** A committed file stays in the git history and in every clone,
  even after it is deleted.
- **It is not needed.** Everyone who works with KLoWF already downloads the raw files from KWDI,
  and the same code rebuilds exactly the same panel in a few minutes.

What is shared instead: the code (`wmp.klowf.build_panel`, `wmp.klowf.build_mechanisms`), the
notebooks, and the aggregate outputs in `reports/tables/03_klowf_mechanisms/`,
`reports/tables/04_klowf_panel/` and the matching `reports/figures/` folders. To use the results
per wave, these tables are enough; nothing needs to be run.

### How to rebuild it

1. Register at the KWDI download page (section 1), accept the data-use terms and download the
   person file, the household file and the birth history (the job history is not needed yet).
2. Unzip them into `data/raw/klowf/`, keeping the folder names of the zips (section 2).
3. Install the environment from the repository root (`README.md` → Setup):
   `py -m pip install -r requirements.txt` and `py -m pip install -e .`
4. Run `notebooks/klowf/04_klowf_panel.ipynb` from top to bottom (about 3–6 minutes, mostly reading the
   4.7 GB person file). Its checks stop it if anything differs, and it writes
   `data/processed/klowf/klowf_panel.parquet`. Run `notebooks/klowf/03_klowf_mechanisms.ipynb`
   the same way for `klowf_mechanisms.parquet` (about 2–5 minutes: it reads the person file
   once, for the table and its checks). The first run of
   `notebooks/klowf/06_klowf_fertility_models.ipynb` writes `klowf_births.parquet` (it reads the
   person file once more).
5. Load them in any notebook:

   ```python
   import pandas as pd
   from wmp.paths import KLOWF_MECHANISMS, KLOWF_PANEL

   panel = pd.read_parquet(KLOWF_PANEL)
   mechanisms = pd.read_parquet(KLOWF_MECHANISMS)
   data = panel.merge(mechanisms, on=["OPID", "Pwave"], validate="one_to_one")
   ```

## 11. Caveats

- **Few births in the late waves.** Between waves 8 and 10 the panel sees very few births: young
  married women leave the panel, and fewer of those who stay report a pregnancy (14.1–21.3% of
  women aged 25–39 living with a spouse in waves 3–8, 4.2% in wave 10). Analyses of births report
  how many each wave contributes (`notebooks/klowf/04_klowf_panel.ipynb`, section 3.1).
- **Pregnancy at the interview is under-reported.** Of the births dated less than 9 months after a
  follow-up interview (waves 1–7), only 38% were flagged as "still in pregnancy" (`P15PG05*` = 5)
  at it, and half of the flagged women report a birth at the next interview. Analyses of births
  must also use the birth dates to tell who was already pregnant (`notebooks/klowf/04_klowf_panel.ipynb`,
  section 3.2).
- **Uneven coverage:** only 690 of the 2,584 person variables have responses in all 10 waves. 445 appear in a single wave, and 229 have no counted responses in the codebook. Before using a variable, check its per-wave frequency in the codebook.
- **Panel change in wave 6:** the jump in sample size is the additional panel. Use `PweiCA` for
  cross-sections that pool both panels, and `PGUBUN` to separate them.
- **Skip logic:** many sections only apply to subgroups (married, women living with preschool children, wage
  workers…). An empty value usually means "not asked", not missing at random.
- **History files stop at wave 8.** Births and job spells after 2021 are only in the main files
  (e.g. `PP15CN`, `ECST03`), and the 2022 release may differ slightly from the 2026 release of the
  main files. Check counts before combining them.
- **Korean value labels in the job history.** Translate the codes you use (the same questions have
  English labels in the person codebook, e.g. `WCSEL01`, `WCBE051`).
- **Size:** the person file is 4.7 GB. Read only the columns you need:
  `pyreadstat.read_sav(path, usecols=[...])`, or `metadataonly=True` to list the variables.
- **Licence:** the raw data and codebook are distributed under KWDI terms. Do not commit them, or any
  person-level data derived from them. `data/raw/klowf/`, `data/interim/` and `data/processed/klowf/`
  are git-ignored.

## 12. Glossary

Plain-language meaning of the terms used in the KLoWF notebooks.

| Term | Meaning |
|---|---|
| Wave | One round of the survey. KLoWF interviews the same women about every two years; wave 1 is 2007–08 and wave 10 is 2024–25. |
| Panel | A survey that follows the same people over time, instead of asking new people each time. |
| Balanced / unbalanced panel | Balanced: only the women who answer every wave. Unbalanced: everyone, with however many waves they answered (the choice of this project, D-013). |
| Attrition | Women leaving the survey between waves. If those who leave differ from those who stay, results can be biased (attrition bias). |
| Weight (cross-sectional / longitudinal) | How many women in Korea each answer stands for, so that the sample looks like the population. Cross-sectional weights are for one wave at a time; longitudinal weights are for following the same women over several waves. |
| Transition | One step from a wave to the next for one woman (e.g. wave 3 → wave 4): what changed, or whether she left. |
| Standardised mean difference (SMD) | The difference between two groups divided by how spread out the values are. Above 0.1 (in absolute value) is usually read as a meaningful difference. Unlike a p-value, it does not grow with the sample size. |
| Children ever born vs fertility rate | Children ever born counts all the children a woman has had so far. The total fertility rate (TFR, used by the OECD) is the number a woman would have over her life at the birth rates of one year. They are not the same thing. |
| Fertility intention | Whether a woman says she plans to have a(nother) child (`P15FP01`). |
| Skip logic | The rules that decide who is asked a question (e.g. only married women, only those who work). An empty answer then usually means "not asked", not "did not answer". |
| Fixed effects (wave) | A separate starting level for each wave in a model, so that changes that affect everyone in a wave (or a change in the questionnaire or the weights) do not drive the result. |
| Linear probability model | A regression whose outcome is yes/no (e.g. a birth before the next wave); each coefficient is a change in the probability, in percentage points. |
| Confidence interval | The range of values compatible with the data (95%: the method captures the true value 95 times in 100). A wide interval means the data cannot tell. |
| Clustered standard error | An uncertainty measure that accounts for the same woman appearing in several waves, so her answers are not counted as independent. |
