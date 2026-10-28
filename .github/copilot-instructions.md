# Project Guidelines

## Project Scope

- This is a Python data-analysis project about female employment and fertility in OECD countries, with South Korea as the main case study.
- Keep changes focused on collecting, cleaning, combining, analysing, and documenting OECD data.

## Code and Data Practices

- Prefer clear, small Python functions with descriptive names.
- Keep raw data separate from cleaned and derived data.
- Make data transformations reproducible and document assumptions.
- Do not commit credentials, private data, or generated files containing sensitive information.
- Follow the commit message format defined in `AGENTS.md`.

## Validation

- Install dependencies from `requirements.txt` before running project code.
- Run the most focused available check for each change and report any limitation when no automated tests exist.
