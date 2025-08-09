"""Scheduler Task that will fire the keep-alive request."""

import threading
import uuid

from collections.abc import Callable

from apscheduler.schedulers.background import BackgroundScheduler

from addon.still_here.core.domain import commands
from addon.still_here.entrypoints.scheduler.dependencies import get_bus
from addon.still_here.foundation.utils import install_signal_handlers
from addon.still_here.messagebus import MessageBus
from addon.still_here.settings import get_logger
from addon.still_here.settings import settings

logger = get_logger()


class FirePoller:
    """Run command when trigger is hit."""

    def __init__(self, _bus_provider: Callable[[], MessageBus], device_uuid: str, interval_sec: int):
        """Initialize the FirePoller.

        Args:
            _bus_provider (MessageBus): provider of the Message bus that will handle commands
            device_uuid (str): UUID of the device.
            interval_sec (int): Polling interval in seconds.
        """
        self._bus_provider = _bus_provider
        self.uuid = device_uuid
        self.interval_sec = interval_sec
        self.token: str | None = None

    @property
    def bus(self) -> MessageBus:
        """Retrieve a Message Bus instance from the instance provider."""
        # Obtain the bus bound to the current worker thread
        return self._bus_provider()

    def register_device(self):
        """Run command to send the register device message."""
        cmd = commands.RegisterDeviceCommand(
            uuid=self.uuid,
            name="name",
            last_will="last_will",
            ttl=200,
        )
        self.bus.handle(cmd)

    def keep_alive_device(self):
        """Run command to send the keep-alive device message."""
        cmd = commands.KeepAliveDeviceCommand(
            uuid=self.uuid,
        )
        self.bus.handle(cmd)

    def check_and_fire(self):
        """Run command to send the keep-alive message."""
        logger.info("Scheduler fire event")

        if not self.token:
            self.token = "TOKEN"  # noqa: S105
            self.register_device()

        self.keep_alive_device()


def start():
    """Start the background scheduler for sending keep-alive message.

    This function initializes and starts an APScheduler `BackgroundScheduler` that runs the `check_and_fire` task at a
    fixed interval.

    The scheduler is non-blocking and runs in the background thread.

    Note:
        Make sure this is called once during application startup to avoid multiple schedulers running concurrently.
    """
    device_uuid = str(uuid.uuid1())
    poller = FirePoller(
        _bus_provider=get_bus,
        device_uuid=device_uuid,
        interval_sec=settings.task_interval_sec,
    )
    scheduler = BackgroundScheduler()
    scheduler.add_job(poller.check_and_fire, "interval", seconds=poller.interval_sec, max_instances=1)
    scheduler.start()

    logger.info(f"Keep-alive scheduler started (every {poller.interval_sec}s).")

    # block main thread and wait for shutdown
    stop_event = threading.Event()

    def _shutdown():
        logger.info("Stopping addon...")
        try:
            msg = commands.ShutdownCommand(device_uuid)
            get_bus().handle(msg)
            scheduler.shutdown(wait=False)
        finally:
            stop_event.set()

    install_signal_handlers(_shutdown)

    # Block the main thread so the background scheduler can run “forever”
    stop_event.wait()


if __name__ == "__main__":
    start()
