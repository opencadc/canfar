"""CLI command for feedback. It reads no credential and no configuration."""

import typer


def callback() -> None:
    """Print the GitHub chooser for help, feedback, and problem reports."""
    typer.echo("https://github.com/opencadc/canfar/issues/new/choose")
