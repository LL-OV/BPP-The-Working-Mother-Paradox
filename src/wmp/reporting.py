"""Rules for published KLoWF results, shared by the notebooks: small cells and verdicts.

Small cells (D-018): a count of 1-9 is shown as "<10" (0 stays 0: none, or not asked), and a
share is hidden when it would reveal such a count, that is, when its events, its non-events or
its base number 1-9. There is no secondary suppression: a hidden count that can be worked out by
subtracting two published ones stays as it is.

Verdicts (D-027): each primary estimate is compared with a threshold; a piece with two estimates
combines them; the overall verdict combines the pieces H1, H2, H4 and H5 (H3 is described apart).
"""

import pandas as pd

MIN_CELL = 10
HIDDEN = f"<{MIN_CELL}"
HOLDS, CONTRADICTS, INCONCLUSIVE = "holds", "contradicts", "inconclusive"
CONTRADICTED = "contradicted"   # a piece (D-027 wording); an estimate "contradicts"
OVERALL_PIECES = ["H2", "H4", "H5"]   # H1 plus at least two of these hold: support
SUPPORT, CONTRADICTION, PARTIAL_EVIDENCE = ("support at the individual level", "contradiction",
                                            "partial evidence")   # overall verdict


def is_small(counts):
    """True for counts of 1-9 (a Series, DataFrame or number); missing counts are not small."""
    small = (counts > 0) & (counts < MIN_CELL)
    return small.fillna(False).astype(bool) if hasattr(small, "fillna") else bool(small)


def mask_small(counts):
    """Counts with 1-9 shown as "<10" (D-018)."""
    return counts.astype(object).mask(is_small(counts), HIDDEN)


def count_text(n):
    """A count for printed text: "<10" for 1-9, else with thousands separators."""
    return HIDDEN if is_small(n) else f"{n:,}"


def mask_small_shares(shares, events, base, decimals=1):
    """Shares rounded to `decimals`, shown as "<10" where the events, the non-events
    (`base` - `events`) or the base number 1-9: any of them would reveal a small count."""
    hide = is_small(events) | is_small(base - events) | is_small(base)
    return shares.round(decimals).astype(object).mask(hide, HIDDEN)


def verdict(ci_low, ci_high, threshold, predicted):
    """D-027 verdict of one estimate: "holds" if its 95% CI is entirely on the `predicted` side
    ("above" or "below") of the threshold, "contradicts" if entirely on the other side, and
    "inconclusive" if it includes the threshold. An estimate not fitted (power rule) is
    inconclusive: pass missing bounds."""
    if predicted not in ("above", "below"):
        raise ValueError(f"`predicted` is 'above' or 'below', not {predicted!r}")
    if pd.isna(ci_low) or pd.isna(ci_high):
        return INCONCLUSIVE
    above, below = ci_low > threshold, ci_high < threshold
    expected, opposite = (above, below) if predicted == "above" else (below, above)
    return HOLDS if expected else CONTRADICTS if opposite else INCONCLUSIVE


def piece_verdict(verdicts):
    """D-027 verdict of a piece from the verdicts of its estimates (one or two): it holds if at
    least one holds and none contradicts; it is contradicted if at least one contradicts and none
    holds; otherwise it is inconclusive."""
    verdicts = list(verdicts)
    if HOLDS in verdicts and CONTRADICTS not in verdicts:
        return HOLDS
    if CONTRADICTS in verdicts and HOLDS not in verdicts:
        return CONTRADICTED
    return INCONCLUSIVE


def overall_verdict(pieces, h1_contradicted_robustly):
    """D-027 overall verdict from the piece verdicts (a mapping such as {"H1": "holds", ...}):
    support at the individual level if H1 holds and at least two of H2, H4 and H5 hold;
    contradiction if H1 is contradicted robustly (main, logit and unweighted estimates); partial
    evidence otherwise. H3 is not used."""
    if pieces["H1"] == HOLDS and sum(pieces[p] == HOLDS for p in OVERALL_PIECES) >= 2:
        return SUPPORT
    if h1_contradicted_robustly:
        return CONTRADICTION
    return PARTIAL_EVIDENCE
