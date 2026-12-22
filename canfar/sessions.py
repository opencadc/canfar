"""Create, monitor and delete Sessions on the CANFAR Science Platform."""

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
    """Return the Session ID in the reply to a launch."""
    return response.text.rstrip("\r\n")


def _open(info: list[dict[str, Any]]) -> None:
    """Open each running Session in a browser tab, and log a warning for the others."""
    log.debug(info)
    for session in info:
        status = session.get("status", "unknown")
        if url := connection_url(session):
            open_new_tab(url)
        elif status != "Running":
            log.warning("Session %s is currently %s.", session["id"], status)
            log.warning("Please wait for the session to be ready.")


class Session(HTTPClient):
    """Create, monitor and delete your Sessions, one request at a time.

    [`AsyncSession`][canfar.sessions.AsyncSession] has the same methods for programs
    that use ``asyncio``.

    Methods that take ``errors`` send one request for each Session ID or replica, and
    send them all even when some fail. The setting decides what happens to a request
    that fails in the network or that the Server refuses:

    - ``"ignore"``, the default, leaves it out of the result, or reports ``False``
      for it. It also logs an error, which Python prints by default.
    - ``"raise"`` raises
      [`SessionRequestError`][canfar.exceptions.session.SessionRequestError] after the
      last request. The exception holds the results of the other requests.

    Invalid arguments and [login errors][login-errors] raise under both settings. A
    token or certificate that the Server does not accept counts as a refused request,
    with HTTP status 401.

    Examples:
        Run a command, wait for its end, read its output and clean up. When a request
        fails, this stops with an error and leaves the Session as it is:

        >>> import time
        >>> from canfar.sessions import Session
        >>> with Session(errors="raise") as session:
        ...     ids = session.create(
        ...         "fit-m31",
        ...         "skaha/astroml:latest",
        ...         cmd="python",
        ...         args="/arc/projects/m31/fit.py",
        ...     )
        ...     while session.info(ids)[0]["status"] in {"Pending", "Running"}:
        ...         time.sleep(30)
        ...     print(session.logs(ids))
        ...     print(session.destroy(ids))
        {'ikvp1jtp': 'chi2 = 1.02'}
        {'ikvp1jtp': True}
    """

    errors: Literal["ignore", "raise"] = Field(
        "ignore",
        title="Error Policy",
        description=(
            'Policy for failed requests. `"ignore"` logs them and returns the other '
            'results. `"raise"` raises `SessionRequestError` after the last request.'
        ),
    )

    def _send(
        self, requests: list[_Request], parse: Callable[[Response], Any] = _text
    ) -> Iterator[_Reply]:
        """Send requests in turn, and yield each parsed reply or HTTP error."""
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
        """List your Sessions.

        Args:
            kind: Keep only this [kind][canfar.models.types.Kind] of Session. ``None``
                keeps all kinds.
            status: Keep only Sessions with this
                [status][canfar.models.types.Status]. ``None`` keeps them all.

        Returns:
            One record for each Session, as the Server sends it, or an empty list.
                [`FetchResponse`][canfar.models.session.FetchResponse] describes the
                keys.

        Raises:
            httpx2.HTTPError: The request failed, or the Server refused it. ``errors``
                does not apply here.
            pydantic.ValidationError: ``kind`` or ``status`` is not a known value.

        Examples:
            >>> from canfar.sessions import Session
            >>> with Session() as session:
            ...     notebooks = session.fetch(kind="notebook", status="Running")
            ...     for record in notebooks:
            ...         print(record["id"], record["name"])
            ikvp1jtp explore-m31
        """
        parameters = build.fetch_parameters(kind, status)
        return self.client.get("session", params=parameters).json()

    def stats(self) -> dict[str, Any]:
        """Get the load of the whole platform.

        Returns:
            The statistics as the Server sends them. ``cores`` and ``ram`` hold what
                the Server has set aside for Sessions and what it has in total. ``gpu``
                is there only when the Server reports GPUs.

        Raises:
            httpx2.HTTPError: The request failed, or the Server refused it. ``errors``
                does not apply here.

        Examples:
            >>> from canfar.sessions import Session
            >>> with Session() as session:
            ...     load = session.stats()
            ...     print(load["cores"]["requestedCPUCores"], "cores requested")
            873.25 cores requested
        """
        return self.client.get("session", params={"view": "stats"}).json()

    def info(
        self,
        ids: list[str] | str,
        *,
        errors: Literal["ignore", "raise"] | None = None,
    ) -> list[dict[str, Any]]:
        """Get the current details of one or more Sessions.

        The Server deletes a finished Session after a while, by default after one hour
        for ``headless`` and after one day for the other kinds. Read its
        [`logs`][canfar.sessions.Session.logs] before that. Afterwards they are
        gone, and this request fails with HTTP status 404.

        Args:
            ids: One Session ID, or a list of them.
            errors: ``"ignore"`` logs a failed request and leaves that Session out.
                ``"raise"`` raises after the last request. ``None`` uses the client's
                ``errors``.

        Returns:
            One record for each Session whose request succeeded, in the order of
                ``ids``. ``status`` tells whether the Session runs, and ``expiryTime``
                when it ends. [`FetchResponse`][canfar.models.session.FetchResponse]
                describes the other keys.

        Raises:
            canfar.exceptions.session.SessionRequestError: ``errors`` is ``"raise"``
                and a request failed. ``results`` holds the other records.
            json.JSONDecodeError: A reply is not JSON, such as the maintenance page of a
                proxy. ``errors`` does not apply here, and the other records are lost.

        Examples:
            >>> from canfar.sessions import Session
            >>> with Session() as session:
            ...     for record in session.info(["hjko98yg", "ikvp1jtp"]):
            ...         print(record["id"], record["status"])
            hjko98yg Completed
            ikvp1jtp Running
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
        """Get the logs of one or more Sessions.

        The logs are what a Session has printed to its standard output and standard
        error. They are empty before the Session runs, and after the Server has deleted
        it.

        Args:
            ids: One Session ID, or a list of them.
            verbose: Send the logs to the ``canfar.sessions`` logger instead of
                returning them. ``canfar.configure_logging("info")`` makes them visible.
            errors: ``"ignore"`` logs a failed request and leaves that Session out.
                ``"raise"`` raises after the last request. ``None`` uses the client's
                ``errors``.

        Returns:
            The logs by Session ID, without the Sessions whose request failed. ``None``
                with ``verbose=True``.

        Raises:
            canfar.exceptions.session.SessionRequestError: ``errors`` is ``"raise"``
                and a request failed. ``results`` holds the other logs.

        Examples:
            >>> from canfar.sessions import Session
            >>> with Session() as session:
            ...     texts = session.logs("ikvp1jtp")
            ...     print(texts["ikvp1jtp"])
            chi2 = 1.02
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
        """Create a canfar session.

        An ID in the result means that the Server accepted the request, not that the
        Session runs already. Check its status with
        [`info`][canfar.sessions.Session.info], and read its
        [`events`][canfar.sessions.Session.events] when it stays ``Pending``.

        Without ``cores`` and ``ram``, the Session is flexible. It starts with a small
        guaranteed share, and uses free capacity up to a limit of the Server. With both,
        the Session is fixed. It starts when that much is free, keeps it, and gets no
        more. With only one of them, the other stays flexible.
        [`Context.resources`][canfar.context.Context.resources] lists the amounts that
        the Server offers.

        Args:
            name: Name of the Session, made of letters, digits and hyphens. The Server
                stores it in lower case. With several ``replicas``, each name ends with
                a number, such as ``fit-m31-1``. You can pass a
                [`CreateRequest`][canfar.models.session.CreateRequest] instead, which
                replaces all other arguments except ``errors``.
            image: Container Image, such as ``skaha/astroml:latest``. Without a host it
                comes from ``images.canfar.net``, and without a tag it is ``latest``.
                Leave it out only when ``name`` is a ``CreateRequest``.
            cores: CPU cores to reserve, from 1 to 256.
            ram: Memory to reserve in GB, from 1 to 512. The Server counts ``2**30``
                bytes as 1 GB.
            kind: [Kind][canfar.models.types.Kind] of Session. ``"headless"`` runs a
                command and ends. The other kinds are interactive.
            gpu: GPUs to reserve, from 1 to 28. ``None`` reserves none.
            cmd: Command that a ``headless`` Session runs. ``None`` runs the default
                command of the image.
            args: Arguments for ``cmd``, as one string.
            env: Environment variables for a ``headless`` Session.
            replicas: Number of Sessions to create, from 1 to 256. ``desktop`` and
                ``firefly`` allow only one. Each replica of a ``headless`` Session
                finds its number, counted from 1, in the environment variable
                ``REPLICA_ID``, and the total in ``REPLICA_COUNT``.
            private: Send your credential for the Container Registry of ``image``,
                which must then name its host. ``canfar registry login`` saves one. If
                none is saved, this uses ``CANFAR_REGISTRY__USERNAME`` and
                ``CANFAR_REGISTRY__SECRET``.
            errors: ``"ignore"`` logs a failed request and leaves that replica out.
                ``"raise"`` raises after the last request. ``None`` uses the client's
                ``errors``.

        Returns:
            The Session IDs, in the order of the replicas. With ``"ignore"``, the list
                is shorter when some requests fail, and empty when all fail.

        Raises:
            TypeError: ``image`` is missing, or ``private=True`` comes with a
                ``CreateRequest``, which has its own ``private``.
            pydantic.ValidationError: A value is out of range or not allowed for this
                ``kind``. Nothing was sent.
            canfar.exceptions.session.RegistryCredentialsRequired: ``private`` is set,
                but there is no credential for the host of ``image``. Nothing was sent.
            canfar.exceptions.session.SessionRequestError: ``errors`` is ``"raise"``
                and a request failed. ``results`` holds the IDs of the Sessions that the
                Server did create, and ``errors`` holds the failures by replica number.

        Warns:
            UserWarning: ``cores`` or ``ram`` is set for ``desktop`` or ``firefly``,
                which ignore them.

        Examples:
            >>> from canfar.sessions import Session
            >>> with Session() as session:
            ...     ids = session.create(
            ...         "fit-m31",
            ...         "skaha/astroml:latest",
            ...         cmd="python",
            ...         args="/arc/projects/m31/fit.py",
            ...         replicas=2,
            ...     )
            ...     print(ids)
            ['hjko98yg', 'ikvp1jtp']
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
        """Get the events of one or more Sessions.

        The events are the steps that the Server took to start a Session. They tell why
        it stays ``Pending``, for example because its image does not exist or because
        too little capacity is free.

        Args:
            ids: One Session ID, or a list of them.
            verbose: Send the events to the ``canfar.sessions`` logger instead of
                returning them. ``canfar.configure_logging("info")`` makes them visible.
            errors: ``"ignore"`` logs a failed request and leaves that Session out.
                ``"raise"`` raises after the last request. ``None`` uses the client's
                ``errors``.

        Returns:
            One dictionary for each Session whose request succeeded, with its ID as the
                key and its events as the value. ``None`` with ``verbose=True``.

        Raises:
            canfar.exceptions.session.SessionRequestError: ``errors`` is ``"raise"``
                and a request failed. ``results`` holds the other events.

        Examples:
            >>> from canfar.sessions import Session
            >>> with Session() as session:
            ...     for entry in session.events(["hjko98yg", "ikvp1jtp"]):
            ...         for session_id, text in entry.items():
            ...             print(session_id, text)
            hjko98yg Normal Pulled Successfully pulled image
            ikvp1jtp Warning FailedScheduling Insufficient memory
        """
        replies = self._send(_requests(ids, view="events"))
        return _events(replies, errors or self.errors, verbose, "\n %s")

    def destroy(
        self,
        ids: str | list[str],
        *,
        errors: Literal["ignore", "raise"] | None = None,
    ) -> dict[str, bool]:
        """Delete one or more Sessions.

        This also ends Sessions that are still running, and does not ask for
        confirmation. You lose ``/scratch`` and unsaved work. Files under ``/arc`` stay.

        Args:
            ids: One Session ID, or a list of them.
            errors: ``"ignore"`` logs a failed request and reports ``False`` for it.
                ``"raise"`` raises after the last request. ``None`` uses the client's
                ``errors``.

        Returns:
            ``True`` for each Session that the Server deleted and ``False`` for each
                request that failed, by Session ID. An ID that the Server does not know
                counts as deleted.

        Raises:
            canfar.exceptions.session.SessionRequestError: ``errors`` is ``"raise"``
                and a request failed. The other Sessions are deleted.

        Examples:
            >>> from canfar.sessions import Session
            >>> with Session() as session:
            ...     print(session.destroy(["hjko98yg", "ikvp1jtp"]))
            {'hjko98yg': True, 'ikvp1jtp': True}
        """
        replies = self._send(_requests(ids, "DELETE"))
        return _confirm("destroy", replies, errors or self.errors)

    def renew(
        self,
        ids: str | list[str],
        *,
        errors: Literal["ignore", "raise"] | None = None,
    ) -> dict[str, bool]:
        """Renew Sessions before they expire.

        The Server moves the end of each Session to one full lifetime from now. A
        Session with more time left keeps its end, and still reports ``True``. The
        request fails for a Session that has ended, or that still waits in the queue.
        The new end is the ``expiryTime`` in the result of
        [`info`][canfar.sessions.Session.info].

        Args:
            ids: One Session ID, or a list of them.
            errors: ``"ignore"`` logs a failed request and reports ``False`` for it.
                ``"raise"`` raises after the last request. ``None`` uses the client's
                ``errors``.

        Returns:
            ``True`` for each Session that the Server renewed and ``False`` for each
                request that failed, by Session ID.

        Raises:
            canfar.exceptions.session.SessionRequestError: ``errors`` is ``"raise"``
                and a request failed. The other Sessions are renewed.

        Examples:
            >>> from canfar.sessions import Session
            >>> with Session() as session:
            ...     print(session.renew("ikvp1jtp"))
            {'ikvp1jtp': True}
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
        """Delete the Sessions whose names match a prefix.

        This does not ask for confirmation. It deletes only Sessions of one ``kind``
        and one ``status``, by default ``headless`` Sessions that completed.

        Args:
            prefix: Start of the name. An empty text matches every name. A text with
                any of ``.^$*+?{}[]()|`` is a regular expression instead. It may match
                anywhere in the name, unless it starts with ``^``. Use lower case, as
                the Server does for all names.
            kind: Delete only this [kind][canfar.models.types.Kind] of Session.
            status: Delete only Sessions with this
                [status][canfar.models.types.Status].
            errors: ``"ignore"`` logs a failed deletion and reports ``False`` for it.
                ``"raise"`` raises after the last deletion. ``None`` uses the client's
                ``errors``.

        Returns:
            ``True`` for each Session that the Server deleted and ``False`` for each
                deletion that failed, by Session ID. The dictionary is empty when no
                name matched.

        Raises:
            ValueError: ``prefix`` is not a valid regular expression. Nothing was sent.
            pydantic.ValidationError: ``kind`` or ``status`` is not a known value.
                Nothing was sent.
            httpx2.HTTPError: The request for the list of Sessions failed. Nothing was
                deleted, and ``errors`` does not apply here.
            canfar.exceptions.session.SessionRequestError: ``errors`` is ``"raise"``
                and a deletion failed. The other Sessions are deleted.

        Examples:
            >>> from canfar.sessions import Session
            >>> with Session() as session:
            ...     print(session.destroy_with("fit-m31"))
            ...     print(session.destroy_with("^fit-.*-old$", status="Failed"))
            {'hjko98yg': True, 'ikvp1jtp': True}
            {}
        """
        regex = _session_name_pattern(prefix)
        sessions = self.fetch(kind=kind, status=status)
        return self.destroy(_matching_session_ids(sessions, regex), errors=errors)

    def connect(self, ids: list[str] | str) -> None:
        """Open running Sessions in your web browser.

        This skips a Session that does not run yet, and logs a warning.

        Args:
            ids: One Session ID, or a list of them.

        Raises:
            canfar.exceptions.session.SessionRequestError: The client's ``errors`` is
                ``"raise"`` and a request failed. Nothing was opened.

        Examples:
            >>> from canfar.sessions import Session
            >>> with Session() as session:
            ...     session.connect("ikvp1jtp")
        """
        _open(self.info(ids))


