"""List the Container Images of a Science Platform Server."""

from __future__ import annotations

from canfar.client import HTTPClient
from canfar.models.containers import Image


class Images(HTTPClient):
    """List the Container Images that a Science Platform Server can launch.

    Both methods can also raise [login errors][login-errors].
    """

    def fetch(self, kind: str | None = None) -> list[str]:
        """List the names of the images.

        Args:
            kind: Keep only images for this [kind][canfar.models.types.Kind] of
                Session. ``None`` keeps them all.

        Returns:
            Names with their host and tag, as ``Session.create`` takes them.

        Raises:
            httpx2.HTTPError: The request failed, or the Server refused it.
            json.JSONDecodeError: The reply is not JSON.

        Examples:
            >>> from canfar.images import Images
            >>> with Images() as images:
            ...     print(images.fetch(kind="headless"))
            ['images.canfar.net/skaha/astroml:latest']
        """
        data: dict[str, str] = {}
        if kind:
            data["type"] = kind
        response = self.client.get("image", params=data)
        payload: list[dict[str, str]] = response.json()
        return [str(image["id"]) for image in payload]

    def details(self) -> list[Image]:
        """List the images with their kinds and digests.

        Returns:
            One [`Image`][canfar.models.containers.Image] for each name.

        Raises:
            httpx2.HTTPError: The request failed, or the Server refused it.
            json.JSONDecodeError: The reply is not JSON.
            pydantic.ValidationError: The Server sent an image without its name or
                digest.

        Examples:
            >>> from canfar.images import Images
            >>> with Images() as images:
            ...     for image in images.details():
            ...         print(image.id, image.types)
            images.canfar.net/skaha/astroml:latest ['headless', 'notebook']
        """
        response = self.client.get("image")
        payload: list[dict[str, object]] = response.json()
        return [Image.model_validate(item) for item in payload]
