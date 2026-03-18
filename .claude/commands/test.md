---
description: Run the test suite with coverage
---

Run the project tests:

1. Ensure Docker services (mongo, redis) are running: `docker compose up -d`
2. Run pytest with coverage: `uv run pytest -v`
3. Report any failures with file paths and line numbers.
4. If all tests pass, show the coverage summary.
