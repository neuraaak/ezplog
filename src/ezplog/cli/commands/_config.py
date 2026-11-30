# ///////////////////////////////////////////////////////////////
# EZPL - CLI Config Commands
# Project: ezpl
# ///////////////////////////////////////////////////////////////

"""
CLI commands for configuration management.

This module provides commands for getting, setting, and resetting
Ezpl configuration with support for user environment variables.
"""

from __future__ import annotations

# ///////////////////////////////////////////////////////////////
# IMPORTS
# ///////////////////////////////////////////////////////////////
# Third-party imports
from typing import Annotated

import typer
from rich import box
from rich.table import Table

# Local imports
from ...config import ConfigurationManager
from ...core.exceptions import FileOperationError
from .._console import console
from ..utils._env_manager import UserEnvManager

# ///////////////////////////////////////////////////////////////
# COMMAND GROUP
# ///////////////////////////////////////////////////////////////


config_group = typer.Typer(
    name="config", help="Manage Ezpl configuration", add_completion=False
)


# ///////////////////////////////////////////////////////////////
# COMMANDS
# ///////////////////////////////////////////////////////////////


@config_group.command(name="get", help="Get configuration value(s)")
def get_command(
    key: Annotated[str | None, typer.Argument()] = None,
    show_env: Annotated[
        bool,
        typer.Option(
            "--show-env",
            "-e",
            help="Show environment variable names for each key",
            metavar="",
        ),
    ] = False,
) -> None:
    """
    Get configuration value(s).

    If KEY is provided, display the value for that key.
    Otherwise, display all configuration values.

    Use --show-env to display the corresponding environment variable names.
    """
    try:
        config_manager = ConfigurationManager()
        env_manager = UserEnvManager()

        if key:
            # Get specific key
            value = config_manager.get(key)
            if value is not None:
                console.print(f"[green]{key}[/green]: {value}")
                if show_env and key in env_manager.CONFIG_TO_ENV:
                    env_var = env_manager.CONFIG_TO_ENV[key]
                    console.print(f"[dim]Environment variable: {env_var}[/dim]")
            else:
                console.print(f"[red]Key '{key}' not found[/red]")
        else:
            # Get all config
            all_config = config_manager.get_all()

            if not all_config:
                console.print("[yellow]No configuration found[/yellow]")
                return

            # Display as table
            if show_env:
                table = Table(
                    title="Ezpl Configuration",
                    show_header=True,
                    header_style="bold cyan",
                    box=box.ROUNDED,
                    border_style="dim",
                    title_justify="left",
                    title_style="bold",
                )
                table.add_column("Key", style="cyan", no_wrap=True)
                table.add_column("Value", style="default")
                table.add_column("Env Variable", style="dim")

                for k, v in sorted(all_config.items()):
                    env_var = env_manager.CONFIG_TO_ENV.get(k, "")
                    table.add_row(k, str(v), env_var if env_var else "-")
            else:
                table = Table(
                    title="Ezpl Configuration",
                    show_header=True,
                    header_style="bold cyan",
                    box=box.ROUNDED,
                    border_style="dim",
                    title_justify="left",
                    title_style="bold",
                )
                table.add_column("Key", style="cyan", no_wrap=True)
                table.add_column("Value", style="default")

                for k, v in sorted(all_config.items()):
                    table.add_row(k, str(v))

            console.print(table)
    except (FileOperationError, OSError, ValueError) as e:
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(1) from e


@config_group.command(name="set", help="Set configuration value")
def set_command(
    key: Annotated[str, typer.Argument()],
    value: Annotated[str, typer.Argument()],
    env: Annotated[
        bool,
        typer.Option(
            "--env",
            "-e",
            help="Also set as user environment variable (uses predefined variable name)",
            metavar="",
        ),
    ] = False,
) -> None:
    """
    Set a configuration value.

    Set KEY to VALUE in the configuration file.
    The KEY must be one of the predefined configuration keys (e.g., 'log-level', 'printer-level').

    Use --env to also set it as a user environment variable.
    The environment variable name is automatically determined from the key.
    """
    try:
        # Validate key exists in environment variable mapping
        env_manager = UserEnvManager()
        available_keys = list(env_manager.CONFIG_TO_ENV.keys())

        if key not in available_keys:
            console.print(
                f"[red]FAIL[/red] Invalid configuration key: [cyan]{key}[/cyan]"
            )
            console.print("\n[yellow]Available configuration keys:[/yellow]")
            for available_key in sorted(available_keys):
                env_var_name = env_manager.CONFIG_TO_ENV[available_key]
                console.print(
                    f"  [cyan]{available_key:25}[/cyan] -> [dim]{env_var_name}[/dim]"
                )
            return

        # Set configuration
        config_manager = ConfigurationManager()
        config_manager.set(key, value)
        config_manager.save()

        console.print(
            f"[green]OK[/green] Set [cyan]{key}[/cyan] = [white]{value}[/white]"
        )

        # Set environment variable if requested
        if env:
            env_var_name = env_manager.CONFIG_TO_ENV[key]
            if env_manager.set_user_env(key, value):
                console.print(
                    f"[green]OK[/green] Also set as user environment variable: [dim]{env_var_name}[/dim]"
                )
            else:
                console.print(
                    f"[yellow]WARN[/yellow] Could not set environment variable '{env_var_name}' for '{key}'"
                )
    except (FileOperationError, OSError, ValueError) as e:
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(1) from e


@config_group.command(name="reset", help="Reset configuration to defaults")
def reset_command(
    confirm: Annotated[
        bool,
        typer.Option("--confirm", "-y", help="Skip confirmation prompt", metavar=""),
    ] = False,
) -> None:
    """
    Reset configuration to default values.

    This will reset all configuration values to their defaults
    and remove all user environment variables.
    """
    try:
        if not confirm and not typer.confirm(
            "Are you sure you want to reset all configuration to defaults?"
        ):
            console.print("[yellow]Reset cancelled[/yellow]")
            return

        config_manager = ConfigurationManager()
        config_manager.reset_to_defaults()
        config_manager.save()

        env_manager = UserEnvManager()
        env_manager.remove_all_user_env()

        console.print("[green]OK[/green] Configuration reset to defaults")
        console.print("[green]OK[/green] User environment variables removed")
    except (FileOperationError, OSError, ValueError) as e:
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(1) from e
