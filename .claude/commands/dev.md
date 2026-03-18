---
description: Start the development environment (Docker services + FastAPI server)
---

Start the development environment:

1. Start MongoDB and Redis via Docker Compose: `docker compose up -d`
2. Wait for services to be healthy
3. Run the FastAPI dev server: `uv run uvicorn src.main:app --reload --host 0.0.0.0 --port 8000`

Report the status of each step.
