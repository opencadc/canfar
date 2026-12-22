"""Module for providing httpx2 event hooks to log error responses.

When using httpx2 event hooks for 'response' events, the response body is read
inside the error-handling context so that body-download errors (e.g.
ReadTimeout during streaming) are warning-logged alongside status errors.
"""

import contextlib
import logging
from collections.abc import Generator

from httpx2 import (
    ConnectTimeout,
    HTTPStatusError,
    PoolTimeout,
    ReadTimeout,
    RequestError,
    Response,
    TimeoutException,
    WriteTimeout,
)

from canfar.utils.logging import safe_url

log = logging.getLogger(__name__)

_TIMEOUT_MESSAGES: dict[type[TimeoutException], str] = {
    ConnectTimeout: (
        "Failed to establish connection within the timeout period. "
        "The server may be unreachable or not responding."
    ),
    ReadTimeout: (
        "Failed to receive response within the timeout period. "
        "The server may be overloaded or not responding."
    ),
    WriteTimeout: (
        "Failed to send request within the timeout period. "
        "There may be network issues or the server is not accepting requests."
    ),
    PoolTimeout: (
        "Failed to acquire a connection from the pool within the timeout period. "
        "All connections are currently in use."
    ),
}


def _request_url(error: RequestError) -> str:
    try:
        request = error.request
    except RuntimeError:
        return "unknown"
    return safe_url(request.url)


@contextlib.contextmanager
def _error_handling() -> Generator[None, None, None]:
    """Log a failed body read or error status as a warning, then re-raise it."""
    try:
        yield
    except tuple(_TIMEOUT_MESSAGES) as err:
        log.warning(
            "%s URL: %s",
            _TIMEOUT_MESSAGES[type(err)],
            _request_url(err),
            exc_info=False,
        )
        raise
    except HTTPStatusError as err:
        log.warning(
            "HTTP %d error for %s %s",
            err.response.status_code,
            err.request.method,
            safe_url(err.request.url),
            exc_info=False,
        )
        raise
    except RequestError as err:
        log.warning(
            "Request error for %s (%s)",
            _request_url(err),
            type(err).__name__,
            exc_info=False,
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
