"""Taskiq broker configuration backed by Redis.

The broker is a module-level singleton so that task decorators can reference it
at import time, while the actual Redis connection is deferred until startup.
"""

import os

from taskiq_redis import ListQueueBroker

_redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")

broker = ListQueueBroker(url=_redis_url)
