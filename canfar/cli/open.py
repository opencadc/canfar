"""CLI command to open canfar sessions in a web browser."""

import webbrowser

import typer

from canfar.cli.machine import SessionIds, call
from canfar.sessions import connection_url
from canfar.utils.console import emit_cli_active_server_banner


def open_sessions(session_ids: SessionIds) -> None:
    """Open Sessions in your web browser."""
    emit_cli_active_server_banner()

    sessions = call(lambda session: session.info(session_ids))
    if not sessions:
        typer.echo("No information found for the specified session(s).", err=True)
        return

    for info in sessions:
        session_id, url = info.get("id"), connection_url(info)
        if url and webbrowser.open_new_tab(url):
            typer.echo(f"Opening session {session_id} in a new tab.")
        elif url:
            typer.echo(f"No web browser found. Open {url} yourself.", err=True)
        elif info.get("connectURL"):
            typer.echo(
                f"Session {session_id} is not ready to connect "
                f"(status: {info.get('status', 'unknown')}).",
                err=True,
            )
        else:
            typer.echo(f"No connectURL found for session {session_id}.", err=True)
