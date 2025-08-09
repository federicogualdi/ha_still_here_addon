"""Utility functions."""

import signal
import uuid

from collections.abc import Callable
from datetime import UTC
from datetime import datetime
from types import FrameType


def generate_unique_identifier() -> str:
    """Generates an unique identifier.

    Returns:
        str: unique string identifier
    """
    return str(uuid.uuid4())


def is_uuid(uuid_str: str) -> bool:
    """Checks if provided string is a valid UUID.

    Args:
        uuid_str (str): uuid string

    Returns:
        bool: valid uuid or not
    """
    valid = True
    try:
        uuid.UUID(uuid_str)
    except ValueError:
        valid = False

    return valid


def get_utc_tz_aware_datetime(dt: datetime) -> datetime:
    """Get UTC Timezone Aware from possible naive datetime.

    Args:
        dt (datetime): datetime with or without tzinfo

    Returns:
        datetime: UTC Timezone aware datetime
    """
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=UTC)
    return dt


def install_signal_handlers(on_signal: Callable[[], None]) -> None:
    """Install SIGTERM/SIGINT handlers for graceful shutdown."""

    def _handler(signum: int, frame: FrameType | None) -> None:  # noqa: ARG001
        on_signal()

    signal.signal(signal.SIGTERM, _handler)
    signal.signal(signal.SIGINT, _handler)
