"""CLI command for feedback. It reads no credential and no configuration."""

import typer


def callback() -> None:
    """Print the link for help, feedback, and bug reports."""
    typer.echo("https://github.com/opencadc/canfar/issues/new/choose")
