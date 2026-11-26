# Decision log

Record of the decisions that shape this project: data, method, repository structure and conventions.
Add an entry whenever the team (or an AI tool on its behalf) makes such a decision; implementation
details do not belong here. Use the next free `D-NNN`, add new entries at the bottom and never delete
one: if a decision is replaced, set its status to `Superseded by D-NNN` and link the new entry back to it.

**Status values:** `Proposed` (suggested, not yet agreed by the team), `Accepted`, `Superseded by D-NNN`.

## Index

| ID | Decision | Status | Date |
|---|---|---|---|
| [D-001](#d-001--study-all-38-oecd-countries-with-korea-as-the-extreme-case) | Study all 38 OECD countries, with Korea as the extreme case | Accepted | 2026-10-28 |
| [D-002](#d-002--agentsmd-is-the-single-source-of-rules-for-ai-tools) | `AGENTS.md` is the single source of rules for AI tools | Accepted | 2026-10-28 |
| [D-003](#d-003--type-only-conventional-commits-subject-line-only) | Type-only Conventional Commits, subject line only | Accepted | 2026-10-28 |
| [D-004](#d-004--pinned-requirements-and-an-editable-wmp-package) | Pinned requirements and an editable `wmp` package | Accepted | 2026-10-28 |
| [D-005](#d-005--klowf-data-is-never-committed) | KLoWF data is never committed | Accepted | 2026-11-08 |
| [D-006](#d-006--claude-and-project-are-personal-folders) | `.claude/` and `project/` are personal folders | Accepted | 2026-11-08 |
| [D-007](#d-007--data-folders-by-stage-and-source) | Data folders by stage and source | Accepted | 2026-11-08 |
| [D-008](#d-008--all-paths-live-in-srcwmppathspy) | All paths live in `src/wmp/paths.py` | Accepted | 2026-11-08 |
| [D-009](#d-009--rename-the-klowf-codebooks) | Rename the KLoWF codebooks | Accepted | 2026-11-08 |
| [D-010](#d-010--everything-in-the-repository-is-in-english) | Everything in the repository is in English | Accepted | 2026-11-08 |
| [D-011](#d-011--notebooks-are-named-nn_topicipynb) | Notebooks are named `NN_<topic>.ipynb` | Accepted | 2026-11-08 |
| [D-012](#d-012--read-the-klowf-sav-with-pyreadstat-and-a-column-subset) | Read the KLoWF `.sav` with `pyreadstat` and a column subset | Accepted | 2026-11-08 |
| [D-013](#d-013--use-the-unbalanced-klowf-panel-with-survey-weights) | Use the unbalanced KLoWF panel with survey weights | Accepted | 2026-11-08 |
| [D-014](#d-014--define-panel-exits-as-transitions-and-classify-them-with-the-next-household-roster) | Define panel exits as transitions and classify them with the next household roster | Accepted | 2026-11-11 |
| [D-015](#d-015--figures-in-one-svg-folder-per-notebook-committed-to-git) | Figures in one SVG folder per notebook, committed to git | Accepted | 2026-11-12 |
| [D-016](#d-016--use-the-stata-version-of-the-klowf-job-history) | Use the STATA version of the KLoWF job history | Accepted | 2026-11-11 |
| [D-017](#d-017--clean-oecd-education-table-wide-no-imputation-status-per-value) | Clean OECD education table: wide, no imputation, status per value | Superseded by D-022 | 2026-11-15 |
| [D-018](#d-018--one-clean-klowf-woman--wave-panel-saved-as-parquet) | One clean KLoWF woman × wave panel, saved as Parquet | Accepted | 2026-11-15 |
| [D-019](#d-019--children-ever-born-from-the-birth-history-extended-with-births-reported-each-wave) | Children ever born from the birth history, extended with births reported each wave | Superseded by D-025 | 2026-11-15 |
| [D-020](#d-020--family-type-and-household-size-follow-the-klowf-household-member-definition) | Family type and household size follow the KLoWF household-member definition | Accepted | 2026-11-15 |
| [D-021](#d-021--clean-oecd-gdp-table-long-status-per-value-one-extrapolated-gap) | Clean OECD GDP table: long, status per value, one extrapolated gap | Accepted | 2026-11-18 |
| [D-022](#d-022--clean-oecd-education-table-tertiary-share-by-age-group) | Clean OECD education table: tertiary share by age group | Accepted | 2026-11-20 |
| [D-023](#d-023--weekly-hours-one-raw-file-for-the-37-country-and-the-usa-downloads) | Weekly hours: one raw file for the 37-country and the USA downloads | Accepted | 2026-11-21 |
| [D-024](#d-024--oecd-clean-tables-four-columns-one-series-per-file-short-gaps-filled) | OECD clean tables: four columns, one series per file, short gaps filled | Proposed | 2026-11-23 |
| [D-025](#d-025--reported-births-pregnancies-without-a-live-birth-count-as-zero) | Reported births: pregnancies without a live birth count as zero | Accepted | 2026-11-23 |
| [D-026](#d-026--klowf-fertility-analysis-hypothesis-map-written-before-the-results) | KLoWF fertility analysis: hypothesis map written before the results | Accepted | 2026-11-24 |
| [D-027](#d-027--klowf-fertility-analysis-primary-estimates-and-verdict-rules) | KLoWF fertility analysis: primary estimates and verdict rules | Accepted | 2026-11-24 |
| [D-028](#d-028--quit-reasons-four-families-read-from-every-job-question) | Quit reasons: four families read from every job question | Accepted | 2026-11-26 |

---

## D-001 — Study all 38 OECD countries, with Korea as the extreme case

- **Date:** 2026-10-28
- **Status:** Accepted
- **Context:** In South Korea rising female employment comes with a drastic fall in fertility, while in the Nordic countries the two coexist. A single-country study cannot show what makes the difference.
- **Decision:** Use OECD data for all 38 member countries over the last 20–30 years. South Korea is the main (extreme) case and the Nordic countries are the benchmark. Indicators: fertility rate, female employment, working hours, gender wage gap, university education and public childcare spending.
- **Consequences:** Every OECD indicator must be collected as a country × year table covering all 38 countries. KLoWF adds individual-level detail for Korea only.
- **Source:** `README.md` (sections 1–2).

## D-002 — `AGENTS.md` is the single source of rules for AI tools

- **Date:** 2026-10-28 (consolidated on 2026-11-08)
- **Status:** Accepted
- **Context:** Team members use different AI tools (Claude, Copilot, Codex…), and each had its own guidance file (`d44e868`, `c5b750d`), so the same rule had to be kept in several places.
- **Decision:** Shared rules (structure, data rules, commit format) live only in `AGENTS.md`. Tool-specific files only point to it.
- **Consequences:** Any rule change is made in `AGENTS.md`, never in a tool-specific file.
- **Source:** commits `eeba415`, `c3f2d0c`.

## D-003 — Type-only Conventional Commits, subject line only

- **Date:** 2026-10-28
- **Status:** Accepted
- **Context:** Five people commit to the same repository; history must stay readable and each commit revertible on its own.
- **Decision:** `<type>: <subject>` with types `feat`, `fix`, `docs`, `refactor`, `test`, `chore`, `data`. No scope, imperative subject of 50 characters or fewer, no body, no footer, no trailers. One commit, one reason to change.
- **Consequences:** Changes with two reasons are split into two commits. AI tools never commit without the user's approval.
- **Source:** commit `eeba415`, `AGENTS.md` → Commit messages.

## D-004 — Pinned requirements and an editable `wmp` package

- **Date:** 2026-10-28 (package added on 2026-11-08)
- **Status:** Accepted
- **Context:** Everyone must get the same results on their own computer, and notebooks need to import shared code without path hacks.
- **Decision:** Exact versions are pinned in `requirements.txt` and installed with pip. The reusable code in `src/wmp/` is installed in editable mode (`py -m pip install -e .`, configured in `pyproject.toml`).
- **Consequences:** A new dependency is added to `requirements.txt` with an exact version. Notebooks import with `from wmp... import ...`.
- **Source:** commits `24c3130`, `5e82251`; `README.md` → Setup.

## D-005 — KLoWF data is never committed

- **Date:** 2026-11-08
- **Status:** Accepted
- **Context:** KLoWF microdata and its codebook are distributed by KWDI under data-use terms that forbid redistribution.
- **Decision:** Raw KLoWF files, the codebook and any person-level data derived from them stay out of git (`data/raw/klowf/`, `data/interim/`, `data/processed/klowf/`, and `*.sav` / `*.zip` as a safety net). Notebooks may only show aggregates.
- **Consequences:** Each member downloads KLoWF from KWDI. Results from KLoWF must be reproducible from the raw files instead of shared as data.
- **Source:** commit `a1d0750`, `.gitignore`.

## D-006 — `.claude/` and `project/` are personal folders

- **Date:** 2026-11-08
- **Status:** Accepted
- **Context:** Some members keep personal notes and tool configuration that are not useful to the rest of the team.
- **Decision:** `.claude/` and `project/` are git-ignored. Documentation the team needs goes in `docs/`; shared rules go in `AGENTS.md`.
- **Consequences:** Nothing in those folders can be referenced as shared documentation.
- **Source:** commit `a1d0750`, `.gitignore`.

## D-007 — Data folders by stage and source

- **Date:** 2026-11-08
- **Status:** Accepted
- **Context:** OECD CSVs and KLoWF files were mixed in `data/raw/`, and there was no place for intermediate or clean data.
- **Decision:** `data/raw/<source>/` (untouched downloads, never edited in place), `data/interim/` (intermediate files, git-ignored) and `data/processed/<source>/` (clean tables ready for analysis).
- **Consequences:** Every transformation reads from `raw/` and writes to `interim/` or `processed/`, so it can be rerun from scratch.
- **Source:** commit `b4edffa`, `AGENTS.md` → Project structure.

## D-008 — All paths live in `src/wmp/paths.py`

- **Date:** 2026-11-08
- **Status:** Accepted
- **Context:** Hard-coded relative paths break when a notebook runs from another folder or another computer.
- **Decision:** Project paths are computed once, from the location of `src/wmp/paths.py`, and imported everywhere else (e.g. `from wmp.paths import PERSON_SAV`).
- **Consequences:** A new data file gets a constant in `paths.py` instead of a path written inside a notebook.
- **Source:** commit `5e82251`, `src/wmp/paths.py`.

## D-009 — Rename the KLoWF codebooks

- **Date:** 2026-11-08
- **Status:** Accepted
- **Context:** KWDI ships the codebooks as `(codebook) klowf_p_01-10(260612).xlsx` and `(codebook) klowf_h_01-10(260612).xlsx`; spaces and brackets are awkward in code and shells.
- **Decision:** Rename them to `klowf_p_01-10_codebook_260612.xlsx` and `klowf_h_01-10_codebook_260612.xlsx`. The `.sav` folders keep the names they have in the KWDI zips.
- **Consequences:** Each member renames the codebooks after downloading them, otherwise `PERSON_CODEBOOK` / `HOUSEHOLD_CODEBOOK` in `paths.py` do not match.
- **Source:** `docs/datasets/klowf_overview.md`, `src/wmp/paths.py`.

## D-010 — Everything in the repository is in English

- **Date:** 2026-11-08
- **Status:** Accepted
- **Context:** The earlier rule (identifiers in English, comments and docstrings in Catalan) left text that most of the team could not read.
- **Decision:** Code identifiers, file names, comments, docstrings, notebook text and documentation are all in English. This replaces the earlier rule, which had no entry of its own.
- **Consequences:** Existing Catalan comments were translated (commit `8b3a0ff`).
- **Source:** commit `7b00f49`, `AGENTS.md` → Conventions.

## D-011 — Notebooks are named `NN_<topic>.ipynb`

- **Date:** 2026-11-08
- **Status:** Accepted
- **Context:** The earlier rule (`NN_<author>_<topic>.ipynb`, one owner per notebook) tied each notebook to one owner, so others could not work on it.
- **Decision:** Notebooks are named by number and topic only, e.g. `01_klowf_balanced_panel.ipynb`. Reusable logic moves to `src/wmp/`. This replaces the earlier rule, which had no entry of its own.
- **Consequences:** Anyone can edit any notebook; authorship is visible in the git history.
- **Source:** commit `1f84097`, `AGENTS.md` → Project structure.

## D-012 — Read the KLoWF `.sav` with `pyreadstat` and a column subset

- **Date:** 2026-11-08
- **Status:** Accepted
- **Context:** The KLoWF person file is 4.7 GB with 2,584 columns; loading it whole is slow and memory-hungry.
- **Decision:** Read it with `pyreadstat.read_sav(..., usecols=[...])`, loading only the columns each analysis needs. The codes `-9` (don't know / no response) and `-8` (refused) are converted to missing values.
- **Consequences:** `pyreadstat` is pinned in `requirements.txt`. Each analysis declares its column list explicitly.
- **Source:** commit `1ab2c82`, `notebooks/klowf/01_klowf_balanced_panel.ipynb` (section 1).

## D-013 — Use the unbalanced KLoWF panel with survey weights

- **Date:** 2026-11-08
- **Status:** Accepted
- **Context:** Only 4,752 of 15,319 women (31%) answer all 10 waves. Keeping only them would remove the whole additional panel, over-represent older and married women, and overstate employment by about 8 percentage points in waves 1–5. Only 684 women of childbearing age (19–49) would remain by wave 10.
- **Decision:** Keep all women (unbalanced panel). Weight cross-sections with `PweiC` (waves 1–5) or `PweiCA` (waves 6–10, both panels), and use `PweiL` for longitudinal analyses. Each analysis requires only the waves it needs. The balanced panel is used only as a robustness check.
- **Consequences:** Every KLoWF result states which weight and which waves it uses, and the main result is rerun on the balanced panel.
- **Correction (2026-11-23):** the "about 8 percentage points" in the context compared the weighted full sample with the unweighted balanced panel, mixing two effects. Compared like for like (both unweighted), the balanced panel overstates employment by 4.5–6.4 points in waves 1–5 (selection); the weights lower the full-sample rate by a further 2–4 points. The decision stands. Evidence: `notebooks/klowf/01_klowf_balanced_panel.ipynb`, section 6.1.
- **Note (2026-11-23):** the cross-sectional weights change between waves 2–3 and 4–5: weighted series step there while unweighted ones stay flat (wave 5: the total of the weights rises by 7.7% and younger women get more weight). A weighted change across those waves is not read as real change; pooled analyses use wave fixed effects and also show the main results unweighted. Evidence: `notebooks/klowf/04_klowf_panel.ipynb`, section 4.2.
- **Source:** `notebooks/klowf/01_klowf_balanced_panel.ipynb` (section 9, Verdict).

## D-014 — Define panel exits as transitions and classify them with the next household roster

- **Date:** 2026-11-11
- **Status:** Accepted
- **Context:** KLoWF has no variable that says why a woman leaves the survey, but the household roster of the next wave records what happened to each member.
- **Decision:** An exit is a transition: the woman answers wave `w` and not `w+1` (w = 1–9; permanent if she never answers again). Each exit is classified with the roster of wave `w+1`: household not surveyed, lives there but not interviewed, temporarily apart, moved out (with reason) or died (`H01LT02C*`, `H01LA02C*`, `H01MO03*`). The helpers live in `src/wmp/klowf.py`.
- **Consequences:** Attrition analyses use these definitions (`transitions`, `roster_status`). For 88% of the exits (lost household or not interviewed) the reason stays unknown.
- **Source:** `notebooks/klowf/02_klowf_attrition.ipynb`.
- **Correction (2026-11-26, audit of the KLoWF pipeline):** a household that split between `w` and `w+1` has several wave-`w+1` rows with the same wave-`w` ID, and only the first one in the file was searched. She is now looked up in all of them, and the one used is one that lists her as a member (lives there or temporarily apart), then one that lists her at all, then the first in the file (`wmp.klowf.roster_status`). This affects 546 transitions. Of the 540 women who stay, 279 were either not found or listed as moved out in the other household; the women who stay listed as living there go from 99.37% to 99.75%. Of the 8,879 exits, 4 change class: 3 from "not in the roster" to "moved out" and 1 to "lives there, not interviewed".

## D-015 — Figures in one SVG folder per notebook, committed to git

- **Date:** 2026-11-12
- **Status:** Accepted
- **Context:** Notebook charts were only visible inside the executed notebook, and running the KLoWF notebooks needs the licensed raw files and several minutes.
- **Decision:** Each notebook saves its figures in `reports/figures/<notebook name>/` (e.g. `reports/figures/02_klowf_attrition/`), as SVG, with `wmp.plots.save_figure`, and the figures are committed. They only show aggregates. The SVG output is deterministic (no date, fixed ids), so a figure only changes in git when its data changes.
- **Consequences:** The team and the report can use the figures without running the notebooks. Charts share the style and palette in `src/wmp/plots.py`.
- **Source:** `AGENTS.md` → Project structure, `notebooks/klowf/02_klowf_attrition.ipynb`.

## D-016 — Use the STATA version of the KLoWF job history

- **Date:** 2026-11-11
- **Status:** Accepted
- **Context:** KWDI offers the job history (waves 1–8, 2022 release) in SPSS and STATA formats. The SPSS download failed, so the `.sav` version could not be obtained.
- **Decision:** Use the STATA file `KLoWF_08_job history(220422)_eng_STATA.dta`, read with `pyreadstat.read_dta`. All other KLoWF files stay `.sav`.
- **Consequences:** `paths.py` exposes it as `JOB_HISTORY_DTA` (not `_SAV`), and each member must download the STATA zip. Its value labels are in Korean, so the codes in use must be translated. The D-012 rules (column subset, -9/-8 converted to missing values) still apply.
- **Source:** commit `e91dc33`, `docs/datasets/klowf_overview.md` (Job history).

## D-017 — Clean OECD education table: wide, no imputation, status per value

- **Date:** 2026-11-15
- **Status:** Superseded by D-022
- **Context:** The OECD female educational attainment file is SDMX long format with 502 gaps out of 3,510 cells, a status flag that does not always match the gaps, about a third of the values flagged as series breaks, and the OECD aggregate mixed with the countries.
- **Decision:** One row per country-year for the 38 member countries (aggregate removed), one column per education level, and one `<level>_status` column (`normal`, `break`, `other_category`, `missing`, `confidential`, `no_row`). Gaps stay NaN: no interpolation and no value derived from the other levels. Japan 2025 upper secondary, which already adds up to 100 with tertiary, is flagged `other_category`.
- **Consequences:** `data/processed/oecd/oecd_female_education_attainment_1996_2025.csv` holds every published value unchanged. Analyses filter by the status columns (e.g. exclude `break` years for trends), and any imputation is an explicit, separate decision.
- **Source:** `notebooks/oecd/old_notes/03_oecd_female_education_cleaning.ipynb`, `docs/datasets/oecd_female_education_rate_overview.md`.

## D-018 — One clean KLoWF woman × wave panel, saved as Parquet

- **Date:** 2026-11-15
- **Status:** Accepted
- **Context:** Each notebook read and cleaned its own columns from the four KLoWF files (5.3 GB). Merging every column of every file would give a multi-GB table, mostly empty, and the files have different units (woman, household, birth, job).
- **Decision:** `wmp.klowf.build_panel()` builds one row per woman and wave (89,680 rows, 22 columns: keys, context, weights and the six analysis parameters) from the person file, household file and birth history. It is saved as `data/processed/klowf/klowf_panel.parquet` (`KLOWF_PANEL`, about 2.5 MB); `pyarrow` is added to `requirements.txt`.
- **Consequences:** Later KLoWF analyses start from the panel instead of the raw files. It is person-level data: git-ignored like the rest of `data/processed/klowf/` (D-005), with `*.parquet` ignored as a safety net. Published tables hide shares based on fewer than 10 women.
- **Source:** `notebooks/klowf/04_klowf_panel.ipynb`, `docs/datasets/klowf_overview.md` (section 10).
- **Correction (2026-11-26):** the small-cell rule, as every KLoWF notebook applies it (`wmp.reporting`). A count of 1–9 is shown as "<10" (0 stays 0). A share is also hidden when its events, its non-events or its base number 1–9, because any of them would reveal such a count. There is no secondary suppression: a published count stays even if a hidden one can be worked out by subtracting two published counts.

## D-019 — Children ever born from the birth history, extended with births reported each wave

- **Date:** 2026-11-15
- **Status:** Superseded by [D-025](#d-025--reported-births-pregnancies-without-a-live-birth-count-as-zero)
- **Context:** The birth history stops at wave 8. The created variable `PP15CN` (waves 7–10) differs from it in 13% of the rows, and adding up its increases between waves inflates the count (1.82 → 2.04 children in two waves for women aged 54 on average).
- **Decision:** Waves 1–8: births in the birth history dated on or before the interview. Waves 9–10: the previous count plus the births reported since the last interview (`P15PG01`, `PP15PG02`), which match the birth-history increase in 99.9% of the cases in waves 2–8. At a woman's first interview (her first row, not `ROUNDF`) these questions give lifetime births. `PP15CN` is kept only for comparison.
- **Consequences:** `children` never decreases within a woman and is missing for 0.7% of rows. The count is a stock (all women, all ages), not a fertility rate.
- **Source:** `src/wmp/klowf.py` (`children_ever_born`), `notebooks/klowf/04_klowf_panel.ipynb` (sections 2–3).

## D-020 — Family type and household size follow the KLoWF household-member definition

- **Date:** 2026-11-15
- **Status:** Accepted
- **Context:** KLoWF has no family-type variable. `HH01HZ` (household size) counts the members who live in the household or temporarily live apart; counting only those living there differs in 11% of households and leaves 962 without a head.
- **Decision:** A household member lives there or temporarily apart (`H01LT02C*`/`D*` = 1 or 2), as in `HH01HZ`. Family type is derived from the members' relationship to the head (`HH01RHC*`, `HH01RHD*`), in this order: one person, extended family (any relative other than spouse and children), couple with children, couple only, single parent, other; non-relatives are ignored. Spousal arrangement: lives with spouse or apart (`P10LA01`), separated, no spouse.
- **Consequences:** Family type describes the woman's household seen from its head, so an adult daughter living with her widowed mother is in a "single parent" household. `household_coresident` keeps the count of members living there now.
- **Source:** `src/wmp/klowf.py` (`family_type`, `spousal_arrangement`), `docs/datasets/klowf_overview.md` (section 10).

---

## D-021 — Clean OECD GDP table: long, status per value, one extrapolated gap

- **Date:** 2026-11-18
- **Status:** Accepted
- **Context:** The GDP per capita download (USD, current prices, current PPPs) has 44 columns, of which 40 are empty or constant, and lacks one country-year (Costa Rica 2025, the last year of the series).
- **Decision:** Keep the fertility-table layout (`country_code`, `country`, `year`, `gdp_per_capita_usd_ppp`, `status_code`, `status_label`), keep every value including P/E/B flags, and fill Costa Rica 2025 by linear extrapolation of the 2023–2024 change, marked with the project-specific status `I` (*Imputed (linear extrapolation)*).
- **Consequences:** The table is complete (38 countries × 30 years). Analyses that must avoid imputed data filter out `status_code == "I"`.
- **Source:** `notebooks/oecd/old_notes/06_oecd_gdp_cleaning.ipynb`, `data/processed/oecd/oecd_gdp_per_capita_1996_2025.csv`.

## D-022 — Clean OECD education table: tertiary share by age group

- **Date:** 2026-11-20
- **Status:** Accepted
- **Context:** Replaces [D-017](#d-017--clean-oecd-education-table-wide-no-imputation-status-per-value). The new download of `05_tertiary_attainment_oecd.csv` has only the tertiary level, for women aged 25–34 and 25–64, no OECD aggregate and empty label columns. Its 25–64 values are identical to the earlier download.
- **Decision:** One row per country-year (38 × 30) with `country_code`, `country`, `year`, `tertiary_25_34`, `tertiary_25_64` and one `<column>_status` each (same statuses as D-017, without the Japan 2025 rule). Country names come from `wmp.countries.OECD_COUNTRIES` (the OECD's own labels). Gaps stay NaN: no interpolation, and no age group is derived from the other.
- **Consequences:** The clean table loses the two lower education levels and gains the 25–34 share, which describes women of childbearing age; the analysis chooses which age group to use. Key columns now match the other OECD clean tables (`country_code` + `year`). Other notebooks can reuse `wmp.countries` for downloads without labels.
- **Source:** `notebooks/oecd/old_notes/03_oecd_female_education_cleaning.ipynb`, `docs/datasets/oecd_female_education_rate_overview.md`.

## D-023 — Weekly hours: one raw file for the 37-country and the USA downloads

- **Date:** 2026-11-21
- **Status:** Accepted
- **Context:** Weekly hours (`03b`) came as two downloads of the same dataflow (`DF_AVG_USL_WK_WKD`) with the same 40 columns: 37 countries with `WORKER_STATUS=_T`, and the USA alone with `ICSE93_1` (employees), because the USA has no `_T` series. The team wants one file per dataset in `data/raw/oecd/`.
- **Decision:** Exception to the "raw files are untouched downloads" rule: the USA rows are appended unchanged (byte for byte, sorted by sex and year) to `03b_weekly_hours_oecd.csv`, and `03b_weekly_hours_usa_employees_oecd.csv` is deleted. `03a` (annual actual hours) is a different measure and stays a separate file.
- **Consequences:** `03b` covers 38/38 countries in one file; the USA rows are told apart by `WORKER_STATUS` and must be labelled "employees". The two original downloads remain in the git history. No other raw file is combined: gaps (e.g. Colombia's fertility) are filled from the World Bank in the cleaning phase.
- **Source:** commit `6ae58cc`, `data/README.md`.

## D-024 — OECD clean tables: four columns, one series per file, short gaps filled

- **Date:** 2026-11-23
- **Status:** Proposed
- **Context:** The clean OECD tables came from different downloads, with different columns and different rules for gaps.
- **Decision:** One CSV per series in `data/processed/oecd/cleaned_tables/` with `country_code`, `country`, `year` and the value, 1996–2025 (fertility to 2024, SOCX to 2023: last year in the file). Gaps are filled from the World Bank (it only has fertility). Other gaps of up to 5 years in a row: linear interpolation inside a series, nearest value repeated at its ends. Gaps of 6 years or more (weekly hours, wage gap, education; all at the start of a series) keep the country's difference from the average of the complete countries in its first real year. Gaps in leave entitlements stay NaN (Latvia, Lithuania, Slovenia 1996–2013), except Estonia 1996–2003, which repeats its 2004 value. The UK fertility values of 1.48 are treated as missing (wrong in the source). Canada is removed from weekly hours (only zeros in the source). All of them are merged in `data/processed/oecd/oecd_merged.csv` (outer join on country and year). Education: only women aged 25–64. Leave entitlements: the three indicators of the old table. Korea, Colombia, Costa Rica and Türkiye are removed from every clean table (34 countries; weekly hours 33).
- **Consequences:** Filled values have no flag, unlike D-021 and D-022, and SOCX 2022–2023 are mostly repeated values. Weekly hours do not mark the USA rows (employees only). The earlier clean tables are in `data/processed/oecd/old data/`; the older notebooks and `wmp.fertility` still write to `data/processed/oecd/`. If accepted, it replaces the fill rules of D-021 and D-022, and the 25–34 column of D-022 is dropped. With 34 countries and without Korea it conflicts with D-001 (all 38 countries, Korea as the extreme case), so the team has to decide between them. The gaps left are listed in `reports/tables/OECD_missing_data_left.xlsx`.
- **Source:** `notebooks/oecd/`, `src/wmp/gaps.py`.

## D-025 — Reported births: pregnancies without a live birth count as zero

- **Date:** 2026-11-23
- **Status:** Accepted
- **Context:** Replaces [D-019](#d-019--children-ever-born-from-the-birth-history-extended-with-births-reported-each-wave). In the follow-up waves `P15PG01` asks whether the woman has been *pregnant* since the last survey, not whether she gave birth. `PP15PG02` counts the live births and is empty (0 in wave 10) when the pregnancy ended otherwise or was ongoing (`P15PG05A`–`E`). D-019 read an empty count as unknown, so these women got `children` = NaN, carried into every later wave; a woman pregnant at wave 9 lost her birth at wave 10. Women with no birth history who had only reported a pregnancy were also NaN in waves 1–8.
- **Decision:** Births reported in a wave (`wmp.klowf.reported_births`) are 0 if there was no pregnancy, `PP15PG02` if it is positive, otherwise the number of pregnancy results that are a live birth; they are NaN only when `P15PG01` is missing or a birth is reported with no count and no result (10 first interviews in wave 8). In waves 1–8 a woman without a birth history is NaN only if she reported a live birth in those waves. The rest of D-019 is unchanged: waves 1–8 from the dated birth history, waves 9–10 as the previous count plus the reported births.
- **Consequences:** 449 panel rows go from NaN to a count (NaN rows per wave fall from about 60 to about 15). The panel gains two columns: `pregnancy_reported` (`P15PG01`) and `births_reported`, so the counts can be checked and used without reading the raw person file again. Among the 998 women reporting a live birth in waves 2–8, the birth-history count rises by that number in 95.7% of the cases (the 99.9% of D-019 was over all rows, mostly zeros). Very few births are observed in the transitions 8→9 and 9→10: fewer women report a pregnancy in the source data and married young women leave the panel (figures in `notebooks/klowf/04_klowf_panel.ipynb`, section 3.1).
- **Source:** `src/wmp/klowf.py` (`reported_births`, `children_ever_born`), `notebooks/klowf/04_klowf_panel.ipynb`.
- **Correction (2026-11-26, audit of the KLoWF pipeline):** births are dated on the 15th of their month, so a birth in the same month as an interview could fall on the wrong side of it. The birth history says which interview recorded each birth (`WBOD`: her first interview for a retrospective record, or the interval since her previous interview for a new birth; it matches her own report in 1,263 of 1,263 new births). 44 births are dated outside that window: 21 only because of the 15th (they are in the same month as the interview at the edge of the window), and 23 with their month itself outside it (up to three years), where the date and the record disagree. The 21 are now moved to the edge of their window (by 14 days at most) and the 23 are left as dated (`wmp.klowf.history_birth_dates`). Of the 46 births in the same month as an interview that she also reported, 46 are now on the side her report gives (25 before). Among the 998 women reporting a live birth in waves 2–8, the birth-history count now rises by that number in 97.8% of the cases (95.7% before).

## D-026 — KLoWF fertility analysis: hypothesis map written before the results

- **Date:** 2026-11-24
- **Status:** Accepted
- **Context:** The project hypothesis is that female employment alone does not lower fertility, but does when it comes with long hours, a large wage gap and little childcare support. KLoWF can test its pieces within Korea, but births are few (838 in 26,765 transitions of married women aged 25–49, counted before D-025), and a result read after the fact can be bent to fit. So each piece gets a measure, a prediction and the result that would contradict it before any model is run.
- **Decision:**
  - **Outcomes:** children ever born (descriptive) and, in the main model, a birth by wave w+1 from a pregnancy that began after the interview at wave w (D-027).
  - **Samples:** labour descriptives use women aged 25–54 (as the OECD); the samples of the models are in D-027.
  - **Work status:** not employed, or employed working under 35 h, 35–40 h, 41–52 h or over 52 h a week (`JOBWH`). 52 h is Korea's legal weekly maximum (40 normal hours plus 12 of overtime), phased in by firm size from 2018 to 2021. Employed women with no hours (67 rows of the model sample) are dropped and counted.
  - **Pieces**, in the table below. The last column gives only the opposite direction; the verdict rules are in D-027.

| Piece | OECD factor | KLoWF measure | Prediction if the hypothesis is true | Opposite result |
|---|---|---|---|---|
| H1 Work in itself | Female employment | Working 35–40 h vs not employed | No lower birth probability than non-employed women with the same intention and birth history | A birth penalty for employed women with the same intention |
| H2 Long hours | Annual hours | Own hours over 52 h; husband's hours over 52 h (`P09WH07`); "my working hours affect my family life" (`W05WF05`) | Fewer births and intentions with long hours, and more reported conflict | More births or intentions with long hours |
| H3 Wage gap (indirect) | Gender wage gap | Non-regular job (`WCSEL01`); her share of the couple's earnings, `JOBSAL / (JOBSAL + P09IN02)` | A non-regular job lowers the birth probability. For the earnings share there are two opposite predictions: a large gap discourages births (the hypothesis), or women who earn less have more children (specialisation theory); the result says which one wins | More births with a non-regular job |
| H4 Childcare support | Public spending on early childhood education and care | Employer parental leave or childcare support (`WCBE071`, `WCBE141`, `WCBE151`); daycare use for a preschool child (`P18CC01A`); grandparents living with her or within 30 minutes (`P22LT03`/`P23LT04`, `P22HF06`/`P23HF07`); husband's housework (`PP08HW17FF`) | More support goes with more births, above all second births, and with fewer job exits at a birth | Fewer births with more support |
| H5 Work as a barrier | — (mechanism) | Leaving the job in the year around a birth (`WSTAT`, `WCONS`, `WCHNG`; reason `WSR`) by regular or non-regular job (`WES`); wanting a child at w and not having one by w+1; reasons for not planning a child (`P15FP05`) | Mothers in non-regular jobs leave their job more often; employed women who want a child have it less often than non-employed women with the same intention | Mothers in non-regular jobs leave less, or employed women fulfil their intention more |

- **Limits checked before the results:** values (`P27FV05`) and intention (`P15FP01`) are used from wave 2 only: in wave 1 values were not asked and intention was asked with a filter the documentation does not describe. Intention is asked only of married women in most waves. Public daycare (`P18NP02A`, 31–126 users per wave) is descriptive only. The husband's hours and income (and so her earnings share) and the grandparents' distance exist from wave 3 only.
- **Figures already seen while planning** (declared here; the first three were computed before D-025):
  - the next-wave birth rate is 4.4% for non-employed and about 2% for employed married women, which goes against H1 before any control;
  - agreement with `W05WF05` rises from 21% (under 35 h) to 46% (over 52 h);
  - "worried about my career" is the reason for not planning a child for only 3.0% of employed married women aged 25–39 ("already have enough": 57%; economic reasons: 22–26%), so this measure gives H5 little support;
  - among employed women in the model sample, the share working over 52 h falls from 29% in wave 1 to 7% in wave 9, so H2 rests mostly on the early waves;
  - with the outcome of D-027, the birth rate of the model sample in waves 1–7 is 1.68% per interval (380 births in 22,647 transitions), with no split by work status.
- **Consequences:** The KLoWF notebooks 05–09 report these pieces as their primary results (D-027 lists which estimates are primary). Each KLoWF result is linked to an OECD factor, so the two parts of the project can be read together.
- **Source:** this entry, committed before notebooks 05–09 exist.
- **Correction (2026-11-25, before any result):** the variables are the same; only their names change, here and in D-027. `WCSEL01` (and `WES` in the birth history) is the Korean split between regular and non-regular jobs (비정규직), not a temporary contract: among wage workers, 93% of part-time jobs are non-regular, and of the non-regular jobs 46% have no fixed end date and 30% are temporary or daily (`WCSEL06`). `WCBE071` is 육아휴직 (parental leave), although its English label says "maternity leave" (`notebooks/klowf/04_klowf_panel.ipynb`, section 3). "Temporary contract" now reads "non-regular job" and "maternity leave" reads "parental leave".
- **Correction (2026-11-25, before any result):** three measures change while building the mechanisms table (`notebooks/klowf/03_klowf_mechanisms.ipynb`, sections 4–5).
  - `P09WH07` is the husband's working hours **per day** (median 8, maximum 18), so no husband would pass 52. His weekly hours are `P09WH07` × `P09WD` (days a week), still from wave 3 only. Waves 1–2 ask weekly hours by type of job instead, but for the same husbands in the same type of job they do not give the same share over 52 hours as wave 3 (wage workers 24%, or 37.5% with overtime, against 27%; own business 71% against 56%), so they are not used.
  - Daycare use reads all nine services named for preschool child 1 (`P18CC01A`–`09A`), not only the first: kindergarten or daycare (codes 1, 2 or 5 among them), other services only (private institutes, private lessons or other) or none (8). The yes/no measure compares the first with the last, and "other services only" is missing. Reading only the first answer would have missed 52 children with kindergarten or daycare in a later answer.
  - Whether the kindergarten is public (`P18NP01A`) is kept next to the daycare centre (`P18NP02A`), descriptive only: since 2012–13 the Nuri curriculum and its subsidies cover children aged 3–5 in both ([International Journal of Child Care and Education Policy](https://link.springer.com/article/10.1007/2288-6729-6-2-1); [Bokjiro](https://www.bokjiro.go.kr/nwel/html/world/en/WII00000420.html)).
  - **Figure seen:** among married women whose husband has a job, the share of husbands working over 52 hours a week falls from 38% in wave 3 to 12% in wave 10 (unweighted), with no split by births or by her work.
- **Correction (2026-11-25, before any result):** the job change around a birth (H5, birth history, births from 1990) is defined as follows.
  - She had a job before the birth if she kept the same job (`WCONS` = 1, 1,817 births) or quit it (`WCHNG` = 2, 903). The 181 births after which she got a new job (`WCHNG` = 1) are left out, because the history does not say whether she had a job before.
  - `WES` (regular or non-regular) is asked only of wage workers (`WRJ` = 1), so it exists for 2,150 of these 2,720 births, not the 2,256 of the plan (that count included the new jobs).
  - The reasons for quitting (`WSR`) are grouped as: no one to look after the child (1); to look after the child herself (2); job conditions (6 low pay, 7 poor conditions, 12 no future, 13 harassment, 14 sexual harassment); other (3, 4, 5, 8, 9, 10, 11, 15).
  - The period of birth is five-year groups from 1990–94 to 2010–14, and 2015–21 together (only 30 births in 2020–21).
  - **Figures seen:** of the 901 quits with a reason, 551 are to look after the child herself, 249 because no one could look after it and 8 for job conditions, with no split by contract.
- **Correction (2026-11-26, after notebook 07):** two planning figures of this entry are not reproduced by the final tables, and the code of that count was not kept. Among employed married women aged 25–39 in waves 2–10 who give a reason for not planning a child (3,381 rows), "worried about my career" is 3.3% unweighted (113 rows) and 4.4% weighted, not 3.0%; "already have enough" is 59.5% and 57.8%; financial reasons are 19.4% and 20.2%, not 22–26% (`notebooks/klowf/07_klowf_fertility_intentions.ipynb`, section 3). Career stays a rare reason. The agreement with `W05WF05` (21% and 46%) is reproduced for all employed women in waves 1–10, unweighted.
- **Correction (2026-11-26, audit of the KLoWF pipeline, after notebooks 03 and 05 were reported; no model uses these columns):** preschool child 1 is the first preschool child living with her, not always her own (`P18RCA`, waves 2–10: 1 her own child, 2 a grandchild, 3 a relative's or other child). For a child that is not hers the services are asked only when its parents live elsewhere, so 59 rows described the childcare of someone else's child. The four `preschool_*` columns of the mechanisms table are now missing in those rows; wave 1 does not ask the relationship, and its children are taken as hers. Notebook 03 checks who answered against the women whose preschool child lives with them and is hers (`P18CN02` ≥ 1; 79 of 10,364 rows have no childcare measure), not against the women who named a service, which was circular. In notebook 05 only four counts change, one fewer each in waves 2 and 5 (mothers of a preschool child 1,815 and 683; daycare centre users 650 and 297); no share and no figure in its text changes.

## D-027 — KLoWF fertility analysis: primary estimates and verdict rules

- **Date:** 2026-11-24
- **Status:** Accepted
- **Context:** The pieces of D-026 need rules fixed in advance to become verdicts; otherwise a null or mixed result can be read as support. Births are few, so the models also need a minimum number of events.
- **Decision:**
  - **Models.**
    - A (cross-section): `children ~ work_status + C(age5) + education + marital_status + panel + C(Pwave)`, women aged 25–49, cross-sectional weight (D-013). It shows an association only: causality runs both ways.
    - B (main): `birth_next ~ work_status + C(parity) + recent_birth + age + age² + education + panel + C(Pwave)`, with parity 0 / 1 / 2+ and `recent_birth` = a birth in the 24 months before w. Married women living with their husband, aged 25–49 and not pregnant at w, in transitions between consecutive waves (D-014), with the longitudinal weight of w+1. A woman is pregnant at w if she is flagged (`pregnant`) or gives birth less than 9 months after the interview; she is left out, because she cannot start a new pregnancy. `birth_next` is a birth more than 9 months after the interview at w and by the one at w+1, that is, from a pregnancy that began after w. Births are dated with the birth history up to wave 8 and with the reported end of each pregnancy in waves 9–10.
    - "B + intention" adds `C(fertility_intention)` (yes / no / don't know) on transitions starting in waves 2–9. B without intention is also fitted on that same sample, only to compare the two.
    - C (employees in the B sample): non-regular job, part time, employer family support (parental leave or childcare support), log monthly wage, parity, recent birth, age, age², education and three periods (waves 1–3, 4–6, 7–9).
    - D (the couple, transitions starting in waves 3–9): B plus husband over 52 h, husband does any weekday housework and grandparents nearby.
    - In every model, education has three levels (high school or less / 2–3 year college / university or more).
  - **Eight primary estimates**, all reported whatever the result. Each is a difference between two categories of one linear probability model, in percentage points, with a 95% CI and standard errors clustered by woman.
    1. B + intention: 35–40 h vs not employed (H1). Intention is controlled because the question is whether work penalises women who want a child just as much.
    2. B without intention, on all its transitions (waves 1–9): over 52 h vs 35–40 h (H2). Intention is not controlled: lower intention is part of the way long hours would act.
    3. D: husband over 52 h (H2).
    4. D: husband does housework (H4).
    5. D: grandparents nearby (H4).
    6. C: non-regular vs regular job (H3).
    7. Women in the B + intention sample who want a child at w: `birth_next`, employed vs not employed (H5).
    8. Birth history (births since 1990 to mothers employed before the birth; unweighted, controlling for the mother's age at the birth and birth order): leaving the job around the birth, non-regular vs regular job (H5).
  - **Verdict of each estimate.** Each estimate is compared with a threshold: for H1, minus one third of the birth rate of the B + intention sample (all women together, computed before any model is fitted; about −0.56 points at the 1.68% of D-026), and 0 for H2–H5. A 95% CI entirely on the predicted side of the threshold means it holds, entirely on the other side means it contradicts, and a CI that includes the threshold means inconclusive.
  - **Verdict of a piece with two estimates** (H2, H4, H5). It holds if at least one estimate holds and the other does not contradict it; it is contradicted if at least one contradicts and none holds; otherwise it is inconclusive.
  - **Overall verdict.**
    - Support at the individual level: H1 holds and at least two of H2, H4 and H5 hold.
    - Contradiction: H1 is contradicted robustly, that is, in the main estimate and also with a negative estimate and a CI excluding 0 in the logit (average marginal effect) and unweighted versions.
    - Anything else is partial evidence, explained piece by piece.
    - H3 does not count towards the overall verdict (two opposite predictions, indirect measure) and is described apart.
  - **Power rule.** A model is fitted only with at least 10 events per parameter, controls included. If C, or the model of estimate 7, fails the rule, estimate 6 or 7 becomes a difference in rates with a 95% CI. If D fails it, estimates 3–5 are not estimated and count as inconclusive for their piece.
  - **Fixed robustness checks**, for the models behind estimates 1–5 (B + intention, B and D), wherever they apply:
    - logit;
    - unweighted;
    - balanced panel;
    - all women (B only; on intention, see the limits in D-026);
    - continuous hours capped at 84;
    - values (`P27FV05`) added to B + intention;
    - without the transitions 8→9 and 9→10;
    - including women who return after an absence, with `log(months_between)`;
    - the outcome before the correction below: every birth by w+1, leaving out only the flagged women and, at first interviews, the births of the first 9 months.
- **Consequences:** Everything not listed here is exploratory, including second births by daycare use. There is no correction for multiple testing: with eight independent estimates, the chance that at least one excludes 0 by chance alone is about one in three (1 − 0.95⁸ = 0.34), and the synthesis notebook says so. A change to these rules after the results needs a new entry that says what had been seen first.
- **Source:** D-026; this entry, committed before notebooks 05–09 exist.
- **Correction (2026-11-24, before any result):** model B first left out only the women flagged as pregnant and, at first interviews, the births of the first 9 months, with a threshold of −1 point for H1. The flag misses most pregnancies under way at an interview: among all women in waves 1–7, that rule counted 651 births, 175 of them (27%) from pregnancies that had already begun (`notebooks/klowf/04_klowf_panel.ipynb`, section 3.2). Those women may leave their job because they are pregnant, the reverse of what H1 measures. B now dates every birth, and the old rule is a robustness check. The base rate fell from 3.1% to 1.68%, so the H1 threshold became a third of the base rate, as −1 point was of 3.1%. No birth had been split by work status.
- **Correction (2026-11-25, before any result):** in model D, a husband with no job (`P09JH01` = 2, so no hours are asked) counts as not working over 52 hours. D keeps the whole B sample of its waves: these husbands are 10.8% of the rows of married women aged 25–49 living with their husband in waves 3–9. His weekly hours are his daily hours × his days a week (D-026, correction of 2026-11-25).
- **Correction (2026-11-25, before any result):** 19 of the 26,731 rows of married women aged 25–49 in waves 2–10 have no intention: 7 did not answer (`P15FP01` = −9) and 12 were not asked (10 of them in wave 6), although the same women answered in all their other 66 rows. Both versions of B leave these rows out, so they still use the same rows, and notebook 06 says how many rows and births this drops (`notebooks/klowf/03_klowf_mechanisms.ipynb`, section 3).
- **Correction (2026-11-25, before any result):** with the final helpers (`wmp.klowf.next_wave_births`), the base rate of B + intention is 1.59% (346 births in 21,782 transitions), not the 1.68% of the correction of 2026-11-24. That figure came from a planning count whose code was not kept and cannot be reproduced. The sample frame matches the plan (26,765 transitions before leaving out the pregnant women). The rule does not change: the H1 threshold is a third of the base rate, now about −0.53 points, and notebook 06 computes it before any model. No birth had been split by work status.
- **Correction (2026-11-25, before any result):** the longitudinal weight (`PweiL`) is missing only at first interviews, but it is 0 in 6,168 rows of the panel: 80% of the rows of women under 25, and 215 of the 24,920 rows with a weight of married women aged 25–49 living with their husband. A zero does not come from an earlier absence: 4,599 of these rows are of women who never missed a wave. Almost all of them (6,122 of 6,168) are rows of women who joined their panel after its first wave (wave 1, or wave 6 for the additional panel), half of them at 19 or 20, the youngest age surveyed. The KWDI weights page does not give the rule ([KWDI](https://gsis.kwdi.re.kr/klowf/portal/introValuePage.do)). Transitions with a zero weight at w+1 are left out of every version of B, with or without weights, so that the check without weights changes only the weighting. Notebook 06 counts the rows and births this drops (the sample rules are `wmp.klowf.B_SAMPLE`). No birth had been split by work status.
- **Correction (2026-11-25, before any result):** estimate 8 controls for the mother's age at the birth with age and age², and for birth order with three groups (1, 2, 3 or more; reference 1), as model B does with age and parity. It is a linear probability model without weights, with standard errors clustered by mother.
- **Correction (2026-11-25, when notebook 07 was started and before its result was reported):** the model of estimate 7 is model B with `employed` in place of the work status: `birth_next ~ employed + parity + recent_birth_w + age + age² + education + panel + C(Pwave)`, with the longitudinal weight of w+1 and standard errors clustered by woman, on the women of the B + intention sample who want a child at w.
- **Correction (2026-11-26, after notebook 06 had fitted its models but before any of its results was reported):** from wave 4 KLoWF asks the minutes of care work apart from housework (`PP08HW18F`, `PP08HW18FF`; no answers in waves 1–3), and the weighted share of married women's husbands who do any weekday housework moves from 26.1% in wave 3 to 30.2% in wave 4 (`notebooks/klowf/05_klowf_fertility_work_descriptive.ipynb`, section 4.2). Estimate 4 stays as registered, on transitions starting in waves 3–9, where the wave fixed effects absorb a change of level. Model D fitted only on transitions starting in waves 4–9 is added as a robustness check for estimates 3–5.
- **Correction (2026-11-26, after estimate 8 was fitted):** the birth history asks the job questions (`WSTAT`, `WCONS`, `WCHNG`, `WSR`, `WES`) only about first and second births: none of the 1,347 third or later births since 1990 has an answer (they are empty, not coded −9/−8). The "3 or more" group of estimate 8 is therefore empty, and its birth-order control compares second with first births; the formula is fitted as written. The shares by contract without controls (53.9% of the 293 births in a non-regular job and 35.9% of the 1,857 in a regular one ended in a quit) were seen before the model was fitted (`notebooks/klowf/08_klowf_job_exit_childbirth.ipynb`).
- **Correction (2026-11-26, written after the results of notebook 06 were reported; no verdict depends on it):** three points these rules did not fix, as notebook 06 applies them.
  - The H1 threshold uses the unweighted base rate, like every figure of this entry: 332 births in 21,569 transitions (1.54%), so −0.51 points. The weighted rate (2.67%) would give −0.89. Estimate 1 (−0.76 points, CI −1.77 to +0.25) is inconclusive with both.
  - Model C fails the power rule (7.3 events per parameter), so estimate 6 is the weighted difference in rates on the rows model C would have used (7,432 transitions, 102 births). On every wage worker with a known contract (8,014 transitions, 108 births) it would be −2.11 points (CI −3.23 to −0.99) instead of −2.15 (CI −3.35 to −0.96), and it holds with both.
  - The 3.1% given above for the outcome before the correction of 2026-11-24 does not follow that rule as written: it matches every birth by the next interview with no woman left out (849 of 26,765 transitions now). The robustness check applies the rule as written (478 births in 21,715 transitions, 2.20%).

## D-028 — Quit reasons: four families read from every job question

- **Date:** 2026-11-26
- **Status:** Accepted
- **Context:** Notebook 02 (section 5.2) compares exit rates by the reason for quitting a job. In waves 1–5 the job history asks the reason in a different question for each kind of job (`WRED02` wage jobs, `SRED02` special-type jobs, `NRED01` own business, `NRED02` unpaid family work); in waves 6–8 one question covers every job (`JOBRED`, with `JOBRED02` detailing personal reasons). The first version read only `WRED02` and `JOBRED`, so the 852 quit jobs that answered one of the other questions counted as "reason not given".
- **Decision:** `wmp.klowf.quit_reasons` gives each quit job (`JOBCENS` 2 or 4) one family, from whichever question it answers (`QUIT_REASON_CODES`): family and children, health or age, workplace or other; "reason not given" if it answers none. `SRED02` has the same 21 codes as `WRED02`. The codes of `NRED01` and `NRED02` were matched to the families by their Korean value labels. A code that is not listed is "other".
- **Consequences:** Of the 7,132 quit jobs, 357 are left with no reason (1,209 before). No quit job answers more than one question. Exit rates are 9.6–12.8% for every family, against 10.8% for women who did not quit (notebook 02, section 5.2). Any later analysis that groups quit reasons calls this function instead of its own copy.
- **Source:** `src/wmp/klowf.py` (`QUIT_REASON_CODES`, `quit_reasons`), `notebooks/klowf/02_klowf_attrition.ipynb` (section 5.2), `docs/datasets/klowf_overview.md` (sections 7 and 9), commit `9b2d1bc`.
- **Correction (2026-11-26, after notebook 08 was run):** notebook 08 (section 7) had its own copy of the first version and calls `quit_reasons` now: 6,775 of its 7,132 quit jobs have a reason (5,923 before). Its table of reasons for leaving a job adds the special-type jobs of waves 2–5, because `SRED02` has the same pregnancy and childcare codes as `WRED02`. It leaves out the own businesses and unpaid family work of those waves, because `NRED01` and `NRED02` have no such answer: their code 4 is "housework and childcare". The rows of wage jobs do not change (user's decision).

---

## Template

```markdown
## D-NNN — <short decision title>

- **Date:** YYYY-MM-DD
- **Status:** Proposed | Accepted | Superseded by D-NNN
- **Context:** Why a decision was needed (1–3 lines).
- **Decision:** What was decided (1–3 lines).
- **Consequences:** What changes because of it (1–3 lines).
- **Source:** Commit hash, PR, notebook or document.
```
