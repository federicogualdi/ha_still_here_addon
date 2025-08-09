"""PS settings."""

import sys

from loguru import logger
from pydantic import Field
from pydantic_settings import BaseSettings
from pydantic_settings import SettingsConfigDict


class Settings(BaseSettings):
    """Application settings.

    Args:
        BaseSettings (BaseSettings): pydantic BaseSettings class
    """

    model_config = SettingsConfigDict(case_sensitive=True)

    debug: bool = Field(False, validation_alias="DEBUG")
    wait_for_debugger_connected: bool = Field(False, validation_alias="WAIT_FOR_DEBUGGER")
    log_level: str = Field("INFO", validation_alias="LOG_LEVEL")
    enable_auth: bool = Field(True, validation_alias="ENABLE_AUTH")

    task_interval_sec: int = Field(180, validation_alias="TASK_INTERVAL_SEC")

    def __init__(self, *args, **kwargs) -> None:
        """Init settings."""
        super().__init__(*args, **kwargs)
        self._set_log_level()

    def _set_log_level(self):
        try:
            logger.remove(0)
        except ValueError:
            logger.debug("No default logger found, already removed")
        try:
            # create only one logger sink, if not already created
            if not logger._core.handlers:  # noqa: SLF001
                logger.add(sys.stderr, level=self.log_level)
                logger.debug(f"Logger initialized in this component with log level: {self.log_level}")
            else:
                logger.debug("Logger already initialized in another component, use that one")
        except ValueError:
            logger.exception("Error setting log level")


settings = Settings()


def get_logger():  # noqa: ANN201
    """Get logger."""
    return logger
