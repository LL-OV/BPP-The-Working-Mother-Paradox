"""Missing years in a wide country table (years as index, one column per country)."""

LONG_GAP = 6


def longest_gap(values):
    """Longest run of consecutive missing years in one country."""
    count = 0
    longest = 0
    for missing in values.isnull():
        if missing:
            count = count + 1
        else:
            count = 0
        longest = max(longest, count)
    return longest


def fill_short_gaps(wide):
    """Fill the gaps of each country, except those of LONG_GAP years or more.

    Between two values: linear interpolation. At the end: the last value is repeated. At the
    start: the first value is repeated, only in countries without a long gap. In the OECD files
    every long gap is at the start of a series (or is the whole series, for a country without
    data); a long gap anywhere else raises an error.
    """
    gaps = wide.apply(longest_gap)
    filled = wide.interpolate()
    short = gaps[gaps < LONG_GAP].index
    filled[short] = filled[short].bfill()
    left = filled.isnull().sum()
    if (left[gaps >= LONG_GAP] != gaps[gaps >= LONG_GAP]).any():
        raise ValueError("a long gap is not at the start of its series")
    return filled


def fill_long_gaps(filled):
    """Fill what `fill_short_gaps` leaves empty, using the average of the complete countries.

    Each country keeps the difference from that average that it has in its first real year. A
    country without any value stays empty.
    """
    complete = filled.columns[filled.isnull().sum() == 0]
    average = filled[complete].mean(axis=1)
    result = filled.copy()
    for country in filled.columns:
        difference = filled[country] - average
        difference = difference.bfill()
        result[country] = filled[country].fillna(average + difference)
    return result
