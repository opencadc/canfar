"""Check whether a Science Platform Server is available."""

from __future__ import annotations

import logging
import re

from defusedxml import ElementTree
from httpx2 import URL

from canfar.client import HTTPClient

log = logging.getLogger(__name__)


class Overview(HTTPClient):
    """Ask a Science Platform Server whether it is available.

    The method can also raise [login errors][login-errors].
    """

    def _get_base_url(self) -> URL:
        """Return the address of the Server without its API version."""
        return URL(re.sub(r"/v[\d.]+/?$", "", str(super()._get_base_url())))

    def availability(self) -> bool:
        """Check whether the Server reports itself as available.

        Returns:
            ``True`` if it does. ``False`` if it says no, or if its reply is empty
                or does not say.

        Raises:
            httpx2.HTTPError: The request failed, or the Server refused it.
            xml.etree.ElementTree.ParseError: The reply is not valid XML.

        Examples:
            >>> from canfar.overview import Overview
            >>> with Overview() as overview:
            ...     print(overview.availability())
            True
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
