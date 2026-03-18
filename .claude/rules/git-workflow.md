---
description: Git workflow and commit conventions
globs: "*"
---

# Git Workflow

## Branches

- Main branch: `develop`
- Feature branches: `feature/<short-description>`
- Bugfix branches: `fix/<short-description>`
- PRs target `develop`.

## Commit Messages

Follow the existing convention from the repo:

```
<type>(<scope>): <description>
```

Types: `add`, `fix`, `update`, `refactor`, `test`, `docs`, `chore`

Examples from repo history:
- `add(entity): user entity`
- `add(ports): repository ports`
- `add(exceptions): core exceptions`
- `add(docs): ...`

## Pre-commit

Pre-commit hooks run: ruff (lint+format), pyright, bandit, and standard checks.
Always ensure code passes `pre-commit run --all-files` before committing.
