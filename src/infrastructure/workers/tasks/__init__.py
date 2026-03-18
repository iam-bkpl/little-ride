"""Taskiq task definitions for background processing."""

from src.infrastructure.workers.tasks.process_location import process_bus_location

__all__ = ["process_bus_location"]
