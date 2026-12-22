"""The login and the Server that are selected now."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class ActiveConfig(BaseModel):
    """The login and the Server that new clients use."""

    model_config = ConfigDict(str_strip_whitespace=True)

    authentication: str = Field(
        description="Identity Provider of the active login, such as `cadc`.",
    )
    server: str | None = Field(
        default=None,
        description="Server Name of the active Server. `None` when none is selected.",
    )
    servers: dict[str, str] = Field(
        default_factory=dict,
        description="Server Name that you used last, for each Identity Provider.",
    )
