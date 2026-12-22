"""CANFAR Session."""

from __future__ import annotations

import asyncio
import logging
from operator import attrgetter, methodcaller
from typing import TYPE_CHECKING, Any, Literal
from webbrowser import open_new_tab

from httpx2 import HTTPError, Response
from pydantic import Field

from canfar.client import HTTPClient
from canfar.helpers.session import (
    _confirm,
    _created,
    _events,
    _info,
    _launches,
    _logs,
    _matching_session_ids,
    _requests,
    _session_name_pattern,
    connection_url,
)
from canfar.utils import build

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator

    from canfar.helpers.session import _Reply, _Request
    from canfar.models.session import CreateRequest
    from canfar.models.types import Kind, Status
log = logging.getLogger(__name__)

_text: Callable[[Response], str] = attrgetter("text")


def _response_session_id(response: Response) -> str:
    """Interpret a create response as a clean Session identifier."""
    return response.text.rstrip("\r\n")


def _open(info: list[dict[str, Any]]) -> None:
    """Open every connectable Session in a browser tab, and warn about the rest."""
    log.debug(info)
    for session in info:
        status = session.get("status", "unknown")
        if url := connection_url(session):
            open_new_tab(url)
        elif status != "Running":
            log.warning("Session %s is currently %s.", session["id"], status)
            log.warning("Please wait for the session to be ready.")


