"""Print the results and errors of commands, for people or as JSON and YAML."""

from __future__ import annotations

import json
import sys
from enum import StrEnum
from typing import TYPE_CHECKING, Any, NoReturn

import yaml
from pydantic import ValidationError
from pydantic_core import to_jsonable_python
from rich.markup import escape

from canfar.config.migration import ConfigResetRequiredError
from canfar.errors import ErrorCode, StructuredError
from canfar.exceptions.context import (
    AuthContextError,
    AuthExpiredError,
    AuthRequiredError,
)
from canfar.utils.console import get_console

if TYPE_CHECKING:
    from httpx2 import HTTPError

    from canfar.hooks.httpx.auth import AuthenticationError
    from canfar.server import ServerSelectorError

    BoundaryError = (
        ConfigResetRequiredError
        | AuthExpiredError
        | AuthContextError
        | AuthenticationError
        | ServerSelectorError
        | json.JSONDecodeError
        | HTTPError
    )
    """Session boundary exceptions shared by ``create`` and ``ps``."""

OUTPUT_CONFLICT_EXIT_CODE = 2
"""Exit code for conflicting machine output flags."""


class OutputMode(StrEnum):
    """Format of the output of a command."""

    HUMAN = "human"
    JSON = "json"
    YAML = "yaml"


def render_stdout(data: Any, mode: OutputMode) -> str:
    """Return command data as JSON or YAML, or ``""`` when people read the output."""
    if mode is OutputMode.HUMAN:
        return ""

    payload = to_jsonable_python(data)
    if mode is OutputMode.JSON:
        return json.dumps(payload, indent=2) + "\n"
    return yaml.safe_dump(payload, sort_keys=False)


def render_stderr_error(error: StructuredError, mode: OutputMode) -> str:
    """Return an error as JSON or YAML, or as plain text for people."""
    if mode is OutputMode.HUMAN:
        return "\n".join(filter(None, (error.message, error.hint))) + "\n"

    payload = error.model_dump(mode="json")
    if mode is OutputMode.JSON:
        return json.dumps(payload, ensure_ascii=False) + "\n"
    return yaml.safe_dump(payload, sort_keys=False, allow_unicode=True)


def explain(error: Exception) -> str:
    """Return the message of an error, for people.

    Each invalid field takes one line, without its value, which may be a secret.
    """
    if not isinstance(error, ValidationError):
        return str(error)
    return "\n".join(
        ": ".join([*map(str, item["loc"]), item["msg"].removeprefix("Value error, ")])
        for item in error.errors()
    )


def boundary_failure(
    err: BoundaryError,
    *,
    transport_message: str = "Request to the Science Platform failed.",
) -> StructuredError:
    """Return the structured error for an exception that ends a command.

    ``transport_message`` is the text for a failed request or an unreadable reply.
    """
    from canfar.hooks.httpx.auth import AuthenticationError  # noqa: PLC0415
    from canfar.server import ServerSelectorError  # noqa: PLC0415

    if isinstance(err, ConfigResetRequiredError):
        return StructuredError(code=err.code, message=err.message, hint=err.hint)
    if isinstance(err, ServerSelectorError):
        return StructuredError(
            code=ErrorCode.SERVER_NONE_AVAILABLE, message=str(err), hint=err.hint
        )
    code, message = ErrorCode.TRANSPORT_FAILURE, str(err)
    if isinstance(err, AuthRequiredError):
        code = ErrorCode.AUTHENTICATION_REQUIRED
        hint = f"Run `canfar login {err.idp}` and retry."
    elif isinstance(err, AuthExpiredError):
        code = ErrorCode.AUTHENTICATION_EXPIRED
        hint = f"Run `canfar login {err.idp}` to authenticate again, then retry."
    elif isinstance(err, AuthContextError):
        code = ErrorCode.AUTHENTICATION_CREDENTIAL_INVALID
        hint = "Check the active Authentication Record and retry."
    elif isinstance(err, AuthenticationError):
        hint = "Retry the command. If it still fails, check the Identity Provider."
    else:
        message = transport_message
        hint = "Check authentication and Science Platform connectivity, then retry."
    return StructuredError(code=code, message=message, hint=hint)


def to_stdout(data: Any, mode: OutputMode) -> None:
    """Write rendered command data to stdout."""
    sys.stdout.write(render_stdout(data, mode))


def to_stderr(error: StructuredError, mode: OutputMode) -> None:
    """Write rendered structured error data to stderr."""
    sys.stderr.write(render_stderr_error(error, mode))


def fail(
    error: StructuredError,
    mode: OutputMode,
    human: str | None = None,
    *,
    code: int = 1,
) -> NoReturn:
    """Report a failed command on stderr in the selected mode, then exit.

    Human mode prints the Rich markup ``human`` instead of the error message.
    """
    if mode is OutputMode.HUMAN:
        console = get_console(stderr=True)
        console.print(human or f"[bold red]{escape(error.message)}[/bold red]")
        if error.hint:
            console.print(f"[dim]{escape(error.hint)}[/dim]")
    else:
        to_stderr(error, mode)
    raise SystemExit(code)


def abort(error: object, hint: str | None = None) -> NoReturn:
    """Print an error that has no JSON or YAML form, then exit."""
    console = get_console(stderr=True)
    console.print(f"[bold red]{error}[/bold red]")
    if hint:
        console.print(hint)
    raise SystemExit(1)


def abort_if_kept(deletions: dict[str, bool]) -> None:
    """Name the Sessions that this could not delete, and exit when there are any."""
    if kept := [identity for identity, deleted in deletions.items() if not deleted]:
        abort(f"Failed to delete {len(kept)} session(s): {', '.join(kept)}")


def warnings(notes: list[str]) -> None:
    """Print each warning about a Session reply once, on stderr."""
    console = get_console(stderr=True)
    console.print("[yellow]Session Response Warnings:[/yellow]")
    for note in dict.fromkeys(notes):
        console.print(f"[dim]- {note}[/dim]")
