---
description: Python coding standards for the project
globs: "**/*.py"
---

# Coding Standards

## Python & Tooling

- Python 3.13+ — use modern syntax (`match`/`case`, type unions with `|`, `StrEnum`, etc.).
- Package manager: **uv** — use `uv add`, `uv sync`, `uv run`.
- Linting: **ruff** (formatting + linting).
- Type checking: **pyright** in strict mode.
- Security scanning: **bandit**.
- Pre-commit hooks are configured — always run `pre-commit run --all-files` before committing.
- Do NOT use `pytz` — use `datetime.timezone` and `zoneinfo` from stdlib.

## Naming Conventions

- Files: `snake_case.py`
- Classes: `PascalCase`
- Functions/methods: `snake_case`
- Constants: `UPPER_SNAKE_CASE`
- Enums: `PascalCase` class name, `UPPER_SNAKE_CASE` members, inherit from `StrEnum`.

## Async First

- All I/O operations must be async (`async def`, `await`).
- Use `motor` for MongoDB, `redis.asyncio` for Redis, `aiomqtt` for MQTT.
- Use **taskiq** + **taskiq-redis** for async background tasks (NOT Celery — Celery is sync-first and incompatible with this async stack).
- FastAPI route handlers should be `async def`.

## Pydantic Models

- Domain entities: `pydantic.BaseModel` with `model_config = ConfigDict(from_attributes=True)`.
- Never use old-style `class Config` — always use `model_config = ConfigDict(...)`.
- Settings: `pydantic_settings.BaseSettings`.
- Validate at boundaries — use `Field()` constraints (gt, ge, le, pattern, etc.).
- Entity `id` fields must be `UUID` with `default_factory=uuid4`.

## Error Handling

- Domain errors inherit from `DomainException` in `src/domain/exceptions/core.py`.
- Never catch bare `Exception` in domain/application layers.
- Infrastructure errors should be wrapped in domain exceptions before propagating up.

## Testing

- Framework: **pytest** with `pytest-asyncio` (auto mode).
- Test directory: `tests/` with `unit/`, `integration/`, `e2e/` subdirectories.
- Use `pytest-mock` for mocking. Run with: `uv run pytest`.
