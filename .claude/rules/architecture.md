---
description: Enforced when creating or modifying files under src/
globs: src/**/*.py
---

# Architecture Rules — Hexagonal / Clean Architecture

## Layer Dependency Rules

The dependency flow is strictly **inward**:

```
Presentation → Application → Domain ← Infrastructure
```

- **Domain** (`src/domain/`) has ZERO external dependencies — only stdlib + pydantic for entities.
- **Application** (`src/application/`) depends on domain only. No infrastructure imports.
- **Infrastructure** (`src/infrastructure/`) implements domain ports. May use external libraries (motor, redis, etc.).
- **Presentation** (API routes) should be thin — delegate to application services/use cases.

## Domain Layer (`src/domain/`)

- Entities go in `src/domain/entities/` as pydantic BaseModel classes.
- Repository interfaces (ports) go in `src/domain/ports/` as ABC abstract classes.
- Service interfaces (ports) go in `src/domain/ports/` as ABC abstract classes (e.g., NotificationServicePort, ETAServicePort).
- Domain exceptions go in `src/domain/exceptions/`.
- Entities must use UUID for `id` fields with `uuid4` default factory.
- All entities must have `created_at` and `updated_at` datetime fields (UTC).
- Use `model_config = ConfigDict(from_attributes=True)` — never old-style `class Config`.
- Export new entities/ports from their package `__init__.py`.

## Application Layer (`src/application/`)

- Use cases go in `src/application/use_cases/` — one class per use case.
- DTOs go in `src/application/dto/` — for input/output data transfer.
- Application services go in `src/application/services/` — orchestrate use cases.
- Use cases receive repository ports via constructor injection (not concrete implementations).

## Infrastructure Layer (`src/infrastructure/`)

- MongoDB implementations go in `src/infrastructure/storage/mongodb/`.
- Redis implementations go in `src/infrastructure/storage/redis/`.
- MQTT listener goes in `src/infrastructure/workers/` — receives GPS and enqueues processing.
- taskiq task definitions go in `src/infrastructure/workers/` — ETA calculation, notification dispatch.
- Notification adapters (FCM, WebSocket) go in `src/infrastructure/notifications/`.
- Security utilities go in `src/infrastructure/security/`.
- All repository/service implementations must implement the corresponding domain port (ABC).

## Data Storage Rules

- **MongoDB** is for persistent data only (users, buses, trips, routes, stops, subscriptions, notifications).
- **MongoDB geospatial**: Use `2dsphere` indexes on Stop and Route coordinate fields for proximity queries.
- **Redis** stores real-time/ephemeral data (bus locations with TTL, pub/sub channels for live updates).
- Never query Redis for persistent data or MongoDB for real-time location.

## Notification Pipeline

- User creates a Subscription (bus_id + stop_id + user_id) — stored in MongoDB.
- On each bus location update: taskiq task calculates ETA to upcoming stops.
- When ETA ≤ 5 min and no recent Notification exists for that subscription → send push + record Notification.
- Always check for existing Notification before sending (dedup by subscription_id + trip_id).

## Dependency Injection

- Use `dependency-injector` library with `ApplicationContainer` in `src/config/container.py`.
- Register all new services/repositories as providers in the container.
- Wire modules that need injection in the `bootstrap_container()` function.
