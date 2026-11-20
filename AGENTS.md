# AGENTS.md

Rules for any AI tool (Claude, Copilot, Codex, Cursor, Gemini...) working in this repository. This file is the single source of truth: tool-specific files only point here.

## Project structure

- `data/raw/` — untouched downloads, one folder per source (`klowf/`, `oecd/` for SDMX API files, `worldbank/`, `family_database/` for OECD Family Database Excel and chart exports). Never edit them in place. Files are named `<number>_<variable>_<source>.<ext>` (lowercase, no spaces), numbered as in the dataset list; `data/README.md` is the catalogue.
- `data/external/` — hand-made reference tables (e.g. `09_welfare_regimes_manual.csv`), not downloads.
- `data/interim/` — intermediate files (e.g. column subsets of the KLoWF `.sav`). Git-ignored.
- `data/processed/` — clean tables ready for analysis (`oecd/`, `klowf/`; `klowf/` is git-ignored).
- `src/wmp/` — reusable Python code (loading, cleaning, merging, plots). Paths live in `src/wmp/paths.py`.
- `notebooks/` — exploration and charts, named `NN_<topic>.ipynb` (e.g. `01_klowf_balanced_panel.ipynb`). Move reusable logic to `src/wmp/`.
- `reports/figures/`, `reports/tables/` — final outputs for the report.
  Figures go in one subfolder per notebook, named like the notebook (`reports/figures/02_klowf_attrition/`), as SVG, and are committed. Save them with `wmp.plots.save_figure`.
- `docs/` — shared documentation (e.g. `docs/datasets/klowf_overview.md`) and the decision log, `docs/decisions.md`.

## Conventions

- KLoWF data (raw files, codebook and any person-level data derived from them) is under KWDI terms: never commit it.
- Transformations must be reproducible from raw data, with assumptions documented.
- Prefer small, descriptively named Python functions.
- Everything in the repository is in English: code identifiers, file names, comments, docstrings, notebook text and documentation.
- Do not commit credentials or private data.
- Record every decision that affects data, method, structure or conventions in `docs/decisions.md` (next `D-NNN`, newest at the bottom). Never delete an entry: mark it `Superseded by D-NNN`.

## Commit messages

Use Conventional Commits with a type only. Write them in English.

```
<type>: <subject>
```

- **Type** is one of: `feat`, `fix`, `docs`, `refactor`, `test`, `chore`, `data` (add or regenerate derived data).
- **No scope.** Never write `type(scope): ...`.
- **Subject**: imperative mood, 50 characters or fewer, no trailing period. If it needs an "and", split it into two commits.
- **One commit, one reason to change.**
- **Subject line only**: no body, no footer, no trailers (including `Co-Authored-By`).
- Do not commit without the user's approval.

Example:

```
docs: add project overview and objectives
```
