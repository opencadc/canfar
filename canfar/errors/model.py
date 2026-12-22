"""Structured error model for machine-readable CLI failures."""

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
    """Structured failure for an invalid CANFAR logging environment value."""

    env_var: str = Field(description="Invalid environment variable name.")
    provided_value: str = Field(description="Rejected environment value.")
    expected: list[str] = Field(description="Accepted logging-level values.")
