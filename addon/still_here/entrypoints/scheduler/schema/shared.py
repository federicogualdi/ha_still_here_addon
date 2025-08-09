"""Shared schemas."""

from pydantic import BaseModel
from pydantic import ConfigDict
from pydantic.alias_generators import to_camel


class BaseSchema(BaseModel):
    """Base model used in all the schemas."""

    model_config = ConfigDict(
        # Allow the usage of the snake case of the fields instead of their aliases
        populate_by_name=True,
        # When serializing/deserializing, convert to and from camel case
        alias_generator=to_camel,
        extra="forbid",
    )
