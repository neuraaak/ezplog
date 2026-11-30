# ///////////////////////////////////////////////////////////////
# EZPL - CLI Main Entry Point
# Project: ezpl
# ///////////////////////////////////////////////////////////////

"""
Main CLI entry point for Ezpl logging framework.

This module provides the command-line interface for managing Ezpl
configuration, viewing logs, and performing various operations.
"""

from __future__ import annotations

# ///////////////////////////////////////////////////////////////
# IMPORTS
# ///////////////////////////////////////////////////////////////
# Third-party imports
from typing import Annotated

import typer
from rich.panel import Panel
from rich.text import Text

# Local imports
from .._version import __version__
from ._console import console
from .commands import _config, _docs, _info, _logs, _version

# ///////////////////////////////////////////////////////////////
# CLI GROUP
# ///////////////////////////////////////////////////////////////


cli = typer.Typer(
    name="ezpl",
    invoke_without_command=True,
    context_settings={"help_option_names": ["-h", "--help"]},
    add_completion=False,
    pretty_exceptions_enable=False,
    pretty_exceptions_show_locals=False,
)


def _version_callback(value: bool) -> None:
    if value:
        typer.echo(f"Ezpl CLI version {__version__}")
        raise typer.Exit()


def _cli_callback(
    ctx: typer.Context,
    _version: Annotated[
        bool,
        typer.Option(
            "--version",
            "-v",
            callback=_version_callback,
            is_eager=True,
            help="Show the version and exit.",
            metavar="",
        ),
    ] = False,
) -> None:
    """
    Ezpl CLI - Modern Python Logging Framework

    Command-line interface for managing Ezpl logging configuration,
    viewing logs, and performing various operations.

    Use 'ezpl <command> --help' for more information on a specific command.
    """
    # If no subcommand is invoked, display the welcome screen and help
    if ctx.invoked_subcommand is None:
        _display_welcome()
        typer.echo(ctx.get_help())


cli.callback()(_cli_callback)


def _display_welcome() -> None:
    """Display welcome message with Rich."""
    try:
        welcome_text = Text()
        welcome_text.append("Ezpl CLI", style="bold cyan")
        welcome_text.append("\nModern Python Logging Framework", style="dim")

        panel = Panel(
            welcome_text,
            title="Welcome",
            title_align="left",
            border_style="dim",
            padding=(0, 1),
        )
        console.print(panel)
    except (OSError, RuntimeError, ValueError):
        # Fallback if Rich is not available
        typer.echo("Ezpl CLI - Modern Python Logging Framework")


# ///////////////////////////////////////////////////////////////
# COMMAND GROUPS
# ///////////////////////////////////////////////////////////////


# Register commands and groups
cli.add_typer(_logs.logs_group, name="logs")
cli.add_typer(_config.config_group, name="config")
cli.command("docs", help="Open the online documentation")(_docs.docs_command)
cli.command("info", help="Display package information")(_info.info_command)
cli.command("version", help="Display version information")(_version.version_command)


# ///////////////////////////////////////////////////////////////
# MAIN ENTRY POINT
# ///////////////////////////////////////////////////////////////


def main() -> None:
    """
    Main entry point for the CLI.

    This function is called when the CLI is invoked from the command line.
    """
    try:
        cli()
    except SystemExit as e:
        if e.code == 130:
            console.print("\n[yellow]Interrupted by user[/yellow]")
            raise SystemExit(1) from e
        raise
    except KeyboardInterrupt as e:
        console.print("\n[yellow]Interrupted by user[/yellow]")
        raise SystemExit(1) from e
    except (OSError, RuntimeError, ValueError) as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        raise SystemExit(1) from e


if __name__ == "__main__":
    main()
