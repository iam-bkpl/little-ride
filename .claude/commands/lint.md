---
description: Run all linting and type checking
---

Run all code quality checks:

1. `uv run ruff check src/ --fix` — lint and auto-fix
2. `uv run ruff format src/` — format code
3. `uv run pyright src/` — type checking
4. Report any remaining issues with file paths and line numbers.
