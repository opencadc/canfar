"""Read the resources that a Science Platform Server offers."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from canfar.client import HTTPClient

if TYPE_CHECKING:
    from httpx2 import Response


class Context(HTTPClient):
    """Read what a Science Platform Server offers to Sessions.

    The method can also raise [login errors][login-errors].
    """

    def resources(self) -> dict[str, Any]:
        """Get the CPU, memory and GPU amounts that a Session can request.

        Returns:
            The reply of the Server, unchanged. ``cores`` and ``memoryGB`` hold the
                guaranteed share of a flexible Session as ``defaultRequest``, its limit
                as ``defaultLimit``, and the amounts for a fixed Session as ``options``.
                ``gpus`` holds the possible GPU counts, and ``maxInteractiveSessions``
                is the number of interactive Sessions that you can have. A Server can
                leave out keys.
                [`ServerResources.from_context`][canfar.models.http.ServerResources.from_context]
                turns the reply into ranges.

        Raises:
            httpx2.HTTPError: The request failed, or the Server refused it.

        Examples:
            >>> from canfar.context import Context
            >>> with Context() as context:
            ...     memory = context.resources()["memoryGB"]
            ...     print(memory["defaultLimit"], max(memory["options"]))
            32 192
        """
        response: Response = self.client.get(url="context")
        response.raise_for_status()
        return dict(response.json())
