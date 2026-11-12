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
LIVING_STATUS = {1: "lives in the household", 2: "temporarily apart",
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


def birth_dates(births):
    """Add `birth_date` and `month_known` to the birth history.

    The day of birth is not recorded, so every birth is dated on the 15th of its month. When the
    month is unknown (`BTM` missing) the birth is dated mid-year (15 July). Births without a year
    are dropped.
    """
    b = births.dropna(subset=["BTY"]).copy()
    b["month_known"] = b["BTM"].between(1, 12)
    month = b["BTM"].where(b["month_known"], 7).astype(int)
    b["birth_date"] = pd.to_datetime(pd.DataFrame({"year": b["BTY"].astype(int),
                                                   "month": month, "day": 15}))
    return b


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
    """
    out = []
    for w, group in transit.groupby("Pwave"):
        ids = person.loc[person["Pwave"] == w, ["OPID", f"H{w:02d}HHID"]]
        group = group.merge(ids, on="OPID", how="left").rename(columns={f"H{w:02d}HHID": "hhid"})
        nxt = (household[household["Hwave"] == w + 1]
               .dropna(subset=[f"H00HHID{w:02d}"])
               .drop_duplicates(f"H00HHID{w:02d}")
               .set_index(f"H00HHID{w:02d}"))
        found = group["hhid"].isin(nxt.index).to_numpy()
        roster = nxt.reindex(group["hhid"])
        pids = roster[[f"O01ID01C{i}" for i in ROSTER_SLOTS]].to_numpy()
        match = pids == group["OPID"].to_numpy()[:, None]
        in_roster = match.any(axis=1)
        slot = np.where(in_roster, match.argmax(axis=1) + 1, 0)
        status, reason = [], []
        for row, s in zip(roster.itertuples(index=False), slot):
            row = row._asdict()
            st = row[f"H01LT02C{s}"] if s else np.nan
            if st == 2:
                rs = row[f"H01LA02C{s}"]
            elif st == 3 and s in MOVED_OUT_SUFFIX:
                rs = row[f"H01MO03{MOVED_OUT_SUFFIX[s]}"]
            else:
                rs = np.nan
            status.append(st)
            reason.append(rs)
        out.append(group.assign(household_found=found, in_roster=in_roster,
                                slot=slot, status=status, reason=reason))
    return pd.concat(out, ignore_index=True).drop(columns="hhid")


def roster_columns():
    """Household columns needed by `roster_status`."""
    return (["Hwave", *[f"H00HHID{w:02d}" for w in WAVES]]
            + [f"O01ID01C{i}" for i in ROSTER_SLOTS]
            + [f"H01LT02C{i}" for i in ROSTER_SLOTS]
            + [f"H01LA02C{i}" for i in ROSTER_SLOTS]
            + [f"H01MO03{s}" for s in MOVED_OUT_SUFFIX.values()])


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
