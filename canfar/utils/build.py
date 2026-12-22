"""Build the requests and parameters of Session launches."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from canfar.models.session import CreateRequest, FetchRequest

if TYPE_CHECKING:
    from canfar.models.types import Kind, Status


def fetch_parameters(
    kind: Kind | None = None,
    status: Status | None = None,
) -> dict[str, Any]:
    """Return the query of a request for Sessions, without filters that are ``None``."""
    return FetchRequest(kind=kind, status=status).model_dump(  # ty: ignore[unknown-argument]
        exclude_none=True, by_alias=True
    )


def create_request(  # noqa: PLR0917
    name: str | CreateRequest,
    image: str | None = None,
    cores: int | None = None,
    ram: int | None = None,
    kind: Kind = "headless",
    gpu: int | None = None,
    cmd: str | None = None,
    args: str | None = None,
    env: dict[str, Any] | None = None,
    replicas: int = 1,
    *,
    private: bool = False,
) -> CreateRequest:
    """Return the checked request for the arguments of ``Session.create``.

    Raises:
        TypeError: ``image`` is missing, or ``private`` comes with a ``CreateRequest``,
            which has its own.
    """
    if isinstance(name, CreateRequest):
        if private:
            msg = "set private on the CreateRequest instead of passing private=True"
            raise TypeError(msg)
        return name
    if image is None:
        msg = "image is required when creating a Session from scalar arguments"
        raise TypeError(msg)
    return CreateRequest(
        name=name,
        image=image,
        cores=cores,
        ram=ram,
        kind=kind,
        gpus=gpu,
        cmd=cmd,
        args=args,
        env=env,
        replicas=replicas,
        private=private,
    )


def create_parameters(specification: CreateRequest) -> list[list[tuple[str, Any]]]:
    """Return the form data for each replica.

    With several replicas, each name ends with the number of its replica.
    """
    data: dict[str, Any] = specification.model_dump(exclude_none=True, by_alias=True)
    environment = data.pop("env", {})
    payloads: list[list[tuple[str, Any]]] = []
    replica_count = specification.replicas
    for replica in range(replica_count):
        data["name"] = (
            specification.name
            if replica_count == 1
            else f"{specification.name}-{replica + 1}"
        )
        replica_environment = environment | {
            "REPLICA_ID": str(replica + 1),
            "REPLICA_COUNT": str(replica_count),
        }
        payload = list(data.items())
        payload.extend(
            ("env", f"{key}={value}") for key, value in replica_environment.items()
        )
        payloads.append(payload)
    return payloads
