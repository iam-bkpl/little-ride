# Bus Tracking Notification System

## Goal
Notify users when their bus is approximately 5 minutes away from their stop.

## Tech Stack
- **Python 3.13** backend
- **FastAPI** — async web framework + WebSocket support
- **MongoDB** (motor + odmantic) — persistent storage, geospatial queries (`2dsphere`)
- **Redis** (redis.asyncio) — real-time bus location cache, pub/sub for notifications
- **aiomqtt** — MQTT client for receiving bus GPS updates (broker: Mosquitto)
- **taskiq** — async task queue on Redis (ETA calculation, notification dispatch)
- **firebase-admin** — push notifications via FCM
- **dependency-injector** — DI container
- **pydantic / pydantic-settings** — validation and configuration
- **uv** — package manager

## System Flow

1. Bus device publishes GPS via MQTT → Mosquitto broker
2. MQTT worker receives location → stores in Redis (real-time cache)
3. taskiq task triggers ETA calculation:
   - Fetch bus location from Redis
   - Fetch route stops from MongoDB (with `2dsphere` geospatial index)
   - Calculate distance/ETA to upcoming stops
4. When ETA ≤ 5 minutes for a subscribed user → dispatch notification
5. Notification sent via FCM push + recorded in MongoDB (prevent duplicates)
6. Frontend can also subscribe to WebSocket for live location stream

## Domain Entities

| Entity | Storage | Purpose |
|--------|---------|---------|
| User, Driver | MongoDB | Persistent user/driver data |
| Bus | MongoDB | Bus registry, status |
| Route | MongoDB | Ordered list of stops with geometry |
| Stop | MongoDB | Physical stop with coordinates (2dsphere indexed) |
| Trip | MongoDB | Active/completed journeys |
| Subscription | MongoDB | "Notify user X when bus Y nears stop Z" |
| Notification | MongoDB | Sent notification log (dedup) |
| Location | Redis | Real-time bus GPS (ephemeral, TTL-based) |

## Project Structure

```
src/
├── main.py                          # FastAPI entry point
├── config/
│   ├── settings.py                  # Pydantic settings (env + YAML)
│   ├── container.py                 # DI container
│   └── constants.py
├── domain/                          # Pure business logic (no external deps)
│   ├── entities/                    # Pydantic BaseModel entities
│   ├── ports/                       # ABC repository/service interfaces
│   └── exceptions/                  # Domain-specific errors
├── application/                     # Use cases & orchestration
│   ├── use_cases/                   # One class per use case
│   ├── dto/                         # Data transfer objects
│   └── services/                    # Application services
├── infrastructure/                  # External adapters (implements ports)
│   ├── storage/mongodb/             # MongoDB repositories + ODMantic models
│   ├── storage/redis/               # Redis location cache
│   ├── security/                    # JWT, encryption
│   └── workers/                     # MQTT listener, taskiq tasks
└── core/
    ├── lifespan.py                  # Startup/shutdown resource management
    └── db/                          # Client wrappers
```

## Rules

- MongoDB is only for persistent data
- Redis stores real-time bus location (with TTL expiry)
- Business logic goes inside application services/use cases
- APIs should be thin — delegate to use cases
- Domain layer has ZERO external dependencies (only stdlib + pydantic)
- All I/O must be async
- Use `2dsphere` geospatial indexes on Stop/Route coordinates in MongoDB
- Prevent duplicate notifications — check before sending

Claude should follow the existing hexagonal architecture and not modify it without approval.
