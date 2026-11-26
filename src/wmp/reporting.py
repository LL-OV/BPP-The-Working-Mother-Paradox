"""Rules for published KLoWF results, shared by the notebooks: small cells.

Small cells (D-018): a count of 1-9 is shown as "<10" (0 stays 0: none, or not asked), and a
share is hidden when it would reveal such a count, that is, when its events, its non-events or
its base number 1-9. There is no secondary suppression: a hidden count that can be worked out by
subtracting two published ones stays as it is.
"""

MIN_CELL = 10
HIDDEN = f"<{MIN_CELL}"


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
