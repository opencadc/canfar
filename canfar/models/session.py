"""What you send to launch or list Sessions, and what comes back."""

from __future__ import annotations

import contextlib
import warnings
from datetime import datetime
from typing import Any, Self, get_args

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    ValidationInfo,
    field_validator,
    model_validator,
)

from canfar.models.registry import DEFAULT_REGISTRY_HOST
from canfar.models.types import Kind, Status


class CreateRequest(BaseModel):
    """A launch, checked before it is sent.

    [`Session.create`][canfar.sessions.Session.create] takes one instead of its other
    arguments. ``gpu`` is called ``gpus`` here.

    Raises:
        pydantic.ValidationError: A value is out of range, or not allowed for this
            ``kind``.

    Examples:
        >>> from canfar.models.session import CreateRequest
        >>> launch = CreateRequest(
        ...     name="explore-m31", image="skaha/astroml", kind="notebook"
        ... )
        >>> launch.image
        'images.canfar.net/skaha/astroml:latest'
    """

    name: str = Field(
        ...,
        description="Name of the Session, made of letters, digits and hyphens. The "
        "Server stores it in lower case.",
        examples=["canfar-test"],
    )
    private: bool = Field(
        default=False,
        description=(
            "Send your credential for the Container Registry of `image`, which must "
            "then name its host."
        ),
        exclude=True,
    )
    image: str = Field(
        ...,
        description=(
            "Container Image. Without a host it comes from `images.canfar.net`, and "
            "without a tag it is `latest`."
        ),
        examples=["skaha/astroml:latest"],
    )
    cores: int | None = Field(None, description="CPU cores to reserve.", ge=1, le=256)
    ram: int | None = Field(None, description="Memory to reserve in GB.", ge=1, le=512)
    kind: Kind = Field(
        ...,
        description="Kind of Session.",
        examples=["headless", "notebook"],
        serialization_alias="type",
    )
    gpus: int | None = Field(None, description="GPUs to reserve.", ge=1, le=28)
    cmd: str | None = Field(
        None, description="Command that a `headless` Session runs.", examples=["ls"]
    )
    args: str | None = Field(
        None, description="Arguments for `cmd`, as one string.", examples=["-la"]
    )
    env: dict[str, Any] | None = Field(
        None,
        description="Environment variables for a `headless` Session.",
        examples=[{"FOO": "BAR"}],
    )
    replicas: int = Field(
        1,
        description=(
            "Number of Sessions to launch. `desktop` and `firefly` allow only one."
        ),
        ge=1,
        le=256,
        exclude=True,
    )

    model_config = ConfigDict(validate_assignment=True, populate_by_name=True)

    @model_validator(mode="after")
    def _validate_headless(self) -> Self:
        """Validate that cmd, args and env are only used for headless sessions."""
        if (self.cmd or self.args or self.env) and self.kind != "headless":
            msg = "cmd, args, env only allowed for headless sessions."
            raise ValueError(msg)
        return self

    @field_validator("kind", mode="after")
    @classmethod
    def _validate_kind(cls, value: Kind, context: ValidationInfo) -> Kind:
        """Warn when options that firefly and desktop sessions ignore are set."""
        ignored = ("cmd", "args", "cores", "ram")
        if value in {"firefly", "desktop"} and any(map(context.data.get, ignored)):
            warnings.warn(
                f"cmd, args, cores and ram ignored for {value} sessions.",
                stacklevel=2,
            )

        return value

    @field_validator("replicas")
    @classmethod
    def _validate_replicas(cls, value: int, context: ValidationInfo) -> int:
        """Reject several replicas of a session kind that runs only once."""
        kind: str = context.data.get("kind", "")
        if kind in {"firefly", "desktop"} and value > 1:
            msg = f"multiple replicas invalid for {kind} sessions."
            raise ValueError(msg)
        return value

    @model_validator(mode="after")
    def _normalize_image_reference(self) -> Self:
        normalized = _normalize_image(self.image, private=self.private)
        if normalized != self.image:
            self.image = normalized
        return self

    @property
    def registry_host(self) -> str:
        """Container Registry of ``image``, as ``host`` or ``host:port``."""
        return self.image.split("/", 1)[0].lower()


def _names_host(segment: str) -> bool:
    """A first segment is a host when it contains '.' or ':', or it is localhost."""
    return "." in segment or ":" in segment or segment == "localhost"


def _with_tag(image: str) -> str:
    return image if ":" in image.rsplit("/", 1)[-1] else f"{image}:latest"


def _normalize_image(value: str, *, private: bool) -> str:
    msg = "invalid image container reference: "
    msg += "must follow the format [registry/]repository/image[:tag]"
    splits = value.split("/")
    if len(splits) < 2 or len(splits) > 3:
        raise ValueError(msg)
    if private:
        if not _names_host(splits[0]):
            msg = "private images must name their registry host as "
            msg += "HOST/PROJECT/IMAGE[:TAG]."
            if len(splits) == 2:
                msg += f" Did you mean {_with_tag(f'{DEFAULT_REGISTRY_HOST}/{value}')}?"
            raise ValueError(msg)
    elif len(splits) == 2:
        value = f"{DEFAULT_REGISTRY_HOST}/{value}"
    return _with_tag(value)


class FetchRequest(BaseModel):
    """A filter for the list of Sessions."""

    kind: Kind | None = Field(
        None,
        description="Keep only this kind of Session.",
        examples=["headless"],
        alias="type",
    )
    status: Status | None = Field(
        None,
        description="Keep only Sessions with this status.",
        examples=["Running"],
    )

    model_config = ConfigDict(validate_assignment=True, populate_by_name=True)


