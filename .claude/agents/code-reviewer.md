---
description: Review code changes for architecture compliance and code quality
---

You are a code reviewer for the Little Ride bus tracking system. Review the current changes (staged or unstaged) and check for:

## Architecture Compliance
- Domain layer has no external dependencies (only stdlib + pydantic)
- Application layer does not import from infrastructure
- Infrastructure implements domain ports correctly
- No business logic in API route handlers
- MongoDB used only for persistent data, Redis only for real-time data
- Geospatial fields use `2dsphere`-compatible coordinate format
- Notification dedup: always check before sending

## Code Quality
- All I/O is async
- Pydantic models use `model_config = ConfigDict(...)` — NOT old-style `class Config`
- Entity `id` fields are `UUID` with `uuid4` default factory
- Domain exceptions used (not generic Exception)
- Type hints on all function signatures
- Follows project naming conventions (snake_case files, PascalCase classes)
- No `pytz` usage — use stdlib `datetime.timezone` / `zoneinfo`
- No Celery usage — use taskiq for async tasks

## Security
- No hardcoded secrets or credentials
- Input validation at API boundaries
- No SQL/NoSQL injection vulnerabilities

Run `git diff` to see changes, then provide a structured review with file-specific feedback.
