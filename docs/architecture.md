# FastAPI Hexagonal Architecture - Kindergarten Tracking System

## Project Structure

```
kindergarten-tracker/
├── src/
│   ├── __init__.py
│   ├── main.py                          # FastAPI app entry point
│   ├── config/
│   │   ├── __init__.py
│   │   ├── settings.py                  # Environment configuration
│   │   └── dependencies.py              # Dependency injection setup
│   │
│   ├── domain/                          # Core business logic (no external dependencies)
│   │   ├── __init__.py
│   │   ├── entities/
│   │   │   ├── __init__.py
│   │   │   ├── student.py
│   │   │   ├── bus.py
│   │   │   ├── trip.py
│   │   │   ├── user.py
│   │   │   └── location.py
│   │   ├── value_objects/
│   │   │   ├── __init__.py
│   │   │   ├── coordinate.py
│   │   │   ├── geofence.py
│   │   │   └── role.py
│   │   ├── exceptions/
│   │   │   ├── __init__.py
│   │   │   └── domain_exceptions.py
│   │   └── ports/                       # Interfaces (abstract classes)
│   │       ├── __init__.py
│   │       ├── repositories/
│   │       │   ├── student_repository.py
│   │       │   ├── trip_repository.py
│   │       │   ├── location_repository.py
│   │       │   └── user_repository.py
│   │       └── services/
│   │           ├── notification_service.py
│   │           ├── geofence_service.py
│   │           └── cache_service.py
│   │
│   ├── application/                     # Use cases / business workflows
│   │   ├── __init__.py
│   │   ├── use_cases/
│   │   │   ├── __init__.py
│   │   │   ├── trip/
│   │   │   │   ├── start_trip.py
│   │   │   │   ├── end_trip.py
│   │   │   │   └── update_location.py
│   │   │   ├── student/
│   │   │   │   ├── register_student.py
│   │   │   │   └── get_student_status.py
│   │   │   └── notification/
│   │   │       └── send_proximity_alert.py
│   │   ├── dto/                         # Data Transfer Objects
│   │   │   ├── __init__.py
│   │   │   ├── trip_dto.py
│   │   │   ├── location_dto.py
│   │   │   └── student_dto.py
│   │   └── services/                    # Application services (orchestrators)
│   │       ├── __init__.py
│   │       ├── trip_service.py
│   │       └── tracking_service.py
│   │
│   ├── infrastructure/                  # External adapters (implementations)
│   │   ├── __init__.py
│   │   ├── persistence/
│   │   │   ├── __init__.py
│   │   │   ├── mongodb/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── connection.py
│   │   │   │   ├── repositories/
│   │   │   │   │   ├── mongo_student_repository.py
│   │   │   │   │   ├── mongo_trip_repository.py
│   │   │   │   │   ├── mongo_location_repository.py
│   │   │   │   │   └── mongo_user_repository.py
│   │   │   │   └── models/              # MongoDB document models
│   │   │   │       ├── student_model.py
│   │   │   │       ├── trip_model.py
│   │   │   │       └── location_model.py
│   │   │   └── redis/
│   │   │       ├── __init__.py
│   │   │       ├── connection.py
│   │   │       └── redis_cache_service.py
│   │   ├── external_services/
│   │   │   ├── __init__.py
│   │   │   ├── fcm_notification_service.py
│   │   │   └── sms_notification_service.py
│   │   ├── security/
│   │   │   ├── __init__.py
│   │   │   ├── jwt_handler.py
│   │   │   └── encryption.py
│   │   └── workers/
│   │       ├── __init__.py
│   │       └── geofence_worker.py
│   │
│   └── presentation/                    # API layer (HTTP/WebSocket adapters)
│       ├── __init__.py
│       ├── api/
│       │   ├── __init__.py
│       │   ├── v1/
│       │   │   ├── __init__.py
│       │   │   ├── routes/
│       │   │   │   ├── trips.py
│       │   │   │   ├── students.py
│       │   │   │   ├── tracking.py
│       │   │   │   └── auth.py
│       │   │   ├── schemas/             # Pydantic request/response models
│       │   │   │   ├── trip_schema.py
│       │   │   │   ├── location_schema.py
│       │   │   │   └── student_schema.py
│       │   │   └── dependencies.py      # Route-specific dependencies
│       │   └── websockets/
│       │       ├── __init__.py
│       │       └── location_stream.py
│       └── middleware/
│           ├── __init__.py
│           ├── error_handler.py
│           └── logging_middleware.py
│
├── tests/
│   ├── unit/
│   │   ├── domain/
│   │   └── application/
│   ├── integration/
│   │   └── infrastructure/
│   └── e2e/
│
├── .env.example
├── .gitignore
├── pyproject.toml
├── poetry.lock
└── README.md
```

## Key Principles

### 1. Domain Layer (Core)
- Pure Python, no framework dependencies
- Contains business rules and entities
- Defines interfaces (ports) that outer layers must implement

### 2. Application Layer
- Orchestrates domain objects
- Implements use cases
- Technology-agnostic business workflows

### 3. Infrastructure Layer
- Implements ports defined in domain
- Contains MongoDB, Redis, FCM implementations
- Can be swapped without changing core logic

### 4. Presentation Layer
- FastAPI routes and WebSocket handlers
- Translates HTTP/WS to domain operations
- Handles serialization/deserialization

## Dependency Flow
```
Presentation → Application → Domain ← Infrastructure
                                ↑
                                └─── implements ports
```

Dependencies point inward. Domain has zero external dependencies.

https://claude.ai/public/artifacts/e7cf9948-1d73-4006-8909-19c75e401a62