class Session(HTTPClient):
    """CANFAR Session Management Client.

    This class provides methods to manage sessions, including fetching
    session details, creating new sessions, retrieving logs, renewing and
    destroying existing sessions. It is a subclass of the `HTTPClient`
    class and inherits its attributes and methods.

    Examples:
        >>> from canfar.sessions import Session
        >>> session = Session(
                timeout=120,
            )
    """

    errors: Literal["ignore", "raise"] = Field(
        "ignore",
        title="Error Policy",
        description="'ignore' returns partial results and logs failures; 'raise' "
        "raises SessionRequestError after every request has run.",
    )

    def _send(
        self, requests: list[_Request], parse: Callable[[Response], Any] = _text
    ) -> Iterator[_Reply]:
        """Send requests in turn, yielding each parsed reply or its HTTP error."""
        for key, request in requests:
            try:
                yield key, parse(self.client.request(**request))
            except HTTPError as err:
                yield key, err

    def fetch(
        self,
        kind: Kind | None = None,
        status: Status | None = None,
    ) -> list[dict[str, str]]:
        """Fetch open sessions for the user.

        Args:
            kind (Kind | None, optional): Session kind. Defaults to None.
            status (Status | None, optional): Session status. Defaults to None.

        Returns:
            list[dict[str, str]]: Session[s] information.

        Examples:
            >>> from canfar.sessions import Session
            >>> session = Session()
            >>> session.fetch(kind="notebook")
            [{'id': 'ikvp1jtp',
              'userid': 'username',
              'image': 'image-server/image/label:latest',
              'type': 'notebook',
              'status': 'Running',
              'name': 'example-notebook',
              'startTime': '2222-12-14T02:24:06Z',
              'connectURL': 'https://something.example.com/ikvp1jtp',
              'requestedRAM': '16G',
              'requestedCPUCores': '2',
              'requestedGPUCores': '<none>',
              'coresInUse': '0m',
              'ramInUse': '101Mi'}]
        """
        parameters = build.fetch_parameters(kind, status)
        return self.client.get("session", params=parameters).json()

    def stats(self) -> dict[str, Any]:
        """Get statistics for the entire platform.

        Returns:
            Dict[str, Any]: Cluster statistics, unchanged from the server.
                The optional ``gpu`` section reports GPU usage and capacity.

        Examples:
            >>> from canfar.sessions import Session
            >>> session = Session()
            >>> session.stats()
            {'cores': {'requestedCPUCores': 377,
             'coresAvailable': 960,
             'maxCores': {'cores': 32, 'withRam': '147Gi'}},
             'ram': {'maxRAM': {'ram': '226Gi', 'withCores': 32}}}
        """
        return self.client.get("session", params={"view": "stats"}).json()

    def info(
        self,
        ids: list[str] | str,
        *,
        errors: Literal["ignore", "raise"] | None = None,
    ) -> list[dict[str, Any]]:
        """Get information about session[s].

        Args:
            ids (Union[List[str], str]): Session ID[s].
            errors: Failure policy for this call. Defaults to the client's
                ``errors`` setting.

        Returns:
            list[dict[str, Any]]: Session information.

        Raises:
            SessionRequestError: If ``errors`` is ``"raise"`` and any request failed.

        Examples:
            >>> session.info(ids="hjko98yghj")
            >>> session.info(ids=["hjko98yghj", "ikvp1jtp"])
        """
        replies = self._send(_requests(ids), methodcaller("json"))
        return _info(replies, errors or self.errors)

    def logs(
        self,
        ids: list[str] | str,
        verbose: bool = False,
        *,
        errors: Literal["ignore", "raise"] | None = None,
    ) -> dict[str, str] | None:
        """Get logs from a session[s].

        Args:
            ids (Union[List[str], str]): Session ID[s].
            verbose: Send logs to the ``canfar.sessions`` logger and return None.
                Defaults to False, which returns the collected logs.
            errors: Failure policy for this call. Defaults to the client's
                ``errors`` setting.

        Returns:
            Dict[str, str]: Logs in text/plain format.

        Raises:
            SessionRequestError: If ``errors`` is ``"raise"`` and any request failed.

        Examples:
            >>> session.logs(ids="hjko98yghj")
            >>> session.logs(ids=["hjko98yghj", "ikvp1jtp"])
        """
        replies = self._send(_requests(ids, view="logs"))
        return _logs(replies, errors or self.errors, verbose)

    def create(  # noqa: PLR0917
        self,
        name: str | CreateRequest,
        image: str | None = None,
        cores: int | None = None,
        ram: int | None = None,
        kind: Kind = "headless",
        gpu: int | None = None,
        cmd: str | None = None,
        args: str | None = None,
        env: dict[str, Any] | None = None,
        replicas: int = 1,
        *,
        private: bool = False,
        errors: Literal["ignore", "raise"] | None = None,
    ) -> list[str]:
        """Launch a canfar session.

        Args:
            name: Domain request or a unique name for the Session.
            image: Container Image when ``name`` is a string.
            cores (int, optional): Number of cores.
                Defaults to None, i.e. flexible mode.
            ram (int, optional): Amount of RAM (GB).
                Defaults to None, i.e. flexible mode.
            kind (str, optional): Type of canfar session. Defaults to "headless".
            gpu (Optional[int], optional): Number of GPUs. Defaults to None.
            cmd (Optional[str], optional): Command to run. Defaults to None.
            args (Optional[str], optional): Arguments to the command. Defaults to None.
            env (Optional[Dict[str, Any]], optional): Environment variables to inject.
                Defaults to None.
            replicas (int, optional): Number of sessions to launch. Defaults to 1.
            private: Send a saved Container Registry credential for the image's host,
                or ``CANFAR_REGISTRY__USERNAME`` and ``CANFAR_REGISTRY__SECRET``
                when that host has nothing saved. Public images need none.
                The image must name that host. Set
                ``CreateRequest.private`` instead when ``name`` is a request.
            errors: Failure policy for this call. Defaults to the client's
                ``errors`` setting.

        Notes:
            - If cores and ram are not specified, the Session uses the Server's
              flexible resource allocation policy. Limits depend on the Server.
            - The name of the session suffixed with the replica number. eg. test-42
              when replicas > 1.
            - Each container will have the following environment variables injected:
                * REPLICA_ID - The replica number
                * REPLICA_COUNT - The total number of replicas

        Returns:
            List[str]: Session IDs for launched sessions. With ``errors="ignore"``,
                an attempt that fails with an HTTP or network error is omitted; if
                all attempts fail, returns an empty list.

        Raises:
            RegistryCredentialsRequired: If a private launch has no saved
                credential for the image host and
                ``CANFAR_REGISTRY__USERNAME`` / ``CANFAR_REGISTRY__SECRET``
                are not both set.
            SessionRequestError: If ``errors`` is ``"raise"`` and any replica failed.
                Its ``errors`` are keyed by 1-based replica number.
            TypeError: If ``private=True`` is passed with a ``CreateRequest``.

        Examples:
            >>> from canfar.sessions import Session
            >>> session = Session()
            >>> session.create(
                    name="test",
                    image='images.canfar.net/skaha/terminal:1.1.1',
                    cores=2,
                    ram=8,
                    gpu=1,
                    kind="headless",
                    cmd="env",
                    env={"TEST": "test"},
                    replicas=2,
                )
            >>> ["hjko98yghj", "ikvp1jtp"]
        """
        request = build.create_request(
            name,
            image,
            cores,
            ram,
            kind,
            gpu,
            cmd,
            args,
            env,
            replicas,
            private=private,
        )
        launches = _launches(self.config, request)
        replies = self._send(launches, _response_session_id)
        return _created(replies, errors or self.errors, len(launches))

    def events(
        self,
        ids: str | list[str],
        verbose: bool = False,
        *,
        errors: Literal["ignore", "raise"] | None = None,
    ) -> list[dict[str, str]] | None:
        """Get deployment events for a session[s].

        Args:
            ids (Union[str, List[str]]): Session ID[s].
            verbose: Send events to the ``canfar.sessions`` logger and return None.
                Defaults to False, which returns the collected events.
            errors: Failure policy for this call. Defaults to the client's
                ``errors`` setting.

        Returns:
            Optional[List[Dict[str, str]]]: A list of events for the session[s].

        Raises:
            SessionRequestError: If ``errors`` is ``"raise"`` and any request failed.

        Notes:
            Configure application logging to display verbose events. Their output
            follows the configured handlers, rather than printing to stdout.

        Examples:
            >>> from canfar.sessions import Session
            >>> session = Session()
            >>> session.events(ids="hjko98yghj")
            >>> session.events(ids=["hjko98yghj", "ikvp1jtp"])
        """
        replies = self._send(_requests(ids, view="events"))
        return _events(replies, errors or self.errors, verbose, "\n %s")

    def destroy(
        self,
        ids: str | list[str],
        *,
        errors: Literal["ignore", "raise"] | None = None,
    ) -> dict[str, bool]:
        """Destroy canfar session[s].

        Args:
            ids (Union[str, List[str]]): Session ID[s].
            errors: Failure policy for this call. Defaults to the client's
                ``errors`` setting.

        Returns:
            Dict[str, bool]: A dictionary of session IDs
            and a bool indicating if the session was destroyed.

        Raises:
            SessionRequestError: If ``errors`` is ``"raise"`` and any request failed.

        Examples:
            >>> from canfar.sessions import Session
            >>> session = Session()
            >>> session.destroy(ids="hjko98yghj")
            >>> session.destroy(ids=["hjko98yghj", "ikvp1jtp"])
        """
        replies = self._send(_requests(ids, "DELETE"))
        return _confirm("destroy", replies, errors or self.errors)

    def renew(
        self,
        ids: str | list[str],
        *,
        errors: Literal["ignore", "raise"] | None = None,
    ) -> dict[str, bool]:
        """Renew interactive session[s], resetting their lifetime.

        Args:
            ids (Union[str, List[str]]): Session ID[s].
            errors: Failure policy for this call. Defaults to the client's
                ``errors`` setting.

        Returns:
            Dict[str, bool]: A dictionary of session IDs
            and a bool indicating if the session was renewed.

        Raises:
            SessionRequestError: If ``errors`` is ``"raise"`` and any request failed.

        Examples:
            >>> from canfar.sessions import Session
            >>> session = Session()
            >>> session.renew(ids="hjko98yghj")
            >>> session.renew(ids=["hjko98yghj", "ikvp1jtp"])
        """
        replies = self._send(_requests(ids, "POST", action="renew"))
        return _confirm("renew", replies, errors or self.errors)

    def destroy_with(
        self,
        prefix: str,
        *,
        kind: Kind = "headless",
        status: Status = "Completed",
        errors: Literal["ignore", "raise"] | None = None,
    ) -> dict[str, bool]:
        """Destroy session[s] matching a prefix or regex.

        Args:
            prefix (str): Prefix to match.
                Treated literally unless regex meta-characters are found.
            kind (Kind): Type of session. Defaults to "headless".
            status (Status): Status of the session. Defaults to "Completed".
            errors: Failure policy for the deletions. Defaults to the client's
                ``errors`` setting.

        Returns:
            Dict[str, bool]: A dictionary of session IDs
            and a bool indicating if the session was destroyed.

        Raises:
            SessionRequestError: If ``errors`` is ``"raise"`` and any deletion failed.

        Notes:
            - If the value contains regex metacharacters (e.g., `.^$*+?{}[]()|`),
              it is treated as a regex with :func:`re.search`.
            - Otherwise it is treated as a literal prefix (anchored with `^`).
            This method is useful for destroying multiple sessions at once.

        Examples:
            >>> from canfar.sessions import Session
            >>> session = Session()
            >>> session.destroy_with(prefix="test")  # literal prefix
            >>> session.destroy_with(prefix="desktop$")  # regex
        """
        regex = _session_name_pattern(prefix)
        sessions = self.fetch(kind=kind, status=status)
        return self.destroy(_matching_session_ids(sessions, regex), errors=errors)

    def connect(self, ids: list[str] | str) -> None:
        """Open session[s] in a web browser.

        Args:
            ids (Union[List[str], str]): Session ID[s].

        Examples:
            >>> from canfar.sessions import Session
            >>> session = Session()
            >>> session.connect(ids="hjko98yghj")
            >>> session.connect(ids=["hjko98yghj", "ikvp1jtp"])
        """
        _open(self.info(ids))


