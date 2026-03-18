---
description: Scaffold a new use case in the application layer
argument: use_case_name - Name of the use case (e.g., "start_trip", "update_bus_location")
---

Create a new use case named `$ARGUMENTS`:

1. Create the use case file at `src/application/use_cases/$ARGUMENTS.py`:
   - Class with `__init__` accepting repository ports via dependency injection
   - `async def execute(...)` method with appropriate input parameters
   - Return a DTO or domain entity
   - Handle domain exceptions appropriately

2. Create or update the relevant DTO in `src/application/dto/` if needed

3. Register the use case in the DI container at `src/config/container.py`

Follow the hexagonal architecture — use cases depend only on domain ports, never on infrastructure.
