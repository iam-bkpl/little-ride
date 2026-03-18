---
description: Scaffold a new domain entity with its repository port
argument: entity_name - Name of the entity (e.g., "route", "stop", "notification")
---

Create a new domain entity named `$ARGUMENTS`:

1. Create the entity file at `src/domain/entities/$ARGUMENTS.py`:
   - Pydantic BaseModel with UUID id, created_at, updated_at
   - Appropriate fields based on the entity name and project context (bus tracking system)
   - ConfigDict with from_attributes=True
   - Add any relevant StrEnum if the entity needs status tracking

2. Create the repository port at `src/domain/ports/${ARGUMENTS}_repository_port.py`:
   - ABC abstract class with standard CRUD methods (get_by_id, save, delete)
   - Add domain-specific query methods as appropriate

3. Export the new entity from `src/domain/entities/__init__.py`
4. Add any relevant exceptions to `src/domain/exceptions/core.py`

Follow the exact patterns used by existing entities (Bus, Trip, Location, User).
