"""Error of the Server Selection. It loads no HTTP library."""

from __future__ import annotations


class ServerSelectorError(ValueError):
    """No Server has this name or URI, or no Server is selected.

    Attributes:
        hint (str | None): What to do about it.
    """

    def __init__(self, message: str, *, hint: str | None = None) -> None:
        super().__init__(message)
        self.hint = hint
