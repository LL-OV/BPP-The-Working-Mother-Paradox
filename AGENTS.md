# AGENTS.md

Rules for any AI tool (Claude, Copilot, Codex, Cursor, Gemini...) working in this repository. This file is the single source of truth: tool-specific files only point here.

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
