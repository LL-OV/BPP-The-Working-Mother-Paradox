# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

University data-analysis project (Basic Programming & Practice, INHA): *The Working Mother Paradox — Female Employment and Fertility in the OECD (the case of South Korea)*. It collects, cleans, merges and analyses OECD data for all 38 member countries over the last 20–30 years. South Korea is the extreme case; the Nordic countries are the benchmark.

Indicators to combine (per country-year): fertility rate, female employment, working hours, gender wage gap, university education, public childcare spending. The hypothesis is that female employment alone does not lower fertility; it does when combined with long hours, large wage gaps and little childcare support.

## Current state

The repository is at the scaffolding stage: there is no source code, no tests and no build/lint configuration yet. Only `README.md`, `requirements.txt`, `data/raw/` (empty, `.gitkeep`) and `.github/copilot-instructions.md` exist.
## Commands

- Environment: Windows. If `python` opens the Microsoft Store, use `py`.
- Install dependencies: `py -m pip install -r requirements.txt`
- No test or lint commands exist yet. Add them here when they are introduced.

## Conventions

- Keep `data/raw/` (untouched downloads) separate from cleaned/derived data; never edit raw files in place.
- Transformations must be reproducible from raw data, with assumptions documented.
- Prefer small, descriptively named Python functions.
- Code identifiers and file names in English; comments and docstrings in Catalan.
- Commit message format: see `AGENTS.md` (applies to every AI tool).
- Do not commit credentials or private data.