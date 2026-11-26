# BPP-The-Working-Mother-Paradox
University project for the course "Basic Programming & Practice" at Inha University.

This repository contains the code and data needed to reproduce the analysis.

## Project structure

```
data/
  raw/klowf/        KLoWF downloads + codebook (not in git, KWDI licence)
  raw/oecd/         OECD CSV downloads
  interim/          intermediate files (not in git)
  processed/        clean tables (processed/klowf/ not in git)
docs/               shared documentation
notebooks/          exploration and charts (NN_<topic>.ipynb)
reports/            final figures and tables
src/wmp/            reusable Python code
```

## Setup

```
py -m pip install -r requirements.txt
py -m pip install -e .
```

The second command makes `src/wmp` importable from any notebook (`from wmp.paths import PERSON_SAV`).
Download the KLoWF files from KWDI and unzip them into `data/raw/klowf/` (see `docs/datasets/klowf_overview.md`).

The clean KLoWF woman × wave panel (`data/processed/klowf/klowf_panel.parquet`) is not in the
repository, because it is licensed person-level data: run `notebooks/klowf/04_klowf_panel.ipynb` to
build it on your computer. The same goes for the mechanisms table (husband, grandparents,
intentions, childcare; `klowf_mechanisms.parquet`), built by `notebooks/klowf/03_klowf_mechanisms.ipynb`,
and the dated births (`klowf_births.parquet`), built by `notebooks/klowf/06_klowf_fertility_models.ipynb`.
Why they are not shared and the steps to rebuild them are in `docs/datasets/klowf_overview.md`
(section 10).

## Student Names and ID Numbers:
- Keyvan Goddard (12264787)
- Laia Lishuang Orús Vázquez (12264626)
- Choi Lisa (12230347)
- Polotov Arlen (12235632)
- Kurmanbekova Aizat (12235576)


# 1. Title of the Project
The Working Mother Paradox: Female Employment and Fertility in the OECD (The Case of South Korea)
# 2. Introduction and Project Overview
This project addresses a critical demographic and socio-economic paradox: why does high female labor force participation lead to a drastic collapse in fertility rates in some countries (such as South Korea), while these two factors successfully coexist in others (such as Scandinavian countries)?

A very low birth rate affects a country’s future workforce, its economy and its welfare system. Knowing why some countries manage to combine work and family better than others can help explain South Korea’s situation. 

We will use Python to collect, clean, combine and analyze data from the OECD. We will not study only one country. Instead, we will work with data from all 38 OECD countries over the last 20–30 years. South Korea will be our main example of an extreme case, and the Scandinavian countries will act as benchmarks.

We will use OECD data on fertility rates, women’s employment, working hours, the gender wage gap, university education and government spending on childcare. We expect to show that women working does not, by itself, lead to low birth rates. The problem appears when working women also face very long working hours, large wage gaps and little childcare support and that turn female employment into a barrier to childbirth.


DATASET:
- KLoWF: https://gsis.kwdi.re.kr/klowf/portal/eng/dataSet/rdssFileEngListPage.do