"""Science Platform Servers, their storage and their limits."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Annotated, Any, Self

from pydantic import (
    AnyHttpUrl,
    AnyUrl,
    BaseModel,
    ConfigDict,
    Field,
    TypeAdapter,
    ValidationError,
    field_validator,
    model_validator,
)

LOCAL = "local"
"""Storage Identifier of the computer that runs the program."""


class VOSpaceService(BaseModel):
    """A storage of a Server, which ``canfar.storage`` can open."""

    model_config = ConfigDict(extra="forbid")

    uri: AnyUrl = Field(
        description="Name in the registry of the International Virtual Observatory "
        "Alliance (IVOA), such as `ivo://cadc.nrc.ca/arc`."
    )
    url: AnyHttpUrl = Field(description="Web address.")

    @field_validator("url")
    @classmethod
    def _reject_capabilities_endpoint(cls, url: AnyHttpUrl) -> AnyHttpUrl:
        """Require the VOSpace base endpoint rather than its capabilities URL."""
        if (url.path or "").rstrip("/").endswith("/capabilities"):
            msg = "VOSpace Service base URL must not end with /capabilities."
            raise ValueError(msg)
        return url


class ResourceRange(BaseModel):
    """The smallest and the largest amount."""

    model_config = ConfigDict(extra="forbid")

    min: int = Field(title="Minimum", description="Smallest value.", ge=0)
    max: int = Field(title="Maximum", description="Largest value.", ge=0)

    @model_validator(mode="after")
    def _check_order(self) -> Self:
        """Reject a range whose minimum exceeds its maximum."""
        if self.min > self.max:
            msg = f"Minimum {self.min} exceeds maximum {self.max}."
            raise ValueError(msg)
        return self

    def __str__(self) -> str:
        """Return ``min-max``, or one value when both bounds match."""
        return str(self.min) if self.min == self.max else f"{self.min}-{self.max}"


class SessionResources(BaseModel):
    """CPU and memory limits for one Session."""

    model_config = ConfigDict(extra="forbid")

    cores: ResourceRange | None = Field(
        default=None,
        title="CPU Cores",
        description="CPU cores. `None` when the Server does not tell.",
    )
    ram: ResourceRange | None = Field(
        default=None,
        title="RAM (GB)",
        description="Memory in GB. `None` when the Server does not tell.",
    )


class ServerResources(BaseModel):
    """What a Session can get on a Server.

    ``None`` means that the Server does not tell.
    """

    model_config = ConfigDict(extra="forbid")

    flexible: SessionResources = Field(
        default_factory=SessionResources,
        title="Flexible Resources",
        description=(
            "For a launch without `cores` and `ram`: the guaranteed share (`min`) "
            "and the most that it can use (`max`)."
        ),
    )
    fixed: SessionResources = Field(
        default_factory=SessionResources,
        title="Fixed Resources",
        description=(
            "For a launch with `cores` and `ram`: the smallest (`min`) and the "
            "largest (`max`) amount that the Server accepts."
        ),
    )
    gpus: ResourceRange | None = Field(
        default=None,
        title="GPUs",
        description="GPUs. Both ends are 0 when the Server has none.",
    )
    sessions: int | None = Field(
        default=None,
        title="Interactive Session Limit",
        description=(
            "Interactive Sessions that you can have at a time. `headless` ones do "
            "not count."
        ),
        ge=1,
    )

    @classmethod
    def from_context(cls, payload: Mapping[str, Any]) -> Self:
        """Read the limits from the reply of a Server.

        Args:
            payload: What [`Context.resources`][canfar.context.Context.resources]
                returns.

        Returns:
            The limits. Those that are missing or unreadable are ``None``.

        Raises:
            ValueError: ``payload`` has no limit that this client knows.

        Examples:
            >>> from canfar.models.http import ServerResources
            >>> ServerResources.from_context(
            ...     {
            ...         "cores": {
            ...             "defaultRequest": 1,
            ...             "defaultLimit": 2,
            ...             "options": [1, 2, 4],
            ...         },
            ...         "gpus": {"options": []},
            ...     }
            ... ).fixed.cores
            ResourceRange(min=1, max=4)
        """
        cores = _section(payload, "cores")
        memory = _section(payload, "memoryGB")
        resources = cls(
            flexible=SessionResources(
                cores=_bounds(cores.get("defaultRequest"), cores.get("defaultLimit")),
                ram=_bounds(memory.get("defaultRequest"), memory.get("defaultLimit")),
            ),
            fixed=SessionResources(
                cores=_span(cores.get("options")),
                ram=_span(memory.get("options")),
            ),
            gpus=_span(
                _section(payload, "gpus").get("options"),
                empty=ResourceRange(min=0, max=0),
            ),
            sessions=_sessions(payload.get("maxInteractiveSessions")),
        )
        if resources == cls():
            msg = "Context payload advertises no recognizable resource limits."
            raise ValueError(msg)
        return resources


_OPTIONS = TypeAdapter(list[int])
_SESSIONS = TypeAdapter(Annotated[int, Field(ge=1)])


def _section(payload: Mapping[str, Any], key: str) -> Mapping[str, Any]:
    """Return one resource section of a context payload, or an empty mapping."""
    section = payload.get(key)
    return section if isinstance(section, Mapping) else {}


def _bounds(low: object, high: object) -> ResourceRange | None:
    """Return an inclusive range, or None when a bound is missing or invalid."""
    try:
        return ResourceRange.model_validate({"min": low, "max": high})
    except ValidationError:
        return None


def _span(
    options: object,
    *,
    empty: ResourceRange | None = None,
) -> ResourceRange | None:
    """Return the smallest-to-largest range of advertised options."""
    try:
        values = _OPTIONS.validate_python(options)
    except ValidationError:
        return None
    if not values:
        return empty
    return _bounds(min(values), max(values))


def _sessions(value: object) -> int | None:
    """Return a positive Session count, or None when missing or invalid."""
    try:
        return _SESSIONS.validate_python(value)
    except ValidationError:
        return None


class Server(BaseModel):
    """A Science Platform Server, as the configuration file saves it."""

    model_config = ConfigDict(
        title="CANFAR Client Server Configuration",
        extra="forbid",
        json_schema_mode_override="serialization",
        str_strip_whitespace=True,
        str_min_length=1,
    )

    name: str | None = Field(
        default=None,
        title="Server Name",
        description="Server Name, such as `canfar`.",
        examples=["SRCnet-Sweden", "SRCnet-UK-CAM"],
        min_length=1,
        max_length=256,
        validate_default=False,
    )
    uri: AnyUrl | None = Field(
        default=None,
        title="Server URI identifier",
        description="IVOA URI, such as `ivo://cadc.nrc.ca/skaha`. It stays the same "
        "when the address changes.",
        examples=["ivo://swesrc.chalmers.se/skaha", "ivo://canfar.cam.uksrc.org/skaha"],
    )
    url: AnyHttpUrl | None = Field(
        default=None,
        title="Server URL",
        description="Web address, without the API version. A client needs both, "
        "as in `https://ws-uv.canfar.net/skaha/v1`.",
        examples=[
            "https://services.swesrc.chalmers.se/skaha",
            "https://canfar.cam.uksrc.org/skaha",
        ],
    )
    version: str | None = Field(
        default=None,
        title="API Version",
        description="API version, such as `v1`.",
        pattern=r"^v\d+(?:\.\d+)*$",
        examples=["v0", "v1", "v2"],
        min_length=2,
        max_length=8,
    )
    auths: list[Annotated[str, Field(max_length=256)]] | None = Field(
        default=None,
        title="Supported Auth Modes",
        description="Ways to log in that the Server accepts.",
        examples=["oidc", "token", "x509"],
    )
    idp: str | None = Field(
        default=None,
        title="Identity Provider Key",
        description="Identity Provider that the Server belongs to.",
        min_length=1,
        max_length=64,
    )
    storage: dict[str, VOSpaceService] = Field(
        default_factory=dict,
        title="VOSpace Services",
        description="Storage of the Server, by Storage Identifier.",
    )
    resources: ServerResources | None = Field(
        default=None,
        title="Session Resources",
        description="What a Session can get. `None` when it is not known.",
    )

    @field_validator("storage", mode="before")
    @classmethod
    def _validate_storage_identifiers(cls, value: Any) -> Any:
        """Normalize and validate Storage Identifiers before key transforms."""
        if not isinstance(value, dict):
            return value

        normalized: dict[str, Any] = {}
        originals: dict[str, Any] = {}
        for original, service in value.items():
            name = original.strip() if isinstance(original, str) else ""
            if (
                not name
                or name == LOCAL
                or name.startswith("-")
                or not set(":\x00\r\n").isdisjoint(original)
            ):
                msg = (
                    f"Invalid Storage Identifier {original!r}: after whitespace "
                    "normalization it must be non-empty, differ from reserved "
                    f"'{LOCAL}', contain no colon, NUL, or newline, and not start "
                    "with '-'."
                )
                raise ValueError(msg)
            if name in normalized:
                msg = (
                    f"Storage Identifiers {originals[name]!r} and {original!r} "
                    f"both normalize to {name!r}; use unique names."
                )
                raise ValueError(msg)
            normalized[name], originals[name] = service, original
        return normalized
