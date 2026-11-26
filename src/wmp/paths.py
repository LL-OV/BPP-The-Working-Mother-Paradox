"""Project paths, computed from the location of this file.

This way they work the same on any computer and from any folder
(for example, from a notebook inside `notebooks/`).
"""

from pathlib import Path

# Repository root: src/wmp/paths.py -> three levels up
ROOT = Path(__file__).resolve().parents[2]

DATA = ROOT / "data"
RAW = DATA / "raw"
RAW_KLOWF = RAW / "klowf"
RAW_OECD = RAW / "oecd"
RAW_WORLDBANK = RAW / "worldbank"
RAW_FAMILY_DB = RAW / "family_database"
EXTERNAL = DATA / "external"
INTERIM = DATA / "interim"
PROCESSED = DATA / "processed"
PROCESSED_KLOWF = PROCESSED / "klowf"
PROCESSED_OECD = PROCESSED / "oecd"
CLEANED_OECD = PROCESSED_OECD / "cleaned_tables"
OECD_MERGED = PROCESSED_OECD / "oecd_merged.csv"

REPORTS = ROOT / "reports"
FIGURES = REPORTS / "figures"
TABLES = REPORTS / "tables"

# KLoWF files (waves 1-10), as they come out of the KWDI zips
PERSON_SAV = RAW_KLOWF / "klowf_01_10_p_E_spss" / "klowf_01_10_p_L_E.sav"
HOUSEHOLD_SAV = RAW_KLOWF / "klowf_01_10_h_E_spss" / "klowf_01_10_h_L_E.sav"
PERSON_CODEBOOK = RAW_KLOWF / "klowf_p_01-10_codebook_260612.xlsx"
HOUSEHOLD_CODEBOOK = RAW_KLOWF / "klowf_h_01-10_codebook_260612.xlsx"

# KLoWF history files (waves 1-8, 2022 release), as they come out of the KWDI zips
BIRTH_HISTORY_SAV = (RAW_KLOWF / "KLOWF_birth_history_01-08(220419)_eng_SPSS"
                     / "KLOWF_birth_history_01-08(220419)_EN.sav")
JOB_HISTORY_DTA = (RAW_KLOWF / "KLoWF_08_job history(220422)_eng_STATA"
                   / "KLoWF_08_job history(220422)_eng_STATA.dta")

# Clean woman x wave panel built by `wmp.klowf.build_panel` (git-ignored: derived microdata)
KLOWF_PANEL = PROCESSED_KLOWF / "klowf_panel.parquet"
# Woman x wave mechanism variables built by `wmp.klowf.build_mechanisms` (same key, git-ignored)
KLOWF_MECHANISMS = PROCESSED_KLOWF / "klowf_mechanisms.parquet"
# One row per dated birth, built by `wmp.klowf.build_births` (git-ignored)
KLOWF_BIRTHS = PROCESSED_KLOWF / "klowf_births.parquet"
