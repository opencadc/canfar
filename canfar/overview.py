"""CANFAR Overview."""

from __future__ import annotations

import logging
from typing import Self

from defusedxml import ElementTree
from httpx2 import URL
from pydantic import model_validator

from canfar.client import HTTPClient

log = logging.getLogger(__name__)


class Overview(HTTPClient):
    """Overview of the CANFAR Server.

    This class is a subclass of the `HTTPClient` class and inherits its
    attributes and methods.

    Examples:
        >>> from canfar.overview import Overview
        >>> overview = Overview()
        >>> overview.availability()
        True
    """

    @model_validator(mode="after")
    def _update_base_url(self) -> Self:
        """Point both clients at the unversioned overview endpoint."""
        base = URL(str(self.client.base_url).split("/v", maxsplit=1)[0])
        self.client.base_url = self.asynclient.base_url = base
        return self

    def availability(self) -> bool:
        """Check if the server backend is available.

        Returns:
            bool: True if the server is available, False otherwise.
        """
        data = self.client.get("availability").text
        if not data:
            log.error("No data returned from availability endpoint.")
            return False
        root = ElementTree.fromstring(data)
        namespace = "{http://www.ivoa.net/xml/VOSIAvailability/v1.0}"
        available = root.findtext(f".//{namespace}available")
        if not available:
            log.error("No availability information found in the response.")
            return False
        note = root.findtext(f".//{namespace}note")
        log.info(note or "No additional information provided.")
        return available == "true"