class AsyncSession(HTTPClient):
    """Asynchronous CANFAR Session Management Client.

    This class provides methods to manage sessions in the system,
    including fetching session details, creating new sessions,
    retrieving logs, renewing and destroying existing sessions.

    This class is a subclass of the `HTTPClient` class and inherits its
    attributes and methods.

    Examples:
        >>> from canfar.sessions import AsyncSession
        >>> session = AsyncSession(
                url="https://ws-uv.canfar.net/skaha",
                token="token",
                timeout=30,
                concurrency=100,
            )
    """

    errors: Literal["ignore", "raise"] = Field(
        "ignore",
        title="Error Policy",
        description="'ignore' returns partial results and logs failures; 'raise' "
        "raises SessionRequestError after every request has run.",
    )

    async def _send(
        self, requests: list[_Request], parse: Callable[[Response], Any] = _text
    ) -> Iterator[_Reply]:
        """Send requests at once, returning each parsed reply or its HTTP error."""

        async def send(request: dict[str, Any]) -> Any:
            return parse(await self.asynclient.request(**request))

        tasks = [send(request) for _, request in requests]
        replies = await asyncio.gather(*tasks, return_exceptions=True)
        for reply in replies:
            if isinstance(reply, BaseException) and not isinstance(reply, HTTPError):
                raise reply
        return zip([key for key, _ in requests], replies, strict=True)

    async def fetch(
        self,
        kind: Kind | None = None,
        status: Status | None = None,
    ) -> list[dict[str, str]]:
        """List open sessions for the user.

        See [`Session.fetch`][canfar.sessions.Session.fetch].
        """
        parameters = build.fetch_parameters(kind, status)
        return (await self.asynclient.get("session", params=parameters)).json()

    async def stats(self) -> dict[str, Any]:
        """Get statistics for the canfar cluster.

        See [`Session.stats`][canfar.sessions.Session.stats].
        """
        return (await self.asynclient.get("session", params={"view": "stats"})).json()

    async def info(
        self,
        ids: list[str] | str,
        *,
        errors: Literal["ignore", "raise"] | None = None,
    ) -> list[dict[str, Any]]:
        """Get information about session[s].

        See [`Session.info`][canfar.sessions.Session.info].
        """
        replies = await self._send(_requests(ids), methodcaller("json"))
        return _info(replies, errors or self.errors)

    async def logs(
        self,
        ids: list[str] | str,
        verbose: bool = False,
        *,
        errors: Literal["ignore", "raise"] | None = None,
    ) -> dict[str, str] | None:
        """Get logs from a session[s].

        See [`Session.logs`][canfar.sessions.Session.logs].
        """
        replies = await self._send(_requests(ids, view="logs"))
        return _logs(replies, errors or self.errors, verbose)

    async def create(  # noqa: PLR0917
        self,
        name: str | CreateRequest,
        image: str | None = None,
        cores: int | None = None,
        ram: int | None = None,
        kind: Kind = "headless",
        gpu: int | None = None,
        cmd: str | None = None,
        args: str | None = None,
        env: dict[str, Any] | None = None,
        replicas: int = 1,
        *,
        private: bool = False,
        errors: Literal["ignore", "raise"] | None = None,
    ) -> list[str]:
        """Launch a canfar session.

        See [`Session.create`][canfar.sessions.Session.create].
        """
        request = build.create_request(
            name,
            image,
            cores,
            ram,
            kind,
            gpu,
            cmd,
            args,
            env,
            replicas,
            private=private,
        )
        launches = _launches(self.config, request)
        replies = await self._send(launches, _response_session_id)
        return _created(replies, errors or self.errors, len(launches))

    async def events(
        self,
        ids: str | list[str],
        verbose: bool = False,
        *,
        errors: Literal["ignore", "raise"] | None = None,
    ) -> list[dict[str, str]] | None:
        """Get deployment events for a session[s].

        See [`Session.events`][canfar.sessions.Session.events].
        """
        replies = await self._send(_requests(ids, view="events"))
        return _events(replies, errors or self.errors, verbose)

    async def destroy(
        self,
        ids: str | list[str],
        *,
        errors: Literal["ignore", "raise"] | None = None,
    ) -> dict[str, bool]:
        """Destroy session[s].

        See [`Session.destroy`][canfar.sessions.Session.destroy].
        """
        replies = await self._send(_requests(ids, "DELETE"))
        return _confirm("destroy", replies, errors or self.errors)

    async def renew(
        self,
        ids: str | list[str],
        *,
        errors: Literal["ignore", "raise"] | None = None,
    ) -> dict[str, bool]:
        """Renew interactive session[s], resetting their lifetime.

        See [`Session.renew`][canfar.sessions.Session.renew].
        """
        replies = await self._send(_requests(ids, "POST", action="renew"))
        return _confirm("renew", replies, errors or self.errors)

    async def destroy_with(
        self,
        prefix: str,
        *,
        kind: Kind = "headless",
        status: Status = "Completed",
        errors: Literal["ignore", "raise"] | None = None,
    ) -> dict[str, bool]:
        """Destroy session[s] matching a prefix or regex pattern.

        See [`Session.destroy_with`][canfar.sessions.Session.destroy_with].
        """
        regex = _session_name_pattern(prefix)
        sessions = await self.fetch(kind=kind, status=status)
        return await self.destroy(_matching_session_ids(sessions, regex), errors=errors)

    async def connect(self, ids: list[str] | str) -> None:
        """Connect to a session[s] in a web browser.

        See [`Session.connect`][canfar.sessions.Session.connect].
        """
        _open(await self.info(ids))
