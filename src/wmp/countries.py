"""Names of the 38 OECD member countries, keyed by ISO 3166 alpha-3 code.

The OECD SDMX downloads in `data/raw/oecd/` only carry the codes (`REF_AREA`): their label
columns are empty. These names are the OECD's own `Reference area` labels, taken from the
earlier education download (the file `FEMALE-EDUCATION-RATE-OECD-1996-2025.csv`, replaced in
commit `b6132af`), so they match the names used on the OECD Data Explorer (e.g. "Korea",
"Türkiye", "Slovak Republic").
"""

OECD_COUNTRIES = {
    "AUS": "Australia",
    "AUT": "Austria",
    "BEL": "Belgium",
    "CAN": "Canada",
    "CHE": "Switzerland",
    "CHL": "Chile",
    "COL": "Colombia",
    "CRI": "Costa Rica",
    "CZE": "Czechia",
    "DEU": "Germany",
    "DNK": "Denmark",
    "ESP": "Spain",
    "EST": "Estonia",
    "FIN": "Finland",
    "FRA": "France",
    "GBR": "United Kingdom",
    "GRC": "Greece",
    "HUN": "Hungary",
    "IRL": "Ireland",
    "ISL": "Iceland",
    "ISR": "Israel",
    "ITA": "Italy",
    "JPN": "Japan",
    "KOR": "Korea",
    "LTU": "Lithuania",
    "LUX": "Luxembourg",
    "LVA": "Latvia",
    "MEX": "Mexico",
    "NLD": "Netherlands",
    "NOR": "Norway",
    "NZL": "New Zealand",
    "POL": "Poland",
    "PRT": "Portugal",
    "SVK": "Slovak Republic",
    "SVN": "Slovenia",
    "SWE": "Sweden",
    "TUR": "Türkiye",
    "USA": "United States",
}
