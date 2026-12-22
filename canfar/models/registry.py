"""Credentials for a Container Registry, and records of the discovery."""

from __future__ import annotations

import os
from base64 import b64encode
from typing import Annotated, Any, Literal
from urllib.parse import urlsplit

from pydantic import (
    AnyUrl,
    BaseModel,
    BeforeValidator,
    ConfigDict,
    Field,
    SecretStr,
)

DEFAULT_REGISTRY_HOST = "images.canfar.net"
"""Container Registry of images that name none."""

ProbeStatus = Literal["pending", "connected", "timeout", "unreachable", "error"]
"""Progress of the discovery for one Server. All but ``pending`` are final."""


class IVOARegistry(BaseModel):
    """The answer of a registry. Only the discovery uses it.

    Registries of the International Virtual Observatory Alliance (IVOA) list services.
    """

    name: str = Field(description="Name of the registry.")
    content: str = Field(description="The answer, one service in each line.")
    source: str | None = Field(None, description="Web address of the registry.")
    development: bool = Field(
        default=False, description="Whether it is a test registry."
    )
    success: bool = Field(default=True, description="Whether it answered.")
    error: str | None = Field(None, description="Why it did not answer.")


class Server(BaseModel):
    """A service that an IVOA registry lists. Only the discovery uses it.

    Saved Servers are [`canfar.models.http.Server`][canfar.models.http.Server].
    """

    registry: str = Field(description="Web address of the registry, or its name.")
    development: bool = Field(
        default=False, description="Whether it is a test service."
    )
    uri: str = Field(description="IVOA URI.")
    url: str = Field(description="Web address.")
    status: int | None = Field(None, description="HTTP status, if it answered.")
    failure: Literal["timeout", "unreachable"] | None = Field(
        None, description="Why it did not answer."
    )
    name: str | None = Field(None, description="Server Name, if it is known.")


class ServerProbe(BaseModel):
    """Progress of the discovery for one Server.

    [`canfar.server.discover`][canfar.server.discover] passes these to ``on_probe``:
    one when a registry lists the Server, and one when the answer is known.
    """

    model_config = ConfigDict(frozen=True)

    name: str = Field(description="Server Name.")
    uri: str = Field(description="IVOA URI.")
    url: str = Field(description="Web address.")
    status: ProbeStatus = Field(
        description=(
            "`pending` until the Server answers, and then `connected`. You cannot use "
            "a Server with the status `timeout`, `unreachable` or `error`."
        )
    )
    detail: str | None = Field(None, description="What went wrong.")


def parse_host(value: Any) -> Any:
    """Return the ``host`` or ``host:port`` of a Container Registry address.

    A value that is neither a text nor a URL comes back unchanged, and Pydantic then
    rejects it.

    Raises:
        ValueError: The value has another scheme than ``http(s)``, a path, or no host.
    """
    if isinstance(value, AnyUrl):
        value = str(value)
    if not isinstance(value, str):
        return value
    text = value.strip()
    parts = urlsplit(text if "://" in text else f"//{text}")
    if (
        parts.scheme not in {"", "http", "https"}
        or parts.path not in {"", "/"}
        or parts.query
        or parts.fragment
        or parts.username is not None
        or not parts.hostname
    ):
        msg = f"invalid container registry host {value!r}: expected HOST[:PORT]"
        raise ValueError(msg)
    return parts.netloc.lower()


RegistryHost = Annotated[str, BeforeValidator(parse_host)]
"""A Container Registry, as ``host`` or ``host:port``. A web address works too."""


class RegistryCredential(BaseModel):
    """Name and secret for the private images of one Container Registry."""

    model_config = ConfigDict(frozen=True)

    username: str = Field(
        description="Your name in the registry.",
        min_length=1,
        max_length=255,
        examples=["shinybrar"],
    )
    secret: SecretStr = Field(
        description="Your secret, such as the CLI secret in your Harbor profile.",
        min_length=1,
        max_length=255,
    )

    def header(self) -> str:
        """Encode the credential for a request. The result is not encrypted.

        Returns:
            Value of the ``X-Skaha-Registry-Auth`` header.
        """
        pair = f"{self.username}:{self.secret.get_secret_value()}"
        return b64encode(pair.encode()).decode()


def env_credential() -> RegistryCredential | None:
    """Return ``CANFAR_REGISTRY__USERNAME`` and ``CANFAR_REGISTRY__SECRET``.

    The result is ``None`` unless both are set. They apply to every registry, and CANFAR
    never writes them to the configuration file. Their names can be in upper or lower
    case.

    Raises:
        ValidationError: A value is longer than 255 characters.
    """
    username, secret = (
        next((v.strip() for k, v in os.environ.items() if k.casefold() == name), "")
        for name in ("canfar_registry__username", "canfar_registry__secret")
    )
    if not username or not secret:
        return None
    return RegistryCredential(username=username, secret=SecretStr(secret))
