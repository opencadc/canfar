"""CLI command to get logs for canfar sessions."""

from rich.errors import MarkupError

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

    console = get_console()
    for session_id, text in all_logs.items():
        console.print(
            f"\n[bold magenta] Logs for session {session_id} [/bold magenta]\n"
        )
        try:
            console.print(console.render_str(text))
        except MarkupError:
            console.print(console.render_str(text, markup=False))
