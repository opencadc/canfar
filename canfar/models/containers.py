"""Container Images that a Server offers."""

from __future__ import annotations

from pydantic import BaseModel, Field


class Image(BaseModel):
    """A Container Image that you can launch."""

    id: str = Field(
        ...,
        description="Full name, such as `images.canfar.net/skaha/astroml:latest`.",
    )
    types: list[str] = Field(
        default_factory=list, description="Kinds of Session that it works for."
    )
    digest: str = Field(
        ...,
        description=(
            "Checksum of this version of the image. A tag can move to another version."
        ),
    )
