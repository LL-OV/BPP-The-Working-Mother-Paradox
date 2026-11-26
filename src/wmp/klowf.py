"""Loading and panel helpers for the KLoWF files.

Every loader reads only the requested columns (the person file is 4.7 GB) and turns the KLoWF
missing codes (-9 = don't know / no response, -8 = refused) into NaN. See
`docs/datasets/klowf_overview.md` for the files, keys and codes.
"""

import numpy as np
import pandas as pd
import pyreadstat

from wmp.paths import BIRTH_HISTORY_SAV, HOUSEHOLD_SAV, JOB_HISTORY_DTA, PERSON_SAV

WAVES = list(range(1, 11))
MISSING_CODES = [-9, -8]

# Household roster: original PID of existing members (slots C1..C15) and the status of each
# member in the current wave (1 lives here, 2 temporarily apart, 3 moved out, 4 died).
ROSTER_SLOTS = list(range(1, 16))
LIVES_HERE, TEMPORARILY_APART = 1, 2
LIVING_STATUS = {LIVES_HERE: "lives in the household", TEMPORARILY_APART: "temporarily apart",
                 3: "moved out", 4: "died"}
# Reason for moving out is stored per member with letters: A..I = members 1..9, A0 = member 10
MOVED_OUT_SUFFIX = {i: s for i, s in enumerate([*"ABCDEFGHI", "A0"], start=1)}


def _read(reader, path, columns):
    """Read `columns` from a KLoWF file and mask the missing codes."""
    data, _ = reader(path, usecols=columns)
    return data.mask(data.isin(MISSING_CODES))


def load_person(columns):
    """Person file (woman x wave), with `OPID` and `Pwave` as integers."""
    person = _read(pyreadstat.read_sav, PERSON_SAV, columns)
    key = [c for c in ("OPID", "Pwave") if c in person]
    person[key] = person[key].astype(int)
    return person


def load_household(columns):
    """Household file (household x wave), with `Hwave` as an integer."""
    household = _read(pyreadstat.read_sav, HOUSEHOLD_SAV, columns)
    if "Hwave" in household:
        household["Hwave"] = household["Hwave"].astype(int)
    return household


def load_birth_history(columns):
    """Birth history (one row per child, waves 1-8)."""
    return _read(pyreadstat.read_sav, BIRTH_HISTORY_SAV, columns)


def load_job_history(columns):
    """Job history (job x wave, waves 1-8). Its value labels are in Korean."""
    return _read(pyreadstat.read_dta, JOB_HISTORY_DTA, columns)


# Reason for quitting a job (job history), grouped into families that mean the same in all waves;
# the codes were read from the Korean value labels. A quit job answers one question at most:
# in waves 1-5 the one of its kind of job, in waves 6-8 `JOBRED`. A code not listed is "other".
_WAGE_QUIT_CODES = {"family and children": [6, 7, 8, 9, 16, 19], "health or age": [11, 18],
                    "workplace": [1, 2, 3, 4, 5, 12, 13, 14, 20]}
QUIT_REASON_CODES = {
    "WRED02": _WAGE_QUIT_CODES,   # wage workers
    "SRED02": _WAGE_QUIT_CODES,   # special-type workers: the same 21 codes
    # own business: 4 housework and childcare; 5 health, 6 old age; 1 no profit, 3 rent,
    # 11 trouble managing staff
    "NRED01": {"family and children": [4], "health or age": [5, 6], "workplace": [1, 3, 11]},
    # unpaid family worker: 4 housework and childcare, 9 family conflict; 3 health, 5 old age;
    # 1 no income
    "NRED02": {"family and children": [4, 9], "health or age": [3, 5], "workplace": [1]},
    # waves 6-8: 1 workplace, 2 personal, 3 work-family reconciliation and family conflict;
    # JOBRED02 details "personal" (it is answered exactly when JOBRED = 2), so it comes after
    "JOBRED": {"workplace": [1], "family and children": [3]},
    "JOBRED02": {"health or age": [5, 6]},
}
_QUIT_CENS = [2, 4]   # JOBCENS: the job (held at the last wave or started since) was quit
QUIT_REASON_COLUMNS = ["JOBCENS", *QUIT_REASON_CODES]


def quit_reasons(jobs):
    """Reason family of each quit job (`QUIT_REASON_CODES`): "family and children",
    "health or age", "workplace", "other" or "reason not given"; NaN if the job was not quit.
    Needs `QUIT_REASON_COLUMNS`.
    """
    out = pd.Series("reason not given", index=jobs.index, dtype="str")
    for column, families in QUIT_REASON_CODES.items():
        code = jobs[column]
        out[code.notna()] = "other"
        for family, codes in families.items():
            out[code.isin(codes)] = family
    return out.where(jobs["JOBCENS"].isin(_QUIT_CENS))


def birth_dates(births):
    """Add `birth_date` and `month_known` to the birth history.

    The day of birth is not recorded, so every birth is dated on the 15th of its month. When the
    month is unknown (`BTM` missing) the birth is dated mid-year (15 July). Births without a year
    are dropped. For the birth history use `history_birth_dates`, which also puts the births in
    the month of an interview on the right side of it.
    """
    b = births.dropna(subset=["BTY"]).copy()
    b["month_known"] = b["BTM"].between(1, 12)
    month = b["BTM"].where(b["month_known"], 7).astype(int)
    b["birth_date"] = pd.to_datetime(pd.DataFrame({"year": b["BTY"].astype(int),
                                                   "month": month, "day": 15}))
    return b


# WBOD (birth history): the wave whose interview recorded each birth. 1-8 = a retrospective record
# at her first interview, in that wave; 21-84 = a new birth reported at wave WBOD // 10, that is,
# after her previous interview. For new births it matches the wave of her own report (`P15PG*`)
# in 1,263 of 1,263 cases, and for retrospective ones her first interview in 22,761 of 22,761.


def align_to_record(dated, person, wave, retrospective):
    """Dated births (`birth_dates`) put on the right side of the interviews that bound them.

    A birth recorded at the interview of wave `wave` happened on or before that interview and,
    unless it is `retrospective` (part of her life story at her first interview), after her
    previous interview. Dated on the 15th of its month, a birth in the same month as one of these
    interviews can fall on the wrong side of it: such a birth (with a known month) is moved to the
    edge of its window, the day of the interview that recorded it or the day after the previous
    one. A birth whose month itself is outside the window is left as dated: there the date and
    the record disagree, which the 15th does not explain.

    `person` needs `OPID`, `Pwave` and `interview_date` (`interview_dates`); `wave` and
    `retrospective` have the index of `dated`.
    """
    interviews = (person[["OPID", "Pwave", "interview_date"]]
                  .set_index(["OPID", "Pwave"]).sort_index())
    interviews["previous"] = interviews.groupby(level="OPID")["interview_date"].shift()
    record = pd.MultiIndex.from_arrays([dated["OPID"].astype(int), wave.astype(int)])
    window = interviews.reindex(record).set_axis(dated.index)
    end, start = window["interview_date"], window["previous"].mask(retrospective)
    date = dated["birth_date"]
    month = date.dt.to_period("M")
    late = dated["month_known"] & (date > end) & (month == end.dt.to_period("M"))
    early = dated["month_known"] & (date <= start) & (month == start.dt.to_period("M"))
    out = dated.copy()
    out.loc[late, "birth_date"] = end[late]
    out.loc[early, "birth_date"] = start[early] + pd.Timedelta(days=1)
    return out


