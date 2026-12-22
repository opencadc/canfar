"""Requests and failure policy shared by the Session clients."""

from __future__ import annotations

import logging
import re
from typing import TYPE_CHECKING, Any, Literal

from httpx2 import HTTPError

from canfar.exceptions.context import AuthContextError, AuthExpiredError
from canfar.exceptions.session import RegistryCredentialsRequired, SessionRequestError
from canfar.hooks.httpx.auth import AuthenticationError
from canfar.utils import build

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping

    from canfar.models.config import Configuration
    from canfar.models.session import CreateRequest

log = logging.getLogger("canfar.sessions")

_Errors = Literal["ignore", "raise"]
_Key = str | int  # A Session ID, or a 1-based replica number.
_Request = tuple[_Key, dict[str, Any]]  # The arguments for one httpx2 request.
_Reply = tuple[_Key, Any]  # The parsed reply, or the exception raised instead.


def _requests(
    ids: str | list[str], method: str = "GET", **params: str
) -> list[_Request]:
    """Describe one request for each Session identifier, in order."""
    request = {"method": method, "params": params or None}
    return [
        (value, {"url": f"session/{value}", **request})
        for value in ([ids] if isinstance(ids, str) else ids)
    ]


def _launches(config: Configuration, request: CreateRequest) -> list[_Request]:
    """Describe one launch for each replica of ``request``."""
    headers = registry_headers(config, request)
    payloads = build.create_parameters(request)
    log.debug("Creating %d %s session[s].", len(payloads), request.kind)
    launch = {"method": "POST", "url": "session", "headers": headers}
    return [(n, {**launch, "params": item}) for n, item in enumerate(payloads, start=1)]


def _raise_authentication_failure(reply: object) -> None:
    """Re-raise ``reply`` when it is an Authentication failure."""
    if isinstance(reply, AuthContextError | AuthExpiredError | AuthenticationError):
        raise reply


def _collect(
    failure: str, replies: Iterable[_Reply]
) -> tuple[list[_Reply], dict[_Key, HTTPError]]:
    """Split replies into results and HTTP failures, logging every failure."""
    results: list[_Reply] = []
    failures: dict[_Key, HTTPError] = {}
    for key, reply in replies:
        _raise_authentication_failure(reply)
        if isinstance(reply, HTTPError):
            failures[key] = reply
        if isinstance(reply, BaseException):
            log.error(failure, key, type(reply).__name__)
        else:
            results.append((key, reply))
    return results, failures


def _finish(
    operation: str, errors: _Errors, results: Any, failures: dict[_Key, HTTPError]
) -> Any:
    """Return ``results``, or raise the failures when the policy is ``raise``."""
    log.debug("Session %s results: %s", operation, results)
    if errors == "raise" and failures:
        raise SessionRequestError(operation, results, failures)
    return results


def _info(replies: Iterable[_Reply], errors: _Errors) -> list[dict[str, Any]]:
    """Return the record of every Session that replied."""
    failure = "failed to fetch session info for: %s (%s)"
    results, failures = _collect(failure, replies)
    return _finish("info", errors, [record for _, record in results], failures)


def _created(replies: Iterable[_Reply], errors: _Errors, replicas: int) -> list[str]:
    """Return the Session ID of every replica that launched."""
    failure = f"Failed to create session: replica %s/{replicas} (%s)"
    results, failures = _collect(failure, replies)
    return _finish("create", errors, [value for _, value in results], failures)


def _show(texts: Iterable[_Reply], header: str, body: str) -> None:
    """Log each Session's text under its identifier."""
    for key, text in texts:
        log.info(header, key)
        log.info(body, text)


def _logs(
    replies: Iterable[_Reply], errors: _Errors, verbose: bool
) -> dict[str, str] | None:
    """Return logs by Session ID, or send them to the logger when verbose."""
    results, failures = _collect("failed to fetch logs for session: %s (%s)", replies)
    logs = dict(results)
    if verbose:
        _show(logs.items(), "Session ID: %s\n", "%s")
    return _finish("logs", errors, None if verbose else logs, failures)


def _events(
    replies: Iterable[_Reply], errors: _Errors, verbose: bool, body: str = "%s"
) -> list[dict[str, str]] | None:
    """Return each Session's events, or send them to the logger when verbose."""
    results, failures = _collect("Failed to fetch events for session: %s (%s)", replies)
    if verbose:
        _show(results, "Session ID: %s", body)
    events = None if verbose else [{key: text} for key, text in results]
    return _finish("events", errors, events, failures)


def _confirm(
    operation: str, replies: Iterable[_Reply], errors: _Errors
) -> dict[str, bool]:
    """Map each Session ID to whether its request succeeded."""
    results: dict[_Key, bool] = {}
    failures: dict[_Key, HTTPError] = {}
    for key, reply in replies:
        _raise_authentication_failure(reply)
        if isinstance(reply, HTTPError):
            message = "Failed to %s session %s: %s"
            log.error(message, operation, key, reply, exc_info=reply)
            results[key], failures[key] = False, reply
        elif not isinstance(reply, BaseException):
            results[key] = True
    return _finish(operation, errors, results, failures)


def registry_headers(config: Configuration, request: CreateRequest) -> dict[str, str]:
    """Return the headers each ``POST /session`` for ``request`` carries.

    A private launch sends the saved credential for its image host, or else
    ``CANFAR_REGISTRY__USERNAME`` and ``CANFAR_REGISTRY__SECRET``.

    Raises:
        RegistryCredentialsRequired: If a private launch has neither.
    """
    if not request.private:
        return {}
    credential = config.registry_credential(request.registry_host)
    if credential is None:
        raise RegistryCredentialsRequired(request.registry_host)
    return {"X-Skaha-Registry-Auth": credential.header()}


def _session_name_pattern(selector: str) -> re.Pattern[str]:
    """Compile a regular expression or an anchored literal Session selector."""
    if any(char in ".^$*+?{}[]()|" for char in selector):
        log.info("destroy_with using regex pattern: %s", selector)
        pattern = selector
    else:
        log.info("destroy_with using literal prefix: %s", selector)
        pattern = rf"^{re.escape(selector)}"
    try:
        return re.compile(pattern)
    except re.error as exc:
        msg = f"Invalid regex pattern '{selector}': {exc}"
        log.exception(msg)
        raise ValueError(msg) from exc


def _matching_session_ids(sessions: list[Any], regex: re.Pattern[str]) -> list[str]:
    """Return session IDs whose names match the compiled selector."""
    return [session["id"] for session in sessions if regex.search(session["name"])]


def connection_url(session: Mapping[str, Any]) -> str | None:
    """Return the URL only when a Session is ready for a connection."""
    value = session.get("connectURL")
    if session.get("status") != "Running" or not isinstance(value, str):
        return None
    return value or None
