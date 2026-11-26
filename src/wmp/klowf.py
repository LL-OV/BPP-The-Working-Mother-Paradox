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
# Code 2 is labelled "Preschool" in English but 초졸 (primary school graduate) in Korean
EDUCATION = {1: "no schooling", 2: "primary school", 3: "middle school", 4: "high school",
             5: "2-3 year college", 6: "university", 7: "graduate school"}
SPOUSE_APART_REASON = {1: "husband's job", 2: "own job", 3: "children's education",
                       4: "caring for family", 5: "study", 6: "financial difficulties",
                       7: "health", 8: "military service", 9: "other"}
SPOUSAL_ARRANGEMENTS = ["lives with spouse", "lives apart from spouse", "separated", "no spouse"]
REGION = {1: "Seoul", 2: "Busan", 3: "Daegu", 4: "Incheon", 5: "Gwangju", 6: "Daejeon",
          7: "Ulsan", 8: "Gyeonggi", 9: "Gangwon", 10: "Chungbuk", 11: "Chungnam", 12: "Jeonbuk",
          13: "Jeonnam", 14: "Gyeongbuk", 15: "Gyeongnam", 16: "Jeju", 17: "Sejong"}
LAST_HISTORY_WAVE = 8   # the birth history stops at wave 8
# Result of each pregnancy reported since the last survey (pregnancies 1-5): 1 = childbirth,
# 2 = stillbirth, 3 = miscarriage, 4 = abortion, 5 = still pregnant at the interview
PREGNANCY_RESULTS = [f"P15PG05{s}" for s in "ABCDE"]
LIVE_BIRTH = 1
REPORTED_BIRTH_COLUMNS = ["P15PG01", "PP15PG02", *PREGNANCY_RESULTS]   # read by reported_births

PANEL_PERSON_COLUMNS = (["OPID", "Pwave", "PDAY", "P99AG", "PGUBUN", "PP02ED01", "PP07ML02B",
                         "P10LA01", "P10LA02", "ECST02", "ECST03", "JOBWH",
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
    same in 99.8%. In her first interview the same questions give her lifetime births. The first
    interview is her first row in the person file, not `ROUNDF`, which is the wave she entered
    the sample and often precedes it.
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
    first_interview = out.groupby("OPID")["Pwave"].transform("min")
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
        SPOUSAL_ARRANGEMENTS, default="")
    return pd.Series(pd.Categorical(kind, categories=SPOUSAL_ARRANGEMENTS), index=person.index)


def _labelled(values, labels, ordered=True):
    """Codes -> categorical with the given labels (unlisted codes become NaN)."""
    return pd.Categorical(values.map(labels), categories=list(labels.values()), ordered=ordered)


def interview_dates(person):
    """Interview date of each person row (`PDAY` is text `YYYY-MM-DD`)."""
    return pd.to_datetime(person["PDAY"].str.strip(), format="%Y-%m-%d")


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
        "pregnancy_reported": person["P15PG01"].map({1: True, 2: False}).astype("boolean"),
        "births_reported": person["births_reported"],
        "children_pp15cn": person["children_pp15cn"],
        "employment_status": _labelled(person["ECST02"], EMPLOYMENT_STATUS),
        "employed": person["ECST03"].map({1: True, 2: False}).astype("boolean"),
        "weekly_hours": person["JOBWH"].where(employed),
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
