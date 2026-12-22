"""CANFAR Overview."""

from __future__ import annotations

import logging
import re

from defusedxml import ElementTree
from httpx2 import URL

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

    def _get_base_url(self) -> URL:
        """Return the Server's address without its API version."""
        return URL(re.sub(r"/v[\d.]+/?$", "", str(super()._get_base_url())))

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
