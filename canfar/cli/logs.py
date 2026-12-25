"""CLI command to get logs for canfar sessions."""

import typer

from canfar.cli.machine import SessionIds, call
from canfar.utils.console import emit_cli_active_server_banner, get_console


def get_logs(session_ids: SessionIds) -> None:
    """Show the logs of Sessions."""
    emit_cli_active_server_banner()

    all_logs = call(lambda session: session.logs(session_ids))
    if not all_logs:
        get_console(stderr=True).print(
            "[yellow]No logs found for the specified session(s).[/yellow]"
        )
        return

    for session_id, text in all_logs.items():
        get_console().print(
            f"\n[bold magenta] Logs for session {session_id} [/bold magenta]\n"
        )
        typer.echo(text)
