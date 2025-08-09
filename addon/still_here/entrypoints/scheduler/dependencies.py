"""FastAPI dependencies."""

import threading

from typing import cast

from addon.still_here import bootstrap
from addon.still_here.bootstrap import get_device_repository
from addon.still_here.core.service import unit_of_work
from addon.still_here.messagebus import MessageBus
from addon.still_here.settings import get_logger

# logger
logger = get_logger()

thread_bus_map: dict[int, MessageBus] = {}


# here we manage a thread safe messagebus to allow declaring, path operations that communicate
# with libraries that does not support await, as simple "def" (these functions will run in a external threadpool)
# this is to prevent multiple concurrent request using the same unit of work at the same time
# changing attributes on the same instance and affecting other requests
# An alternative way will be to pass a fresh new messagebus per request (slower)
# or we can setup a single messagebus and use it in all the request but declaring all
# the path operations with "async def" preventing them from running in different threads
# (faster single request response but requests will queue and start after the previous has been served)
# The external threadpool will simply manage request in different threads that will be anyway awaited
# by the main coroutine, but requests can start processing concurrently when using "def"
def get_bus() -> MessageBus:
    """Get internal application messagebus.

    Returns:
        MessageBus: application internal messagebus
    """
    logger.debug(f"Application registered messagebuses: {thread_bus_map}")
    thread_id = threading.get_ident()
    # get bus to be used by the thread and register it if not already there
    bus = thread_bus_map.get(thread_id)
    if bus is None:
        thread_bus_map[thread_id] = bootstrap.bootstrap(
            start_orm=False,
            uow=unit_of_work.InMemoryDeviceUnitOfWork(get_device_repository()),
        )
        bus = cast(MessageBus, thread_bus_map.get(thread_id))
    return bus
