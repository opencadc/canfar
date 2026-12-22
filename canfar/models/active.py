"""The Authentication Record and the Server that are active."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class ActiveConfig(BaseModel):
    """The Authentication Record and the Server that new clients use."""

    model_config = ConfigDict(str_strip_whitespace=True)

    authentication: str = Field(
        description=(
            "Identity Provider of the active Authentication Record, such as `cadc`."
        ),
    )
    server: str | None = Field(
        default=None,
        description="Server Name of the active Server. `None` when none is active.",
    )
    servers: dict[str, str] = Field(
        default_factory=dict,
        description="Server Name that you used last, for each Identity Provider.",
    )