class AsyncSession(HTTPClient):
    """Create, monitor and delete your Sessions, with many requests at once.

    It has the same methods as [`Session`][canfar.sessions.Session], for programs that
    use ``asyncio``. A method that takes several Session IDs or replicas sends all its
    requests at the same time, over at most ``concurrency`` connections.

    Methods that take ``errors`` send one request for each Session ID or replica, and
    send them all even when some fail. The setting decides what happens to a request
    that fails in the network or that the Server refuses:

    - ``"ignore"``, the default, leaves it out of the result, or reports ``False``
      for it. It also logs an error, which Python prints by default.
    - ``"raise"`` raises
      [`SessionRequestError`][canfar.exceptions.session.SessionRequestError] after the
      last request. The exception holds the results of the other requests.

    Invalid arguments and [login errors][login-errors] raise under both settings. A
    token or certificate that the Server does not accept counts as a refused request,
    with HTTP status 401.

    The examples run as they are in a notebook or in ``python -m asyncio``. In a script,
    put them into an ``async def`` function and start it with ``asyncio.run()``.

    Examples:
        Run a command, wait for its end, read its output and clean up. When a request
        fails, this stops with an error and leaves the Session as it is:

        >>> import asyncio
        >>> from canfar.sessions import AsyncSession
        >>> async with AsyncSession(errors="raise") as session:
        ...     ids = await session.create(
        ...         "fit-m31",
        ...         "skaha/astroml:latest",
        ...         cmd="python",
        ...         args="/arc/projects/m31/fit.py",
        ...     )
        ...     while (await session.info(ids))[0]["status"] in {"Pending", "Running"}:
        ...         await asyncio.sleep(30)
        ...     print(await session.logs(ids))
        ...     print(await session.destroy(ids))
        {'ikvp1jtp': 'chi2 = 1.02'}
        {'ikvp1jtp': True}
    """

    errors: Literal["ignore", "raise"] = Field(
        "ignore",
        title="Error Policy",
        description=(
            'Policy for failed requests. `"ignore"` logs them and returns the other '
            'results. `"raise"` raises `SessionRequestError` after the last request.'
        ),
    )

    async def _send(
        self, requests: list[_Request], parse: Callable[[Response], Any] = _text
    ) -> Iterator[_Reply]:
        """Send requests at once, and return each parsed reply or HTTP error."""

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
        """List your Sessions.

        Args:
            kind: Keep only this [kind][canfar.models.types.Kind] of Session. ``None``
                keeps all kinds.
            status: Keep only Sessions with this
                [status][canfar.models.types.Status]. ``None`` keeps them all.

        Returns:
            One record for each Session, as the Server sends it, or an empty list.
                [`FetchResponse`][canfar.models.session.FetchResponse] describes the
                keys.

        Raises:
            httpx2.HTTPError: The request failed, or the Server refused it. ``errors``
                does not apply here.
            pydantic.ValidationError: ``kind`` or ``status`` is not a known value.

        Examples:
            >>> from canfar.sessions import AsyncSession
            >>> async with AsyncSession() as session:
            ...     notebooks = await session.fetch(kind="notebook", status="Running")
            ...     for record in notebooks:
            ...         print(record["id"], record["name"])
            ikvp1jtp explore-m31
        """
        parameters = build.fetch_parameters(kind, status)
        return (await self.asynclient.get("session", params=parameters)).json()

    async def stats(self) -> dict[str, Any]:
        """Get the load of the whole platform.

        Returns:
            The statistics as the Server sends them. ``cores`` and ``ram`` hold what
                the Server has set aside for Sessions and what it has in total. ``gpu``
                is there only when the Server reports GPUs.

        Raises:
            httpx2.HTTPError: The request failed, or the Server refused it. ``errors``
                does not apply here.

        Examples:
            >>> from canfar.sessions import AsyncSession
            >>> async with AsyncSession() as session:
            ...     load = await session.stats()
            ...     print(load["cores"]["requestedCPUCores"], "cores requested")
            873.25 cores requested
        """
        return (await self.asynclient.get("session", params={"view": "stats"})).json()

    async def info(
        self,
        ids: list[str] | str,
        *,
        errors: Literal["ignore", "raise"] | None = None,
    ) -> list[dict[str, Any]]:
        """Get the current details of one or more Sessions.

        The Server deletes a finished Session after a while, by default after one hour
        for ``headless`` and after one day for the other kinds. Read its
        [`logs`][canfar.sessions.AsyncSession.logs] before that. Afterwards they are
        gone, and this request fails with HTTP status 404.

        Args:
            ids: One Session ID, or a list of them.
            errors: ``"ignore"`` logs a failed request and leaves that Session out.
                ``"raise"`` raises after the last request. ``None`` uses the client's
                ``errors``.

        Returns:
            One record for each Session whose request succeeded, in the order of
                ``ids``. ``status`` tells whether the Session runs, and ``expiryTime``
                when it ends. [`FetchResponse`][canfar.models.session.FetchResponse]
                describes the other keys.

        Raises:
            canfar.exceptions.session.SessionRequestError: ``errors`` is ``"raise"``
                and a request failed. ``results`` holds the other records.
            json.JSONDecodeError: A reply is not JSON, such as the maintenance page of a
                proxy. ``errors`` does not apply here, and the other records are lost.

        Examples:
            >>> from canfar.sessions import AsyncSession
            >>> async with AsyncSession() as session:
            ...     for record in await session.info(["hjko98yg", "ikvp1jtp"]):
            ...         print(record["id"], record["status"])
            hjko98yg Completed
            ikvp1jtp Running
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
        """Get the logs of one or more Sessions.

        The logs are what a Session has printed to its standard output and standard
        error. They are empty before the Session runs, and after the Server has deleted
        it.

        Args:
            ids: One Session ID, or a list of them.
            verbose: Send the logs to the ``canfar.sessions`` logger instead of
                returning them. ``canfar.configure_logging("info")`` makes them visible.
            errors: ``"ignore"`` logs a failed request and leaves that Session out.
                ``"raise"`` raises after the last request. ``None`` uses the client's
                ``errors``.

        Returns:
            The logs by Session ID, without the Sessions whose request failed. ``None``
                with ``verbose=True``.

        Raises:
            canfar.exceptions.session.SessionRequestError: ``errors`` is ``"raise"``
                and a request failed. ``results`` holds the other logs.

        Examples:
            >>> from canfar.sessions import AsyncSession
            >>> async with AsyncSession() as session:
            ...     texts = await session.logs("ikvp1jtp")
            ...     print(texts["ikvp1jtp"])
            chi2 = 1.02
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
        """Create a canfar session.

        An ID in the result means that the Server accepted the request, not that the
        Session runs already. Check its status with
        [`info`][canfar.sessions.AsyncSession.info], and read its
        [`events`][canfar.sessions.AsyncSession.events] when it stays ``Pending``.

        Without ``cores`` and ``ram``, the Session is flexible. It starts with a small
        guaranteed share, and uses free capacity up to a limit of the Server. With both,
        the Session is fixed. It starts when that much is free, keeps it, and gets no
        more. With only one of them, the other stays flexible.
        [`Context.resources`][canfar.context.Context.resources] lists the amounts that
        the Server offers.

        Args:
            name: Name of the Session, made of letters, digits and hyphens. The Server
                stores it in lower case. With several ``replicas``, each name ends with
                a number, such as ``fit-m31-1``. You can pass a
                [`CreateRequest`][canfar.models.session.CreateRequest] instead, which
                replaces all other arguments except ``errors``.
            image: Container Image, such as ``skaha/astroml:latest``. Without a host it
                comes from ``images.canfar.net``, and without a tag it is ``latest``.
                Leave it out only when ``name`` is a ``CreateRequest``.
            cores: CPU cores to reserve, from 1 to 256.
            ram: Memory to reserve in GB, from 1 to 512. The Server counts ``2**30``
                bytes as 1 GB.
            kind: [Kind][canfar.models.types.Kind] of Session. ``"headless"`` runs a
                command and ends. The other kinds are interactive.
            gpu: GPUs to reserve, from 1 to 28. ``None`` reserves none.
            cmd: Command that a ``headless`` Session runs. ``None`` runs the default
                command of the image.
            args: Arguments for ``cmd``, as one string.
            env: Environment variables for a ``headless`` Session.
            replicas: Number of Sessions to create, from 1 to 256. ``desktop`` and
                ``firefly`` allow only one. Each replica of a ``headless`` Session
                finds its number, counted from 1, in the environment variable
                ``REPLICA_ID``, and the total in ``REPLICA_COUNT``.
            private: Send your credential for the Container Registry of ``image``,
                which must then name its host. ``canfar registry login`` saves one. If
                none is saved, this uses ``CANFAR_REGISTRY__USERNAME`` and
                ``CANFAR_REGISTRY__SECRET``.
            errors: ``"ignore"`` logs a failed request and leaves that replica out.
                ``"raise"`` raises after the last request. ``None`` uses the client's
                ``errors``.

        Returns:
            The Session IDs, in the order of the replicas. With ``"ignore"``, the list
                is shorter when some requests fail, and empty when all fail.

        Raises:
            TypeError: ``image`` is missing, or ``private=True`` comes with a
                ``CreateRequest``, which has its own ``private``.
            pydantic.ValidationError: A value is out of range or not allowed for this
                ``kind``. Nothing was sent.
            canfar.exceptions.session.RegistryCredentialsRequired: ``private`` is set,
                but there is no credential for the host of ``image``. Nothing was sent.
            canfar.exceptions.session.SessionRequestError: ``errors`` is ``"raise"``
                and a request failed. ``results`` holds the IDs of the Sessions that the
                Server did create, and ``errors`` holds the failures by replica number.

        Warns:
            UserWarning: ``cores`` or ``ram`` is set for ``desktop`` or ``firefly``,
                which ignore them.

        Examples:
            >>> from canfar.sessions import AsyncSession
            >>> async with AsyncSession() as session:
            ...     ids = await session.create(
            ...         "fit-m31",
            ...         "skaha/astroml:latest",
            ...         cmd="python",
            ...         args="/arc/projects/m31/fit.py",
            ...         replicas=2,
            ...     )
            ...     print(ids)
            ['hjko98yg', 'ikvp1jtp']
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
        """Get the events of one or more Sessions.

        The events are the steps that the Server took to start a Session. They tell why
        it stays ``Pending``, for example because its image does not exist or because
        too little capacity is free.

        Args:
            ids: One Session ID, or a list of them.
            verbose: Send the events to the ``canfar.sessions`` logger instead of
                returning them. ``canfar.configure_logging("info")`` makes them visible.
            errors: ``"ignore"`` logs a failed request and leaves that Session out.
                ``"raise"`` raises after the last request. ``None`` uses the client's
                ``errors``.

        Returns:
            One dictionary for each Session whose request succeeded, with its ID as the
                key and its events as the value. ``None`` with ``verbose=True``.

        Raises:
            canfar.exceptions.session.SessionRequestError: ``errors`` is ``"raise"``
                and a request failed. ``results`` holds the other events.

        Examples:
            >>> from canfar.sessions import AsyncSession
            >>> async with AsyncSession() as session:
            ...     for entry in await session.events(["hjko98yg", "ikvp1jtp"]):
            ...         for session_id, text in entry.items():
            ...             print(session_id, text)
            hjko98yg Normal Pulled Successfully pulled image
            ikvp1jtp Warning FailedScheduling Insufficient memory
        """
        replies = await self._send(_requests(ids, view="events"))
        return _events(replies, errors or self.errors, verbose)

    async def destroy(
        self,
        ids: str | list[str],
        *,
        errors: Literal["ignore", "raise"] | None = None,
    ) -> dict[str, bool]:
        """Delete one or more Sessions.

        This also ends Sessions that are still running, and does not ask for
        confirmation. You lose ``/scratch`` and unsaved work. Files under ``/arc`` stay.

        Args:
            ids: One Session ID, or a list of them.
            errors: ``"ignore"`` logs a failed request and reports ``False`` for it.
                ``"raise"`` raises after the last request. ``None`` uses the client's
                ``errors``.

        Returns:
            ``True`` for each Session that the Server deleted and ``False`` for each
                request that failed, by Session ID. An ID that the Server does not know
                counts as deleted.

        Raises:
            canfar.exceptions.session.SessionRequestError: ``errors`` is ``"raise"``
                and a request failed. The other Sessions are deleted.

        Examples:
            >>> from canfar.sessions import AsyncSession
            >>> async with AsyncSession() as session:
            ...     print(await session.destroy(["hjko98yg", "ikvp1jtp"]))
            {'hjko98yg': True, 'ikvp1jtp': True}
        """
        replies = await self._send(_requests(ids, "DELETE"))
        return _confirm("destroy", replies, errors or self.errors)

    async def renew(
        self,
        ids: str | list[str],
        *,
        errors: Literal["ignore", "raise"] | None = None,
    ) -> dict[str, bool]:
        """Renew Sessions before they expire.

        The Server moves the end of each Session to one full lifetime from now. A
        Session with more time left keeps its end, and still reports ``True``. The
        request fails for a Session that has ended, or that still waits in the queue.
        The new end is the ``expiryTime`` in the result of
        [`info`][canfar.sessions.AsyncSession.info].

        Args:
            ids: One Session ID, or a list of them.
            errors: ``"ignore"`` logs a failed request and reports ``False`` for it.
                ``"raise"`` raises after the last request. ``None`` uses the client's
                ``errors``.

        Returns:
            ``True`` for each Session that the Server renewed and ``False`` for each
                request that failed, by Session ID.

        Raises:
            canfar.exceptions.session.SessionRequestError: ``errors`` is ``"raise"``
                and a request failed. The other Sessions are renewed.

        Examples:
            >>> from canfar.sessions import AsyncSession
            >>> async with AsyncSession() as session:
            ...     print(await session.renew("ikvp1jtp"))
            {'ikvp1jtp': True}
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
        """Delete the Sessions whose names match a prefix.

        This does not ask for confirmation. It deletes only Sessions of one ``kind``
        and one ``status``, by default ``headless`` Sessions that completed.

        Args:
            prefix: Start of the name. An empty text matches every name. A text with
                any of ``.^$*+?{}[]()|`` is a regular expression instead. It may match
                anywhere in the name, unless it starts with ``^``. Use lower case, as
                the Server does for all names.
            kind: Delete only this [kind][canfar.models.types.Kind] of Session.
            status: Delete only Sessions with this
                [status][canfar.models.types.Status].
            errors: ``"ignore"`` logs a failed deletion and reports ``False`` for it.
                ``"raise"`` raises after the last deletion. ``None`` uses the client's
                ``errors``.

        Returns:
            ``True`` for each Session that the Server deleted and ``False`` for each
                deletion that failed, by Session ID. The dictionary is empty when no
                name matched.

        Raises:
            ValueError: ``prefix`` is not a valid regular expression. Nothing was sent.
            pydantic.ValidationError: ``kind`` or ``status`` is not a known value.
                Nothing was sent.
            httpx2.HTTPError: The request for the list of Sessions failed. Nothing was
                deleted, and ``errors`` does not apply here.
            canfar.exceptions.session.SessionRequestError: ``errors`` is ``"raise"``
                and a deletion failed. The other Sessions are deleted.

        Examples:
            >>> from canfar.sessions import AsyncSession
            >>> async with AsyncSession() as session:
            ...     print(await session.destroy_with("fit-m31"))
            ...     print(await session.destroy_with("^fit-.*-old$", status="Failed"))
            {'hjko98yg': True, 'ikvp1jtp': True}
            {}
        """
        regex = _session_name_pattern(prefix)
        sessions = await self.fetch(kind=kind, status=status)
        return await self.destroy(_matching_session_ids(sessions, regex), errors=errors)

    async def connect(self, ids: list[str] | str) -> None:
        """Open running Sessions in your web browser.

        This skips a Session that does not run yet, and logs a warning.

        Args:
            ids: One Session ID, or a list of them.

        Raises:
            canfar.exceptions.session.SessionRequestError: The client's ``errors`` is
                ``"raise"`` and a request failed. Nothing was opened.

        Examples:
            >>> from canfar.sessions import AsyncSession
            >>> async with AsyncSession() as session:
            ...     await session.connect("ikvp1jtp")
        """
        _open(await self.info(ids))
