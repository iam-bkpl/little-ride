import uuid


def str_to_uuid(s: str) -> uuid.UUID:
    """Convert a string to a UUID, if possible."""
    try:
        return uuid.UUID(s)
    except ValueError:
        raise ValueError(f"Invalid UUID string: {s}")