def history_birth_dates(births, person):
    """`birth_dates` of the birth history, put on the right side of the interviews with `WBOD`
    (`align_to_record`): 21 of the 24,004 dated births move, by 14 days at most, and 23 whose
    month is outside their window stay as dated.

    `births` needs `OPID`, `BTY`, `BTM` and `WBOD`; `person` needs `OPID`, `Pwave` and
    `interview_date` (`interview_dates`).
    """
    dated = birth_dates(births)
    retrospective = dated["WBOD"] <= LAST_HISTORY_WAVE   # a wave, not a `w1`...`w4` code
    wave = dated["WBOD"].where(retrospective, dated["WBOD"] // 10)
    return align_to_record(dated, person, wave, retrospective)


def presence_matrix(person):
    """Woman x wave table: True if the woman has a row (answered) in that wave."""
    return (person.assign(_present=True)
                  .pivot_table(index="OPID", columns="Pwave", values="_present", aggfunc="any")
                  .reindex(columns=WAVES).fillna(False).astype(bool))


def transitions(presence):
    """One row per woman and wave w = 1..9 she answered, saying what happens next.

    `exit` is True when she does not answer wave w+1. An exit is `permanent` when she never
    answers again and temporary otherwise; `waves_absent` counts the waves missed before she
    comes back (NaN for permanent exits). Wave 10 is censored and not included.
    """
    rows = []
    for w in WAVES[:-1]:
        here = presence.index[presence[w]]
        later = presence.loc[here, w + 1:]
        exit_ = ~later[w + 1]
        comes_back = later.any(axis=1) & exit_
        first_back = later.idxmax(axis=1).where(comes_back)
        rows.append(pd.DataFrame({
            "OPID": here, "Pwave": w, "exit": exit_.to_numpy(),
            "permanent": (exit_ & ~comes_back).to_numpy(),
            "waves_absent": (first_back - w - 1).to_numpy(),
        }))
    return pd.concat(rows, ignore_index=True)


def roster_status(transit, person, household):
    """Classify each transition w -> w+1 with the household roster of wave w+1.

    Adds `household_found` (her wave-w household was surveyed in w+1), `in_roster` (her OPID is
    in one of the existing-member slots), `status` (H01LT02C code) and `reason` (H01LA02C code if
    temporarily apart, H01MO03* code if she moved out; members 11-15 have no H01MO03 variable).

    A household that split between w and w+1 has several wave-(w+1) rows with the same wave-w
    ID. She is looked up in all of them, and the one used is, in this order: one that lists her as
    a member (lives there or temporarily apart), one that lists her at all, the first in the file.
    """
    out = []
    for w, group in transit.groupby("Pwave"):
        ids = person.loc[person["Pwave"] == w, ["OPID", f"H{w:02d}HHID"]]
        group = group.merge(ids, on="OPID", how="left").rename(columns={f"H{w:02d}HHID": "hhid"})
        nxt = (household[household["Hwave"] == w + 1]
               .dropna(subset=[f"H00HHID{w:02d}"])
               .rename(columns={f"H00HHID{w:02d}": "hhid"})
               .assign(file_order=lambda h: np.arange(len(h))))
        # One row per transition and candidate household (all-NaN roster if there is none)
        cand = (group[["OPID", "hhid"]].assign(row=np.arange(len(group)))
                .merge(nxt, on="hhid", how="left"))
        pids = cand[_roster_columns("O01ID01", new_members=False)].to_numpy()
        match = pids == cand["OPID"].to_numpy()[:, None]
        in_roster = match.any(axis=1)
        slot = np.where(in_roster, match.argmax(axis=1) + 1, 0)
        status, reason = [], []
        for row, s in zip(cand.to_dict("records"), slot):
            st = row[f"H01LT02C{s}"] if s else np.nan
            if st == 2:
                rs = row[f"H01LA02C{s}"]
            elif st == 3 and s in MOVED_OUT_SUFFIX:
                rs = row[f"H01MO03{MOVED_OUT_SUFFIX[s]}"]
            else:
                rs = np.nan
            status.append(st)
            reason.append(rs)
        rank = np.select([np.isin(status, MEMBER_STATUS), in_roster], [0, 1], default=2)
        best = (cand[["row", "file_order"]]
                .assign(in_roster=in_roster, slot=slot, status=status, reason=reason, rank=rank)
                .sort_values(["row", "rank", "file_order"])
                .drop_duplicates("row"))
        out.append(group.assign(household_found=best["file_order"].notna().to_numpy(),
                                in_roster=best["in_roster"].to_numpy(),
                                slot=best["slot"].to_numpy(),
                                status=best["status"].to_numpy(),
                                reason=best["reason"].to_numpy()))
    return pd.concat(out, ignore_index=True).drop(columns="hhid")


def roster_columns():
    """Household columns needed by `roster_status`."""
    return (["Hwave", *[f"H00HHID{w:02d}" for w in WAVES]]
            + _roster_columns("O01ID01", new_members=False)
            + _roster_columns("H01LT02", new_members=False)
            + _roster_columns("H01LA02", new_members=False)
            + [f"H01MO03{s}" for s in MOVED_OUT_SUFFIX.values()])


# --- Woman x wave panel -------------------------------------------------------------------------

NEW_MEMBER_SLOTS = list(range(1, 6))
# Created relationship to the household head (HH01RHC* / HH01RHD*; 5 = the head)
CHILD, SPOUSE = 6, 7
OTHER_KIN = [1, 2, 3, 4, 8, 9, 10, 11, 12, 13, 14, 15, 997]   # 998 = non-relative cohabitant
# A household member lives there or temporarily lives apart: this is the definition behind
# HH01HZ (it matches the roster count in 100% of households but 3).
MEMBER_STATUS = [LIVES_HERE, TEMPORARILY_APART]
PANEL_TYPE = {1: "existing", 2: "additional"}   # PGUBUN
FAMILY_TYPES = ["one person", "couple only", "couple with children", "single parent",
                "extended family", "other"]

MARITAL_STATUS = {1: "never married", 2: "married", 3: "separated", 4: "divorced", 5: "widowed"}
EMPLOYMENT_STATUS = {1: "employed", 2: "unemployed", 3: "inactive"}
# JOBTYPE (employed women only). Codes 3 and 4 are both unpaid work in a family business; their
# English and Korean labels disagree on which one is 18 hours a week or more, so they are merged.
JOB_TYPE = {1: "wage worker", 2: "self-employed or employer", 3: "unpaid family worker",
            4: "unpaid family worker", 5: "special-type worker"}
# Asked of wage workers only (JOBTYPE = 1). Benefits: does the employer provide it (1 yes, 2 no,
# 3 does not know -> missing). WCBE071 is 육아휴직 (parental leave), although its English label
# says "maternity leave"; WCBE141 was not asked in wave 2.
EMPLOYER_BENEFITS = {"employer_parental_leave": "WCBE071", "employer_childcare_cost": "WCBE141",
                     "employer_childcare_facility": "WCBE151"}
JOBSAL_UNIT_KRW = 10_000   # JOBSAL and P09IN02 are in 10,000 KRW (notebooks 04 §4.3 and 03 §4)
# Hourly minimum wage (KRW) by calendar year, Minimum Wage Commission of Korea
# (https://www.minimumwage.go.kr/minWage/policy/decisionMain.do); the test of the pay unit
MINIMUM_WAGE_KRW = {2007: 3480, 2008: 3770, 2009: 4000, 2010: 4110, 2011: 4320, 2012: 4580,
                    2013: 4860, 2014: 5210, 2015: 5580, 2016: 6030, 2017: 6470, 2018: 7530,
                    2019: 8350, 2020: 8590, 2021: 8720, 2022: 9160, 2023: 9620, 2024: 9860,
                    2025: 10030}
# Code 2 is labelled "Preschool" in English but 초졸 (primary school graduate) in Korean
EDUCATION = {1: "no schooling", 2: "primary school", 3: "middle school", 4: "high school",
             5: "2-3 year college", 6: "university", 7: "graduate school"}
SPOUSE_APART_REASON = {1: "husband's job", 2: "own job", 3: "children's education",
                       4: "caring for family", 5: "study", 6: "financial difficulties",
                       7: "health", 8: "military service", 9: "other"}
LIVES_WITH_SPOUSE = "lives with spouse"
SPOUSAL_ARRANGEMENTS = [LIVES_WITH_SPOUSE, "lives apart from spouse", "separated", "no spouse"]
REGION = {1: "Seoul", 2: "Busan", 3: "Daegu", 4: "Incheon", 5: "Gwangju", 6: "Daejeon",
          7: "Ulsan", 8: "Gyeonggi", 9: "Gangwon", 10: "Chungbuk", 11: "Chungnam", 12: "Jeonbuk",
          13: "Jeonnam", 14: "Gyeongbuk", 15: "Gyeongnam", 16: "Jeju", 17: "Sejong"}
LAST_HISTORY_WAVE = 8   # the birth history stops at wave 8
# Result of each pregnancy reported since the last survey (pregnancies 1-5): 1 = childbirth,
# 2 = stillbirth, 3 = miscarriage, 4 = abortion, 5 = still pregnant at the interview
PREGNANCY_RESULTS = [f"P15PG05{s}" for s in "ABCDE"]
LIVE_BIRTH = 1
STILL_PREGNANT = 5
REPORTED_BIRTH_COLUMNS = ["P15PG01", "PP15PG02", *PREGNANCY_RESULTS]   # read by reported_births

PANEL_PERSON_COLUMNS = (["OPID", "Pwave", "PDAY", "P99AG", "PGUBUN", "PP02ED01", "PP07ML02B",
                         "P10LA01", "P10LA02", "ECST02", "ECST03", "JOBWH",
                         "JOBTYPE", "JOBSAL", "WCSEL01", "WCSEL03", *EMPLOYER_BENEFITS.values(),
                         *REPORTED_BIRTH_COLUMNS, "PP15CN",
                         "PweiC", "PweiCA", "PweiL"]
                        + [f"H{w:02d}HHID" for w in WAVES])


def _roster_columns(prefix, new_members=True):
    """Names of a roster variable for the existing member slots (C1..C15) and, unless
    `new_members` is False, the new member slots (D1..D5)."""
    return ([f"{prefix}C{i}" for i in ROSTER_SLOTS]
            + ([f"{prefix}D{i}" for i in NEW_MEMBER_SLOTS] if new_members else []))


def panel_household_columns():
    """Household columns needed by `build_panel`."""
    return (["Hwave", "HH01HZ", "H00CI01", *[f"H00HHID{w:02d}" for w in WAVES]]
            + _roster_columns("HH01RH") + _roster_columns("H01LT02"))


def attach_household(person, household, columns):
    """Add household `columns` to each person row (person `HwwHHID` == household `H00HHIDww`, same wave).

    Raises `pandas.errors.MergeError` if a household ID appears twice in a wave, so that a
    duplicated household can never copy a person row.
    """
    parts = []
    for w, rows in person.groupby("Pwave"):
        h = (household.loc[household["Hwave"] == w, [f"H00HHID{w:02d}", *columns]]
                      .set_index(f"H00HHID{w:02d}"))
        parts.append(rows.join(h, on=f"H{w:02d}HHID", validate="many_to_one"))
    return pd.concat(parts).sort_index()


def family_type(household):
    """Family type of each household row, from the members' relationship to the household head.

    Members are those who live in the household or temporarily live apart (`MEMBER_STATUS`).
    Non-relative cohabitants (code 998) are ignored. Priority: one person; extended family (any
    relative other than the head, spouse and children, e.g. parents, grandchildren, in-laws,
    siblings); couple with children; couple only; single parent (head with children, no spouse);
    other (head with non-relatives only, or no head recorded).
    """
    status = household[_roster_columns("H01LT02")].to_numpy()
    relation = household[_roster_columns("HH01RH")].to_numpy()
    member = np.isin(status, MEMBER_STATUS)

    def has(codes):
        return (member & np.isin(relation, codes)).any(axis=1)

    spouse, child = has([SPOUSE]), has([CHILD])
    kind = np.select(
        [member.sum(axis=1) == 1, has(OTHER_KIN), spouse & child, spouse, child],
        FAMILY_TYPES[:-1], default=FAMILY_TYPES[-1])
    return pd.Series(pd.Categorical(kind, categories=FAMILY_TYPES), index=household.index)


def coresident_size(household):
    """Number of members who live in the household now (without those temporarily apart)."""
    return pd.Series((household[_roster_columns("H01LT02")].to_numpy() == LIVES_HERE).sum(axis=1),
                     index=household.index)


def first_interview_wave(person):
    """Wave of each woman's first interview, for every row: her first row in the person file, not
    `ROUNDF` (the wave she entered the sample, which often precedes it)."""
    return person.groupby("OPID")["Pwave"].transform("min")


def pregnant_at_interview(person):
    """Whether the woman is pregnant at the interview: one of the pregnancies she reports since
    the last survey has the result "still in pregnancy" (`P15PG05A`-`E` = 5).

    Known only at follow-up interviews, where `P15PG01` = 2 (no pregnancy since the last survey)
    gives False and every `P15PG01` = 1 has at least one result. At her first interview the
    pregnancy questions cover her whole life and the results are almost never asked (59 of the
    15,319 first interviews have one), so the value is NaN: all of wave 1, the entry of the
    additional panel in wave 6 and 2,612 women who start in other waves.

    It misses many pregnancies (`notebooks/klowf/04_klowf_panel.ipynb`, section 3.2): of the
    births dated less than 9 months after a follow-up interview in waves 1-7, 38% were flagged
    at it, and 51.5% of the flagged women report a birth at their next interview.
    """
    follow_up = person["Pwave"] > first_interview_wave(person)
    known = follow_up & person["P15PG01"].isin([1, 2])
    still = (person[PREGNANCY_RESULTS] == STILL_PREGNANT).any(axis=1)
    return still.astype("boolean").where(known)


def reported_births(person):
    """Live births a woman reports in each wave (since the last survey; lifetime at her first
    interview).

    `P15PG01` does not mean "has given birth": in the follow-up waves it asks whether she has
    been **pregnant** since the last survey. `PP15PG02` counts the live births among those
    pregnancies and is empty (0 in wave 10) when none ended in a birth: still pregnant,
    miscarriage, abortion or stillbirth (`P15PG05A`-`E`). Rules:

    - `P15PG01` = 2 (no pregnancy): 0;
    - `P15PG01` = 1 and `PP15PG02` > 0: `PP15PG02`;
    - `P15PG01` = 1, `PP15PG02` empty or 0 and a pregnancy result recorded: the number of
      results that are a live birth (usually 0);
    - otherwise NaN (unknown): `P15PG01` missing, or a birth reported with no count and no
      result, which only happens at a first interview (10 women in wave 8).

    Where both are recorded, `PP15PG02` equals the number of live-birth results in 99.8% of
    the reports (1,266 of 1,268).
    """
    no_pregnancy = person["P15PG01"] == 2
    pregnancy = person["P15PG01"] == 1
    count = person["PP15PG02"]
    results = person[PREGNANCY_RESULTS]
    live = (results == LIVE_BIRTH).sum(axis=1)
    births = np.select(
        [no_pregnancy, pregnancy & (count > 0), pregnancy & results.notna().any(axis=1)],
        [0.0, count, live], default=np.nan)
    return pd.Series(births, index=person.index)


def children_ever_born(person, births):
    """Number of children each woman has given birth to by her interview, per wave.

    Waves 1-8: births in the birth history dated on or before the interview date (`person` needs an
    `interview_date` column, see `interview_dates`; `births` needs `WBOD`, and
    `history_birth_dates` says how births are dated).
    A woman with no row in the birth history has 0 children unless she reported a live birth in
    waves 1-8 (`reported_births` > 0; the history should then have it, so her count is NaN), and
    women with an undated birth get NaN in waves 1-8.
    Waves 9-10 (after the birth history): the count of her previous wave plus the live births
    she reports since then (`reported_births`). In waves 2-8, among the 998 women who report a
    live birth since the previous wave, the birth-history count increases by exactly that number
    in 97.8% of the cases (by at least one in 98.2%); among those who report none, it stays the
    same in 99.8%. In her first interview (`first_interview_wave`) the same questions give her
    lifetime births.
    Returns `OPID`, `Pwave`, `children`, `children_source`, `births_reported` (the
    `reported_births` of the wave) and `children_pp15cn` (`PP15CN` as is; it differs from the
    birth-history count in 13-16% of the rows and is not used for `children`).
    """
    dated = history_birth_dates(births, person)
    in_history = set(births["OPID"])
    undated = set(births.loc[births["BTY"].isna(), "OPID"])
    reported = reported_births(person)
    in_history_waves = person["Pwave"] <= LAST_HISTORY_WAVE
    reported_live_birth = set(person.loc[in_history_waves & (reported > 0), "OPID"])

    early = person.loc[in_history_waves, ["OPID", "Pwave", "interview_date"]]
    pairs = early.merge(dated[["OPID", "birth_date"]], on="OPID", how="inner")
    born = pairs["birth_date"] <= pairs["interview_date"]
    count = born.groupby([pairs["OPID"], pairs["Pwave"]]).sum().rename("history_count")
    early = early.join(count, on=["OPID", "Pwave"])
    no_history = ~early["OPID"].isin(in_history)
    early.loc[no_history, "history_count"] = 0
    no_births_known = no_history & early["OPID"].isin(reported_live_birth)
    early.loc[no_births_known | early["OPID"].isin(undated), "history_count"] = np.nan

    # Live births reported in this wave: since the previous wave, or lifetime in her first interview
    out = (person[["OPID", "Pwave", "PP15CN"]]
           .assign(births_reported=reported)
           .merge(early[["OPID", "Pwave", "history_count"]], on=["OPID", "Pwave"], how="left")
           .sort_values(["OPID", "Pwave"]))
    first_interview = first_interview_wave(out)
    previous, children = {}, []
    for opid, wave, first, history, new in zip(out["OPID"], out["Pwave"], first_interview,
                                               out["history_count"], out["births_reported"]):
        if wave <= LAST_HISTORY_WAVE:
            value = history
        elif wave == first:
            value = new
        else:
            value = previous.get(opid, np.nan) + new
        previous[opid] = value
        children.append(value)
    out["children"] = children
    out["children_source"] = np.where(out["Pwave"] <= LAST_HISTORY_WAVE,
                                      "birth history", "previous wave + new births")
    return (out.rename(columns={"PP15CN": "children_pp15cn"})
               [["OPID", "Pwave", "children", "children_source", "births_reported",
                 "children_pp15cn"]])


def spousal_arrangement(person):
    """Living arrangement with the spouse: from marital status `PP07ML02B` and, for married
    women, whether they live apart from the husband (`P10LA01`)."""
    married = person["PP07ML02B"] == 2
    kind = np.select(
        [married & (person["P10LA01"] == 2), married & (person["P10LA01"] == 1),
         person["PP07ML02B"] == 3, person["PP07ML02B"].isin([1, 4, 5])],
        SPOUSAL_ARRANGEMENTS, default=None)   # no marital status: missing
    return pd.Series(pd.Categorical(kind, categories=SPOUSAL_ARRANGEMENTS), index=person.index)


def _labelled(values, labels, ordered=True):
    """Codes -> categorical with the given labels (unlisted codes become NaN; codes that share a
    label become one category)."""
    return pd.Categorical(values.map(labels), categories=list(dict.fromkeys(labels.values())),
                          ordered=ordered)


def _yes_no(values, yes=1, no=2):
    """Codes -> nullable boolean: `yes` is True, `no` is False, anything else is missing."""
    return values.map({yes: True, no: False}).astype("boolean")


def interview_dates(person):
    """Interview date of each person row (`PDAY` is text `YYYY-MM-DD`)."""
    return pd.to_datetime(person["PDAY"].str.strip(), format="%Y-%m-%d")


def pay_unit_check(monthly_pay_krw, weekly_hours, dates, wave):
    """Test that monthly pay is in 10,000 KRW: pay per hour against the legal minimum wage.

    The four Series are aligned and already filtered to the people tested (pay and hours above
    0). Pay per hour is the monthly pay (KRW) divided by the weekly hours x 52/12, over the hourly
    minimum wage of the interview year. One row per wave: `people`, the median pay in 10,000 KRW,
    the median ratio to the minimum wage, the share (%) below it, and the share (%) that would
    be below it if pay were in 1,000 KRW (notebooks 04 section 4.3 and 03 section 4).
    """
    hourly = monthly_pay_krw / (weekly_hours * 52 / 12)
    ratio = hourly / dates.dt.year.map(MINIMUM_WAGE_KRW)
    assert ratio.notna().all(), "an interview year without a minimum wage"
    return pd.DataFrame({
        "people": ratio.groupby(wave).size(),
        "median pay (10,000 KRW)": monthly_pay_krw.groupby(wave).median() / JOBSAL_UNIT_KRW,
        "median pay / minimum wage": ratio.groupby(wave).median(),
        "below minimum wage (%)": ratio.lt(1).groupby(wave).mean() * 100,
        "below it if in 1,000 KRW (%)": ratio.lt(JOBSAL_UNIT_KRW / 1_000).groupby(wave).mean() * 100,
    })


def build_panel():
    """Clean woman x wave panel (one row per woman and wave) with the variables of the analysis.

    Reads the person and household files and the birth history; see `children_ever_born`,
    `family_type` and `spousal_arrangement` for the derived variables. Household variables follow
    the KLoWF definition of a member (lives there or temporarily apart), like `HH01HZ`.
    """
    person = load_person(PANEL_PERSON_COLUMNS)
    person["interview_date"] = interview_dates(person)

    household = load_household(panel_household_columns())
    household["family_type"] = family_type(household)
    household["household_coresident"] = coresident_size(household)
    person = attach_household(person, household,
                              ["HH01HZ", "H00CI01", "family_type", "household_coresident"])

    births = load_birth_history(["OPID", "BTY", "BTM", "WBOD"])
    children = children_ever_born(person, births)
    person = person.merge(children, on=["OPID", "Pwave"], how="left", validate="one_to_one")

    employed = person["ECST03"] == 1
    panel = pd.DataFrame({
        "OPID": person["OPID"],
        "Pwave": person["Pwave"],
        "interview_date": person["interview_date"],
        "age": person["P99AG"],
        # PGUBUN exists from wave 6, when the additional panel joined: earlier rows are all existing
        "panel": person["PGUBUN"].where(person["Pwave"] >= 6, 1).map(PANEL_TYPE).astype("category"),
        "education": _labelled(person["PP02ED01"], EDUCATION),
        "region": _labelled(person["H00CI01"], REGION, ordered=False),
        "children": person["children"],
        "children_source": person["children_source"].astype("category"),
        # P15PG01: pregnant since the last survey (lifetime "has given birth" at a first interview)
        "pregnancy_reported": _yes_no(person["P15PG01"]),
        "births_reported": person["births_reported"],
        "pregnant": pregnant_at_interview(person),
        "children_pp15cn": person["children_pp15cn"],
        "employment_status": _labelled(person["ECST02"], EMPLOYMENT_STATUS),
        "employed": _yes_no(person["ECST03"]),
        "weekly_hours": person["JOBWH"].where(employed),
        "job_type": _labelled(person["JOBTYPE"], JOB_TYPE, ordered=False),
        # nominal; 0 for unpaid family workers
        "monthly_earnings_krw": person["JOBSAL"] * JOBSAL_UNIT_KRW,
        "non_regular": _yes_no(person["WCSEL01"], yes=2, no=1),
        "part_time": _yes_no(person["WCSEL03"], yes=2, no=1),
        **{name: _yes_no(person[code]) for name, code in EMPLOYER_BENEFITS.items()},
        "marital_status": _labelled(person["PP07ML02B"], MARITAL_STATUS),
        "spousal_arrangement": spousal_arrangement(person),
        "spouse_apart_reason": _labelled(person["P10LA02"], SPOUSE_APART_REASON, ordered=False),
        "family_type": person["family_type"],
        "household_size": person["HH01HZ"],
        "household_coresident": person["household_coresident"],
        "weight_cross": person["PweiC"],
        "weight_cross_pooled": person["PweiCA"],
        "weight_long": person["PweiL"],
    })
    return panel.sort_values(["OPID", "Pwave"]).reset_index(drop=True)


# --- Woman x wave mechanisms table ----------------------------------------------------------------
# The variables of the hypothesis map (D-026) that are not in the panel: husband, grandparents,
# work-family conflict, intention, values and childcare. Same key as the panel (`OPID`, `Pwave`).

# The parents' distance (P22HF06, P23HF07) is asked from wave 3. The husband's hours, days and
# income (P09WH07, P09WD, P09IN02) also start in wave 3 because the data are empty before it
# (checked in notebook 03); waves 1-2 ask his weekly hours by type of job instead, which do not
# give the same share over 52 hours (D-026), so they are not used.
DISTANCE_FROM_WAVE = 3
HUSBAND_JOB_FROM_WAVE = 3
# Intention (P15FP01) and the reason for not planning a child (P15FP05) are used from wave 2: in
# wave 1 they were asked with a filter the documentation does not describe (D-026)
INTENTION_FROM_WAVE = 2
AGREEMENT = {1: "strongly agree", 2: "somewhat agree", 3: "somewhat disagree",
             4: "strongly disagree"}   # W05WF05 and P27FV05 (W05WF05 code 9, N/A, -> missing)
FERTILITY_INTENTION = {1: "yes", 2: "no", 3: "does not know"}
NO_PLAN_REASON = {1: "financial", 2: "health", 3: "too old", 4: "worried about career",
                  5: "has enough children", 6: "no need for children",
                  7: "not confident raising children", 8: "other"}
# Her own parents (P22*) and her husband's (P23*): alive (4 = both have died), live with her
# (1 = yes; asked if one is alive) and, if not, distance (1 walking, 2 under 30 minutes by car,
# 3-5 farther). P22AP codes 2 and 3 are both labelled "only father" in English; both mean alive.
OWN_PARENTS = ("P22AP", "P22LT03", "P22HF06")        # alive, live with her, distance
HUSBAND_PARENTS = ("P23AP", "P23LT04", "P23HF07")
NO_PARENT_ALIVE, LIVES_WITH_HER, WITHIN_30_MINUTES = 4, 1, 2
# Preschool child 1: up to 9 services she sends the child to (P18CC01A-09A, in any order)
PRESCHOOL_SERVICES = [f"P18CC0{i}A" for i in range(1, 10)]
KINDERGARTEN_OR_DAYCARE = [1, 2, 5]   # kindergarten, daycare centre, workplace childcare centre
NO_SERVICE = 8                        # 3, 4, 6, 7, 9: private institutes, private lessons, other
CARE_DAYCARE, CARE_OTHER_ONLY, CARE_NONE = "kindergarten or daycare", "other services only", "none"
PRESCHOOL_CARE = [CARE_DAYCARE, CARE_OTHER_ONLY, CARE_NONE]   # category order
CHILDCARE_ANSWERS = [*PRESCHOOL_SERVICES, "P18NP01A", "P18NP02A"]
# Preschool child 1 is the first preschool child living with her, not always her own (P18RCA,
# waves 2-10): 2 a grandchild (labelled "paternal grandmother"), 3 a relative's or other child.
PRESCHOOL_RELATIONSHIP, NOT_HER_CHILD = "P18RCA", [2, 3]

MECHANISM_PERSON_COLUMNS = ["OPID", "Pwave", "PP07ML02B", "ECST03", "JOBSAL",
                            "P09JH01", "P09WH07", "P09WD", "P09IN02", "PP08HW17F", "PP08HW17FF",
                            *OWN_PARENTS, *HUSBAND_PARENTS,
                            "W05WF05", "P15FP01", "P15FP05", "P27FV05",
                            *CHILDCARE_ANSWERS, PRESCHOOL_RELATIONSHIP]


def _known(true, false):
    """Nullable boolean: True where `true`, else False where `false`, else missing."""
    out = pd.Series(pd.NA, index=true.index, dtype="boolean")
    out[false] = False
    out[true] = True
    return out


def _parents_side(person, alive, lives, distance, no_side=False):
    """One side of the grandparents (see `grandparents`): False where no parent is alive or where
    `no_side` (there is no such side), missing where not answered."""
    none_alive = (person[alive] == NO_PARENT_ALIVE) | no_side
    with_her = person[lives] == LIVES_WITH_HER
    return pd.DataFrame({
        "coresident": _known(with_her, none_alive | person[lives].notna()),
        "near": _known(with_her | (person[distance] <= WITHIN_30_MINUTES),
                       none_alive | person[distance].notna())})


def grandparents(person):
    """Whether her own parents or her husband's live with her (`coresident`, waves 1-10) or live
    with her or within 30 minutes by car (`near`, waves 3-10, when the distance was asked).

    Each side is False when no parent is alive and missing when not answered. The husband's side
    is False for women who are not married and were not asked about his parents. A woman has
    grandparents nearby if either side does; she does not if both sides do not.
    """
    no_husband = (person["PP07ML02B"] != 2) & person[HUSBAND_PARENTS[0]].isna()
    either = (_parents_side(person, *OWN_PARENTS)
              | _parents_side(person, *HUSBAND_PARENTS, no_side=no_husband))
    return either.assign(near=either["near"].where(person["Pwave"] >= DISTANCE_FROM_WAVE))


def preschool_care(person):
    """Services used by preschool child 1, from all 9 answers (`P18CC01A`-`09A`): kindergarten or
    daycare (a kindergarten, daycare centre or workplace centre among them), other services only
    (private institutes, private lessons or other) or none. Missing when she has no preschool
    child, or when she answers "none" and also names a service (17 rows)."""
    services = person[PRESCHOOL_SERVICES]
    named = services.notna().sum(axis=1)
    none = services.eq(NO_SERVICE).any(axis=1)
    # The first condition that holds wins: "none" plus a service is a contradiction (missing)
    kind = np.select([none & (named > 1), services.isin(KINDERGARTEN_OR_DAYCARE).any(axis=1),
                      none, named > 0],
                     [None, CARE_DAYCARE, CARE_NONE, CARE_OTHER_ONLY], default=None)
    return pd.Series(pd.Categorical(kind, categories=PRESCHOOL_CARE), index=person.index)


def build_mechanisms(person=None):
    """Woman x wave table (same rows and key as `build_panel`) with the mechanism variables of
    the hypothesis map (D-026). Questions asked only of some women are missing for the rest:
    married women for the husband, employed women for the conflict, mothers of a preschool child
    living with them for childcare, women with a living parent for where the parents live.

    `person` is the person file with at least `MECHANISM_PERSON_COLUMNS`; it is read if not
    given. Each read scans the whole 4.7 GB file, so a notebook that needs other columns too can
    read them all at once and pass them here.

    - `husband_weekly_hours`: `P09WH07` (his daily hours) x `P09WD` (days a week), waves 3-10;
      missing if he has no job (`husband_employed` False);
    - `husband_monthly_earnings_krw`: `P09IN02` x 10,000 (nominal won), waves 3-10;
    - `wife_earnings_share`: `JOBSAL / (JOBSAL + P09IN02)`, married employed women with both
      incomes positive;
    - housework: weekday minutes, her own (`PP08HW17F`; not asked of never-married women in
      waves 1-6) and her husband's (`PP08HW17FF`);
    - grandparents: see `grandparents`; childcare: see `preschool_care`, and whether the
      kindergarten (`P18NP01A`) and the daycare centre (`P18NP02A`) she uses are public. All
      four are missing when preschool child 1 is not hers (`P18RCA` 2 or 3; 59 rows answer the
      services for a grandchild or a relative's child whose parents live elsewhere). Wave 1 does
      not ask the relationship, so its children are taken as hers;
    - `work_family_conflict`: "my working hours are too long and disrupt my family life"
      (`W05WF05`); `values_children_necessary`: "having children is necessary" (`P27FV05`,
      waves 2-10); `fertility_intention` and `no_plan_reason` (`P15FP01`, `P15FP05`, waves 2-10).
    """
    if person is None:
        person = load_person(MECHANISM_PERSON_COLUMNS)
    wave = person["Pwave"]
    married = person["PP07ML02B"] == 2
    both_earn = (married & (person["ECST03"] == 1)
                 & person["JOBSAL"].gt(0) & person["P09IN02"].gt(0))
    grand = grandparents(person)
    childcare = person[CHILDCARE_ANSWERS].mask(person[PRESCHOOL_RELATIONSHIP].isin(NOT_HER_CHILD))
    care = preschool_care(childcare)
    mechanisms = pd.DataFrame({
        "OPID": person["OPID"],
        "Pwave": wave,
        "husband_employed": _yes_no(person["P09JH01"]),
        "husband_weekly_hours": person["P09WH07"] * person["P09WD"],
        "husband_monthly_earnings_krw": person["P09IN02"] * JOBSAL_UNIT_KRW,   # same unit as JOBSAL
        "wife_earnings_share": (person["JOBSAL"]
                                / (person["JOBSAL"] + person["P09IN02"])).where(both_earn),
        "wife_housework_min": person["PP08HW17F"],
        "husband_housework_min": person["PP08HW17FF"],
        "grandparents_coresident": grand["coresident"],
        "grandparents_near": grand["near"],
        "work_family_conflict": _labelled(person["W05WF05"], AGREEMENT),
        "fertility_intention": _labelled(person["P15FP01"].where(wave >= INTENTION_FROM_WAVE),
                                         FERTILITY_INTENTION, ordered=False),
        "no_plan_reason": _labelled(person["P15FP05"].where(wave >= INTENTION_FROM_WAVE),
                                    NO_PLAN_REASON, ordered=False),
        "values_children_necessary": _labelled(person["P27FV05"], AGREEMENT),
        "preschool_care": care,
        # kindergarten or daycare vs none; other services only is missing
        "preschool_uses_daycare": _known(care.eq(CARE_DAYCARE), care.eq(CARE_NONE)),
        "preschool_public_kindergarten": _yes_no(childcare["P18NP01A"]),
        "preschool_public_daycare": _yes_no(childcare["P18NP02A"]),
    })
    return mechanisms.sort_values(["OPID", "Pwave"]).reset_index(drop=True)


# --- Job change around a birth (birth history, waves 1-8) -----------------------------------------
# H5 (D-026, correction of 2026-11-25): births from 1990, the year around each birth. The history
# also asks about earlier births; the cut is the plan's choice, not a limit of the data.
JOB_CHANGE_FROM_YEAR = 1990
# Five-year groups, 2015-2021 together (only 30 births in 2020-2021)
BIRTH_PERIOD_EDGES = [JOB_CHANGE_FROM_YEAR, 1995, 2000, 2005, 2010, 2015, 2022]
BIRTH_PERIODS = ["1990-1994", "1995-1999", "2000-2004", "2005-2009", "2010-2014", "2015-2021"]
# WSR in four groups; job conditions = 6 low pay, 7 poor conditions, 12 no future, 13 harassment,
# 14 sexual harassment
QUIT_REASON = {1: "no one to look after the child", 2: "to look after the child herself",
               **dict.fromkeys([6, 7, 12, 13, 14], "job conditions"),
               **dict.fromkeys([3, 4, 5, 8, 9, 10, 11, 15], "other")}
JOB_CHANGE_COLUMNS = ["OPID", "BTNUM", "BTY", "MOMBTY", "WCONS", "WCHNG", "WSR", "WRJ", "WES"]


def childbirth_job_change(births=None):
    """One row per birth from 1990 (birth history, waves 1-8) with her job in the year before and
    after it (D-026, correction of 2026-11-25). Each column is missing where the history has no
    answer (1,606 births since 1990 have none; 1,347 of them are third or later births, which
    the history never asks about, D-027).

    - `employed_before`: she kept the same job (`WCONS` = 1) or quit it (`WCHNG` = 2); False if
      she had no job and still had none (`WCONS` = 2); missing if she got a new job (`WCHNG` = 1),
      because the history does not say whether she had one before;
    - `quit`: among the women with a job before, she quit it rather than keeping it;
    - `quit_reason`: `WSR` in four groups (`QUIT_REASON`), for the women who quit;
    - `wage_worker` (`WRJ` = 1) and `non_regular` (`WES` = 2, asked only of wage workers; the
      panel's `non_regular`, not a temporary contract), for the women with a job before;
    - `birth_order` (`BTNUM`; 12 births are dated before a lower number), `birth_year`,
      `birth_period` (five-year groups, 2015-2021 together) and `mother_age` (`BTY` - `MOMBTY`,
      from the years only).

    `births` is the birth history with at least `JOB_CHANGE_COLUMNS`; it is read if not given.
    """
    if births is None:
        births = load_birth_history(JOB_CHANGE_COLUMNS)
    b = births[births["BTY"] >= JOB_CHANGE_FROM_YEAR]
    kept, quit_ = b["WCONS"] == 1, b["WCHNG"] == 2
    had_job = kept | quit_
    employed_before = _known(had_job, b["WCONS"] == 2)
    change = pd.DataFrame({
        "OPID": b["OPID"].astype(int),
        "birth_order": b["BTNUM"].astype(int),
        "birth_year": b["BTY"].astype(int),
        "birth_period": pd.cut(b["BTY"], BIRTH_PERIOD_EDGES, right=False, labels=BIRTH_PERIODS),
        "mother_age": b["BTY"] - b["MOMBTY"],
        "employed_before": employed_before,
        "quit": _known(quit_, kept),
        "quit_reason": _labelled(b["WSR"].where(quit_), QUIT_REASON, ordered=False),
        "wage_worker": _known(b["WRJ"] == 1, b["WRJ"].notna()).where(had_job),
        "non_regular": _yes_no(b["WES"], yes=2, no=1).where(had_job),
    })
    return change.sort_values(["OPID", "birth_order"]).reset_index(drop=True)


# --- Births between two interviews (model B, D-027) -----------------------------------------------
# End of each pregnancy reported since the last survey (year, month): pregnancies 1-3 and 4-5 use
# different variable names
PREGNANCY_END = {"A": ("P15PG10A", "P15PG11A"), "B": ("P15PG10B", "P15PG11B"),
                 "C": ("P15PG10C", "P15PG11C"), "D": ("P15CB01DA", "P15CB02DA"),
                 "E": ("P15CB01EA", "P15CB02EA")}
REPORTED_BIRTH_DATE_COLUMNS = ["OPID", "Pwave", *PREGNANCY_RESULTS,
                               *[c for pair in PREGNANCY_END.values() for c in pair]]
DAYS_PER_MONTH = 30.44
PREGNANT_MONTHS = 9        # a birth this soon after an interview comes from a pregnancy before it
RECENT_BIRTH_MONTHS = 24   # `recent_birth_w`: calendar months, as in notebook 02


def reported_birth_dates(person):
    """One row per live birth reported in each wave (a pregnancy result `P15PG05A`-`E` = 1), dated
    by the end of that pregnancy (`PREGNANCY_END`) with `birth_dates` and put on the right side of
    the interviews around it (`align_to_record`): a report belongs to the interview of its wave,
    and is retrospective at her first interview. The 4 reported live births with no end date are
    dropped. In waves 2-8 every dated report falls in the same month as a birth of the same woman
    in the birth history (1,243 of 1,243).

    `person` needs `REPORTED_BIRTH_DATE_COLUMNS` and `interview_date` (`interview_dates`), for all
    waves."""
    first_interview = person["Pwave"] == first_interview_wave(person)
    rows = []
    for result, (s, (year, month)) in zip(PREGNANCY_RESULTS, PREGNANCY_END.items()):
        live = person[person[result] == LIVE_BIRTH]
        rows.append(pd.DataFrame({"OPID": live["OPID"], "Pwave": live["Pwave"], "pregnancy": s,
                                  "BTY": live[year], "BTM": live[month],
                                  "retrospective": first_interview[live.index]}))
    dated = birth_dates(pd.concat(rows, ignore_index=True)).reset_index(drop=True)
    retrospective = dated.pop("retrospective")
    return align_to_record(dated, person, dated["Pwave"], retrospective)


def dated_births(person, history=None):
    """One row per dated birth: the birth history (waves 1-8, `history_birth_dates`) and the
    births reported in waves 9-10 (`reported_birth_dates`). The two do not overlap: the reports of
    waves 9-10 cover the time after a woman's last interview up to wave 8, which the history ends
    with.

    `person` needs `REPORTED_BIRTH_DATE_COLUMNS` and `interview_date` (`interview_dates`), for all
    waves; `history` is the birth history with `OPID`, `BTY`, `BTM` and `WBOD`, read if not given."""
    if history is None:
        history = load_birth_history(["OPID", "BTY", "BTM", "WBOD"])
    columns = ["OPID", "birth_date", "month_known"]
    reported = reported_birth_dates(person)
    later = reported.loc[reported["Pwave"] > LAST_HISTORY_WAVE, columns]
    births = pd.concat([history_birth_dates(history, person)[columns], later], ignore_index=True)
    births["OPID"] = births["OPID"].astype(int)
    return births


def build_births():
    """Dated births of every woman (`dated_births`), saved as `KLOWF_BIRTHS` by notebook 06 so
    that the models do not read the person file (4.7 GB) each time."""
    person = load_person([*REPORTED_BIRTH_DATE_COLUMNS, "PDAY"])
    person["interview_date"] = interview_dates(person)
    return dated_births(person)


def next_wave_births(panel, births):
    """One row per woman and wave w = 1..9 after which she answers again (D-014), with the births
    between the interview at w and her next one (D-027, model B).

    - `next_wave` (w + 1, or later after an absence), `consecutive` (`next_wave` = w + 1) and
      `months_between` the two interviews;
    - `birth_within_9m`: a birth at most 9 months after the interview, from a pregnancy that
      began before it;
    - `pregnant_w`: flagged as pregnant at w (`pregnant`, missing at first interviews, counted as
      not flagged) or `birth_within_9m`;
    - `birth_next`: a birth more than 9 months after the interview at w and by the next one;
    - `recent_birth_w`: a birth in the 24 calendar months up to the interview at w.

    `panel` needs `OPID`, `Pwave`, `interview_date` and `pregnant` (`build_panel`); `births` is
    `dated_births`. Births are dated on the 15th of their month, or on the edge of the window of
    the interview that recorded them (`align_to_record`); the 9-month windows count a
    month as `DAYS_PER_MONTH` days. A birth with no month (dated mid-year) in any window raises an
    error, because its window would be a guess (none does today).
    """
    trans = transitions(presence_matrix(panel))
    trans = trans[~trans["permanent"]]
    trans["next_wave"] = (trans["Pwave"] + 1 + trans["waves_absent"].fillna(0)).astype(int)
    spells = (trans[["OPID", "Pwave", "next_wave"]]
              .merge(panel[["OPID", "Pwave", "interview_date", "pregnant"]], on=["OPID", "Pwave"],
                     validate="one_to_one")
              .merge(panel[["OPID", "Pwave", "interview_date"]].rename(
                         columns={"Pwave": "next_wave", "interview_date": "next_interview"}),
                     on=["OPID", "next_wave"], validate="one_to_one"))

    pairs = spells[["OPID", "Pwave", "interview_date", "next_interview"]].merge(births, on="OPID")
    months = (pairs["birth_date"] - pairs["interview_date"]).dt.days / DAYS_PER_MONTH
    after = pairs["birth_date"] > pairs["interview_date"]
    within_9m = after & (months <= PREGNANT_MONTHS)
    next_ = after & (months > PREGNANT_MONTHS) & (pairs["birth_date"] <= pairs["next_interview"])
    recent = ~after & (pairs["birth_date"]
                       > pairs["interview_date"] - pd.DateOffset(months=RECENT_BIRTH_MONTHS))
    if ((within_9m | next_ | recent) & ~pairs["month_known"]).any():
        raise ValueError("a birth with no month falls in a window: date it before using it")
    flags = (pd.DataFrame({"birth_within_9m": within_9m, "birth_next": next_,
                           "recent_birth_w": recent})
             .groupby([pairs["OPID"], pairs["Pwave"]]).any())

    out = spells.join(flags, on=["OPID", "Pwave"])
    out[flags.columns] = out[flags.columns].fillna(False).astype(bool)
    return pd.DataFrame({
        "OPID": out["OPID"], "Pwave": out["Pwave"], "next_wave": out["next_wave"],
        "consecutive": out["next_wave"] == out["Pwave"] + 1,
        "months_between": (out["next_interview"] - out["interview_date"]).dt.days / DAYS_PER_MONTH,
        "birth_within_9m": out["birth_within_9m"],
        "pregnant_w": out["pregnant"].fillna(False).astype(bool) | out["birth_within_9m"],
        "birth_next": out["birth_next"], "recent_birth_w": out["recent_birth_w"],
    }).sort_values(["OPID", "Pwave"]).reset_index(drop=True)


# --- Model variables (D-026, D-027) ---------------------------------------------------------------
NOT_EMPLOYED = "not employed"
WORK_STATUS = [NOT_EMPLOYED, "under 35 h", "35-40 h", "41-52 h", "over 52 h"]   # category order
LEGAL_MAX_HOURS = 52   # Korea's weekly maximum: 40 normal hours plus 12 of overtime (D-026)
EDUCATION_LEVELS = {"high school or less": ["no schooling", "primary school", "middle school",
                                            "high school"],
                    "2-3 year college": ["2-3 year college"],
                    "university or more": ["university", "graduate school"]}


def _grouped(values, groups, ordered=True):
    """Values -> categorical of the group they belong to (`groups`: name -> members, in category
    order); values in no group become NaN."""
    return _labelled(values, {m: name for name, members in groups.items() for m in members},
                     ordered)


def work_status(panel):
    """Work status of D-026: not employed, or employed by weekly hours (`weekly_hours`): under 35,
    35-40, over 40 up to 52 (labelled 41-52; hours can have decimals) and over 52. Missing for
    employed women with no hours (missing or 0): leave them out and count them."""
    employed = panel["employed"].eq(True).fillna(False)
    not_employed = panel["employed"].eq(False).fillna(False)
    hours = panel["weekly_hours"].where(employed)
    status = np.select([not_employed, (hours > 0) & (hours < 35), (hours >= 35) & (hours <= 40),
                        (hours > 40) & (hours <= LEGAL_MAX_HOURS), hours > LEGAL_MAX_HOURS],
                       WORK_STATUS, default=None)
    return pd.Series(pd.Categorical(status, categories=WORK_STATUS, ordered=True),
                     index=panel.index)


def education_level(panel):
    """The three education levels of every model (D-027), from `education`."""
    return pd.Series(_grouped(panel["education"], EDUCATION_LEVELS), index=panel.index)


B_AGES = (25, 49)
PARITY = ["0", "1", "2+"]   # children ever born at w
PERIODS = {"waves 1-3": [1, 2, 3], "waves 4-6": [4, 5, 6], "waves 7-9": [7, 8, 9]}   # model C
# The sample rules of model B (D-027), in the order `sample_flow` applies them
B_SAMPLE = [("next interview at w + 1", "consecutive"),
            ("married, living with her husband at w", "married_with_husband"),
            ("aged 25-49 at w", "aged_25_49"),
            ("not pregnant at w", "not_pregnant"),
            ("positive longitudinal weight at w + 1", "weight_positive"),
            ("work status known (employed women with hours)", "status_known"),
            ("intention known (waves 2-9)", "intention_known"),
            ("controls known", "controls_known")]


def model_frame(panel, mechanisms, births):
    """One row per woman and wave w = 1..9 after which she answers again (`next_wave_births`),
    for the birth models of D-027: the panel and mechanisms variables at w, the outcome
    `birth_next`, the longitudinal weight of her next interview (`weight_next`) and one
    True/False column per sample rule of `B_SAMPLE` (apply them with `sample_flow`).

    Derived columns: `work_status`, `education_level`, `parity` (0 / 1 / 2+ children at w),
    `period` (`PERIODS`), `husband_long_hours` (over 52 h a week, False when he has no job,
    from wave 3; D-027) and `husband_does_housework` (any weekday minutes). `births` is
    `dated_births` (saved as `KLOWF_BIRTHS`).
    """
    key = ["OPID", "Pwave"]
    weight_next = panel[[*key, "weight_long"]].rename(
        columns={"Pwave": "next_wave", "weight_long": "weight_next"})
    frame = (next_wave_births(panel, births)
             .merge(panel.merge(mechanisms, on=key, validate="one_to_one"), on=key,
                    validate="one_to_one")
             .merge(weight_next, on=["OPID", "next_wave"], validate="one_to_one"))

    children = frame["children"]
    hours = frame["husband_weekly_hours"]
    no_job = frame["husband_employed"].eq(False).fillna(False)
    housework = frame["husband_housework_min"]
    frame = frame.assign(
        work_status=work_status(frame),
        education_level=education_level(frame),
        parity=pd.Categorical(np.select([children == 0, children == 1, children >= 2], PARITY,
                                        default=None), categories=PARITY, ordered=True),
        period=_grouped(frame["Pwave"], PERIODS, ordered=False),
        husband_long_hours=_known(hours > LEGAL_MAX_HOURS, no_job | hours.notna())
                           .where(frame["Pwave"] >= HUSBAND_JOB_FROM_WAVE),
        husband_does_housework=_known(housework > 0, housework == 0),
    )
    return frame.assign(
        married_with_husband=frame["spousal_arrangement"].eq(LIVES_WITH_SPOUSE),
        aged_25_49=frame["age"].between(*B_AGES),
        not_pregnant=~frame["pregnant_w"],
        weight_positive=frame["weight_next"] > 0,
        status_known=frame["work_status"].notna(),
        # intention is not used in wave 1 (D-026), so it is only required from wave 2
        intention_known=frame["fertility_intention"].notna() | (frame["Pwave"] < INTENTION_FROM_WAVE),
        controls_known=frame[["parity", "education_level", "age", "panel"]].notna().all(axis=1),
    )


def sample_flow(frame, steps=B_SAMPLE, outcome="birth_next"):
    """Keep the rows of `frame` that pass every step (label, True/False column), in order, and
    count the rows, women and events (`outcome`) left after each step and dropped by it: the
    sample-flow table of a model. Returns the kept rows and the table."""
    keep = pd.Series(True, index=frame.index)
    women, events = frame["OPID"], frame[outcome]
    rows = []
    for label, column in [("all transitions", None), *steps]:
        if column is not None:
            keep &= frame[column]
        rows.append({"step": label, "rows": int(keep.sum()), "women": women[keep].nunique(),
                     "events": int(events[keep].sum())})
    flow = pd.DataFrame(rows)
    for count in ("rows", "events"):
        flow[f"{count}_dropped"] = flow[count].shift() - flow[count]
    return frame[keep], flow


# --- Weights and balance statistics ---------------------------------------------------------------
def cross_section_weight(data, cross="weight_cross", pooled="weight_cross_pooled"):
    """Cross-sectional weight of each row (D-013): `cross` in waves 1-5 and `pooled` (existing +
    additional panel) in waves 6-10. The defaults are the panel's column names; on the raw
    person file pass `cross="PweiC", pooled="PweiCA"`.

    Weighted series step between waves 2-3 and 4-5 because the weights change, not the sample
    (`notebooks/klowf/04_klowf_panel.ipynb`, section 4.2): do not read those steps as change.
    """
    return data[cross].where(data["Pwave"] <= 5, data[pooled])


def weighted_mean(data, var, weight="w"):
    """Weighted mean of `var`, ignoring rows where `var` or `weight` is missing (NaN if none)."""
    ok = data[var].notna() & data[weight].notna()
    return np.average(data.loc[ok, var], weights=data.loc[ok, weight]) if ok.any() else np.nan


def smd(data, var, group):
    """Standardised mean difference of `var` between `group` True and False."""
    a = data.loc[data[group], var].astype(float).dropna()
    b = data.loc[~data[group], var].astype(float).dropna()
    pooled_sd = np.sqrt((a.var() + b.var()) / 2)
    return (a.mean() - b.mean()) / pooled_sd


def _strata_stats(data, var, group, strata):
    """Per stratum: mean of each group, pooled SD and size of the `group` True side."""
    rows = []
    for key, g in data.groupby(strata):
        a = g.loc[g[group], var].astype(float).dropna()
        b = g.loc[~g[group], var].astype(float).dropna()
        if len(a) < 2 or len(b) < 2:
            continue
        rows.append({"stratum": key, "mean_true": a.mean(), "mean_false": b.mean(),
                     "sd": np.sqrt((a.var() + b.var()) / 2), "n_true": len(a)})
    stats = pd.DataFrame(rows)
    stats["weight"] = stats["n_true"] / stats["n_true"].sum()
    return stats


def smd_within(data, var, group, strata="Pwave"):
    """Standardised mean difference of `var` between `group` True and False, within strata.

    The difference of means is computed in each stratum (e.g. each wave) and averaged with the
    stratum distribution of the `group` True side; it is divided by the pooled SD averaged the
    same way. Differences in the strata mix of the two groups therefore do not enter the result.
    """
    s = _strata_stats(data, var, group, strata)
    diff = (s["mean_true"] - s["mean_false"]) @ s["weight"]
    return diff / (s["sd"] @ s["weight"])


def means_within(data, var, group, strata="Pwave"):
    """Means of `var` for `group` True and False, both standardised to the strata mix of True."""
    s = _strata_stats(data, var, group, strata)
    return pd.Series({True: s["mean_true"] @ s["weight"], False: s["mean_false"] @ s["weight"]})
