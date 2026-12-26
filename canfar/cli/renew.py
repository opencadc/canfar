"""CLI command to renew canfar sessions."""

from rich.markup import escape

from canfar.cli.machine import SessionIds, call
from canfar.utils.console import emit_cli_active_server_banner, get_console


def renew_sessions(session_ids: SessionIds) -> None:
    """Renew Sessions before they expire."""
    emit_cli_active_server_banner()

    results = call(lambda session: session.renew(session_ids))
    if renewed := sum(results.values()):
        get_console().print(
            f"[bold green]Successfully renewed {renewed} session(s).[/bold green]"
        )
    if failed := [identity for identity, ok in results.items() if not ok]:
        get_console(stderr=True).print(
            f"[bold red]Failed to renew {len(failed)} "
            f"session(s): {escape(', '.join(failed))}[/bold red]"
        )
