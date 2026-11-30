# ///////////////////////////////////////////////////////////////
# EZPL - CLI Info Command
# Project: ezpl
# ///////////////////////////////////////////////////////////////

"""
CLI command for displaying package information.

This module provides the info command for Ezpl.
"""

from __future__ import annotations

# ///////////////////////////////////////////////////////////////
# IMPORTS
# ///////////////////////////////////////////////////////////////
# Standard library imports
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

# Third-party imports
import typer
from rich import box
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

# Local imports
import ezplog

from ...config import ConfigurationManager
from .._console import console

# ///////////////////////////////////////////////////////////////
# COMMANDS
# ///////////////////////////////////////////////////////////////


def info_command() -> None:
    """
    Display package information.

    Show detailed information about the Ezpl package including
    version, location, configuration, and dependencies.
    """
    try:
        # Package info
        ezpl_version = getattr(ezplog, "__version__", "unknown")
        author = getattr(ezplog, "__author__", "unknown")
        maintainer = getattr(ezplog, "__maintainer__", "unknown")
        description = getattr(ezplog, "__description__", "unknown")
        url = getattr(ezplog, "__url__", "unknown")

        # Package location
        try:
            package_path = (
                Path(ezplog.__file__).parent if hasattr(ezplog, "__file__") else None
            )
        except (AttributeError, TypeError, OSError):
            package_path = None

        # Configuration info
        config_manager = ConfigurationManager()
        config_file = config_manager.config_file
        log_file = config_manager.get_log_file()

        # Build info text
        text = Text()

        # Version
        text.append("Version: ", style="bold")
        text.append(f"{ezpl_version}\n", style="default")

        # Author
        text.append("Author: ", style="bold")
        text.append(f"{author}\n", style="default")

        if maintainer != author:
            text.append("Maintainer: ", style="bold")
            text.append(f"{maintainer}\n", style="default")

        # Description
        text.append("\nDescription:\n", style="bold")
        text.append(f"  {description}\n", style="dim")

        # URL
        text.append("\nURL: ", style="bold")
        text.append(f"{url}\n", style="cyan")

        # Package location
        if package_path:
            text.append("\nPackage Location: ", style="bold")
            text.append(f"{package_path}\n", style="dim")

        # Configuration paths
        text.append("\nConfiguration:\n", style="bold")
        text.append("  Config File: ", style="dim")
        text.append(f"{config_file}\n", style="default")
        text.append("  Log File: ", style="dim")
        text.append(f"{log_file}\n", style="default")

        # Display panel
        panel = Panel(
            text,
            title="[bold bright_blue]Ezpl Information[/bold bright_blue]",
            border_style="dim",
            title_align="left",
            padding=(0, 1),
        )
        console.print(panel)

        # Dependencies table
        try:
            import loguru
            import rich

            try:
                typer_version = version("typer")
            except PackageNotFoundError:
                typer_version = "unknown"

            deps_table = Table(
                title="Dependencies",
                show_header=True,
                header_style="bold cyan",
                box=box.ROUNDED,
                border_style="dim",
                title_justify="left",
                title_style="bold",
            )
            deps_table.add_column("Package", style="cyan")
            deps_table.add_column("Version", style="green")

            deps_table.add_row("loguru", getattr(loguru, "__version__", "unknown"))
            deps_table.add_row("rich", getattr(rich, "__version__", "unknown"))
            deps_table.add_row("typer", typer_version)

            console.print("\n")
            console.print(deps_table)
        except (ImportError, OSError, RuntimeError, ValueError) as e:
            console.print(f"[bold red]Error:[/bold red] {e}")

    except (OSError, RuntimeError, ValueError, TypeError, AttributeError) as e:
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(1) from e
