"""Camins del projecte, calculats des de la ubicació d'aquest fitxer.

Així funcionen igual a qualsevol ordinador i des de qualsevol carpeta
(per exemple, des d'un notebook dins de `notebooks/`).
"""

from pathlib import Path

# Arrel del repositori: src/wmp/paths.py -> tres nivells amunt
ROOT = Path(__file__).resolve().parents[2]

DATA = ROOT / "data"
RAW = DATA / "raw"
RAW_KLOWF = RAW / "klowf"
RAW_OECD = RAW / "oecd"
INTERIM = DATA / "interim"
PROCESSED = DATA / "processed"
PROCESSED_KLOWF = PROCESSED / "klowf"
PROCESSED_OECD = PROCESSED / "oecd"

REPORTS = ROOT / "reports"
FIGURES = REPORTS / "figures"
TABLES = REPORTS / "tables"

# Fitxers KLoWF (onades 1-10), tal com surten dels zips de KWDI
PERSON_SAV = RAW_KLOWF / "klowf_01_10_p_E_spss" / "klowf_01_10_p_L_E.sav"
HOUSEHOLD_SAV = RAW_KLOWF / "klowf_01_10_h_E_spss" / "klowf_01_10_h_L_E.sav"
PERSON_CODEBOOK = RAW_KLOWF / "klowf_p_01-10_codebook_260612.xlsx"
HOUSEHOLD_CODEBOOK = RAW_KLOWF / "klowf_h_01-10_codebook_260612.xlsx"
