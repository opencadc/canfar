"""Errors of the Session clients."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from httpx2 import HTTPError


class RegistryCredentialsRequired(Exception):  # noqa: N818
    """A private launch needs a credential for the Container Registry of the image.

    Nothing was sent. Save a credential with ``canfar registry login HOST``, or set
    ``CANFAR_REGISTRY__USERNAME`` and ``CANFAR_REGISTRY__SECRET``.

    Attributes:
        host (str): The Container Registry, as ``host`` or ``host:port``.
    """

    def __init__(self, host: str) -> None:
        """Store the name of the registry.

        Args:
            host: The Container Registry, as ``host`` or ``host:port``.
        """
        self.host = host
        super().__init__(
            f"No container registry credential for {host}. "
            f"Run `canfar registry login {host}`, or set "
            "CANFAR_REGISTRY__USERNAME and CANFAR_REGISTRY__SECRET."
        )


class SessionRequestError(Exception):
    """Some requests of a method failed, and its ``errors`` policy is ``"raise"``.

    The method sent all its requests, so ``results`` holds what worked. If ``create``
    raises this, use ``results`` to find and delete the Sessions that did start.

    Attributes:
        operation (str): The method, such as ``"create"``. It is ``"destroy"`` for
            ``destroy_with``, and ``"info"`` for ``connect``.
        results (Any): What the method returns with ``errors="ignore"``.
        errors (dict[str | int, httpx2.HTTPError]): The error of each request that
            failed, by Session ID, or by replica number from 1 for ``create``.

    Examples:
        >>> from canfar.exceptions.session import SessionRequestError
        >>> from canfar.sessions import Session
        >>> with Session() as session:
        ...     try:
        ...         session.create(
        ...             "analysis", "skaha/astroml:latest", replicas=3, errors="raise"
        ...         )
        ...     except SessionRequestError as failed:
        ...         print("Started:", failed.results)
        ...         print("Failed:", list(failed.errors))
        Started: ['mrjdtbn9', 'ov6doae7']
        Failed: [3]
    """

    def __init__(
        self,
        operation: str,
        results: Any,
        errors: dict[str | int, HTTPError],
    ) -> None:
        """Store the results and the failures.

        Args:
            operation: The method that failed.
            results: What the method returns with ``errors="ignore"``.
            errors: The error of each request that failed.
        """
        self.operation = operation
        self.results = results
        self.errors = errors
        first_error = next(iter(errors.values())) if errors else None
        if first_error is not None:
            self.__cause__ = first_error
        item_count = len(errors)
        plural = "failure" if item_count == 1 else "failures"
        super().__init__(
            f"{operation} encountered {item_count} {plural}: "
            f"{', '.join(f'{k}: {type(v).__name__}' for k, v in errors.items())}"
        )
