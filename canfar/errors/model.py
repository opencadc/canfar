"""Details of an error, for programs."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class StructuredError(BaseModel):
    """What went wrong, in a form that programs can read."""

    model_config = ConfigDict(extra="forbid")

    code: str = Field(
        description="Name of the error, such as `authentication.required`. It never "
        "changes, so compare this and not the message."
    )
    message: str = Field(description="What happened, for people to read.")
    hint: str | None = Field(default=None, description="What to do about it.")


class LoggingEnvironmentError(StructuredError):
    """A logging environment variable has an invalid value."""

    env_var: str = Field(description="Name of the environment variable.")
    provided_value: str = Field(description="Value that it has.")
    expected: list[str] = Field(description="Values that it accepts.")