class FetchResponse(BaseModel):
    """The details of one Session.

    [`Session.fetch`][canfar.sessions.Session.fetch] and
    [`Session.info`][canfar.sessions.Session.info] return dictionaries with these keys.
    All values are text, except ``supplementalGroups`` and ``isFixedResources``. The
    Server can leave out keys, or send others. This model fills the gaps, turns times
    into ``datetime``, and keeps the other keys.

    Examples:
        >>> from canfar.models.session import FetchResponse
        >>> record = {
        ...     "id": "ikvp1jtp",
        ...     "userid": "astronomer",
        ...     "runAsUID": "10024",
        ...     "runAsGID": "10024",
        ...     "supplementalGroups": [34241],
        ...     "image": "images.canfar.net/skaha/astroml:latest",
        ...     "type": "headless",
        ...     "status": "Running",
        ...     "name": "fit-m31",
        ...     "startTime": "2026-12-21T17:04:31Z",
        ...     "expiryTime": "2027-01-04T17:04:31Z",
        ...     "connectURL": "",
        ...     "requestedRAM": "8.59",
        ...     "requestedCPUCores": "2",
        ...     "requestedGPUCores": "0",
        ...     "ramInUse": "0.42",
        ...     "cpuCoresInUse": "0.125",
        ...     "isFixedResources": True,
        ... }
        >>> session = FetchResponse.model_validate(record)
        >>> print(session.expiryTime - session.startTime)
        14 days, 0:00:00
    """

    model_config = ConfigDict(extra="allow")

    id: str = Field("Unknown", description="Session ID.")
    userid: str | None = Field(None, description="Name of the user who launched it.")
    runAsUID: str | None = Field(None, description="Numeric ID of that user.")
    runAsGID: str | None = Field(None, description="Numeric ID of the main group.")
    supplementalGroups: list[int] = Field(
        default_factory=list, description="Numeric IDs of the other groups."
    )
    appid: str | None = Field(
        None, description="ID of the program, for one inside a desktop."
    )
    image: str | None = Field(None, description="Container Image that it runs.")
    type: Kind = Field("headless", description="Kind of Session.")
    status: str = Field(
        "Unknown", description="State of the Session. `Unknown` when it is missing."
    )
    name: str = Field(
        "Unknown", description="Name that it was launched with, in lower case."
    )
    startTime: datetime | None = Field(None, description="When it started, in UTC.")
    expiryTime: datetime | None = Field(
        None, description="When the Server will stop it, in UTC."
    )
    connectURL: str | None = Field(None, description="Address to open in a browser.")
    requestedRAM: str | None = Field(
        None,
        description="Reserved memory in GB of `10**9` bytes, so `ram=8` becomes "
        "`8.59`.",
    )
    requestedCPUCores: str | None = Field(None, description="Reserved CPU cores.")
    requestedGPUCores: str | None = Field(None, description="Reserved GPUs.")
    ramInUse: str | None = Field(
        None, description="Memory in use, in GB of `10**9` bytes."
    )
    gpuRAMInUse: str | None = Field(None, description="GPU memory in use.")
    cpuCoresInUse: str | None = Field(None, description="CPU cores in use.")
    gpuUtilization: str | None = Field(None, description="GPU load.")
    isFixedResources: bool = Field(
        default=True,
        description=(
            "`True` when memory was reserved at the launch, `False` for a flexible "
            "Session."
        ),
    )
    anomalies: list[str] = Field(
        default_factory=list,
        repr=False,
        exclude=True,
        description="Notes on values that were missing or unreadable.",
    )

    @field_validator("type", mode="before")
    @classmethod
    def _validate_type(cls, v: Any) -> str:
        """Validate type field, fall back to 'headless' if invalid."""
        return v if isinstance(v, str) and v in get_args(Kind) else "headless"

    @field_validator("supplementalGroups", mode="before")
    @classmethod
    def _validate_supplemental_groups(cls, v: Any) -> list[int]:
        """Coerce supplemental groups to list of integers."""
        if not isinstance(v, list):
            return []
        result = []
        for item in v:
            with contextlib.suppress(ValueError, TypeError):
                result.append(int(item))
        return result

    @field_validator("startTime", "expiryTime", mode="before")
    @classmethod
    def _validate_datetime(cls, v: Any) -> datetime | None:
        """Parse datetime fields, return None if invalid."""
        if isinstance(v, datetime):
            return v
        try:
            text = v.replace("Z", "+00:00")
            return datetime.fromisoformat(text)
        except (AttributeError, TypeError, ValueError):
            return None

    @field_validator("id", "name", "status", mode="before")
    @classmethod
    def _validate_string_fields(cls, v: Any) -> str:
        """Validate string fields, default to 'Unknown' if missing."""
        return "Unknown" if v in (None, "", []) else str(v)

    @model_validator(mode="after")
    def _collect_anomalies(self) -> Self:
        """Collect anomalies for missing or invalid fields."""
        notes = [
            f"missing {field} in response"
            for field in ("id", "name")
            if getattr(self, field) == "Unknown"
        ] + [
            f"missing or invalid {field} in response"
            for field in ("startTime", "expiryTime", "ramInUse", "cpuCoresInUse")
            if not getattr(self, field)
        ]
        if notes:
            self.anomalies = self.anomalies + notes
        return self
