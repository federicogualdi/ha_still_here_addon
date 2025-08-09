"""Events.

Represent something that happened and has to be handled
"""

from dataclasses import dataclass

from addon.still_here.foundation.domain.events import Event


@dataclass
class RegisterDeviceEvent(Event):
    """Register Device Event."""

    name: str
    last_will: str
    ttl: int
    fire_at: int


@dataclass
class RemoveDeviceEvent(Event):
    """Remove Device Event."""


@dataclass
class KeepAliveDeviceEvent(Event):
    """Keep Alive Device Event."""

    fire_at: int


@dataclass
class ShutDownDeviceEvent(Event):
    """Shutdown Device Event."""

    uuid: str
