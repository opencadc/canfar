"""HTTPX2 hooks that log failed responses as warnings.

The hooks also read the response body. They therefore log an error during the
download, such as ``ReadTimeout``, in the same way as an error status.
"""

import contextlib
import logging
from collections.abc import Generator

from httpx2 import HTTPStatusError, ReadTimeout, RequestError, Response

from canfar.utils.logging import safe_url

log = logging.getLogger(__name__)


@contextlib.contextmanager
def _error_handling() -> Generator[None, None, None]:
    """Log a failed body read or error status as a warning, then re-raise it."""
    try:
        yield
    except ReadTimeout as err:
        log.warning(
            "Failed to receive response within the timeout period. "
            "The server may be overloaded or not responding. URL: %s",
            safe_url(err.request.url),
        )
        raise
    except HTTPStatusError as err:
        log.warning(
            "HTTP %d error for %s %s",
            err.response.status_code,
            err.request.method,
            safe_url(err.request.url),
        )
        raise
    except RequestError as err:
        log.warning(
            "Request error for %s (%s)",
            safe_url(err.request.url),
            type(err).__name__,
        )
        raise


def catch(response: Response) -> None:
    """Read the response body and raise HTTPStatusError for error responses."""
    with _error_handling():
        response.read()
        response.raise_for_status()


async def acatch(response: Response) -> None:
    """Read the response body and raise HTTPStatusError for error responses."""
    with _error_handling():
        await response.aread()
        response.raise_for_status()
