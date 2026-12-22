"""Get available resources from the canfar server."""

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
                guaranteed share (``defaultRequest``) and the limit
                (``defaultLimit``) of a flexible Session, and the amounts that a
                fixed one can take (``options``). ``gpus`` holds the GPU counts, and
                ``maxInteractiveSessions`` how many interactive Sessions you can
                have. A Server can leave out keys.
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
