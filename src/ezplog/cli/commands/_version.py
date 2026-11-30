# ///////////////////////////////////////////////////////////////
# EZPL - CLI Version Command
# Project: ezpl
# ///////////////////////////////////////////////////////////////

"""
CLI command for displaying version information.

This module provides the version command for Ezpl.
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
import ezplog

from .._console import console

# ///////////////////////////////////////////////////////////////
# COMMANDS
# ///////////////////////////////////////////////////////////////


def version_command(
    full: Annotated[
        bool,
        typer.Option(
            "--full", "-f", help="Display full version information", metavar=""
        ),
    ] = False,
) -> None:
    """
    Display version information.

    Show the current version of Ezpl.
    Use --full for detailed version information.
    """
    version = getattr(ezplog, "__version__", "unknown")
    author = getattr(ezplog, "__author__", "unknown")

    if full:
        # Full version info
        text = Text()
        text.append("Ezpl ", style="bold cyan")
        text.append(f"v{version}", style="bold green")
        text.append("\n\n", style="reset")

        text.append("Author: ", style="dim")
        text.append(f"{author}\n", style="default")

        url = getattr(ezplog, "__url__", None)
        if url:
            text.append("URL: ", style="dim")
            text.append(f"{url}\n", style="default")

        panel = Panel(
            text,
            title="[bold bright_blue]Version Information[/bold bright_blue]",
            border_style="dim",
            title_align="left",
            padding=(0, 1),
        )
        console.print(panel)
    else:
        # Simple version
        console.print(
            f"[bold bright_blue]Ezpl[/bold bright_blue] v[bold green]{version}[/bold green]"
        )
