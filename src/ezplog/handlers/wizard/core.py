# ///////////////////////////////////////////////////////////////
# EZPL - Wizard Core
# Project: ezpl
# ///////////////////////////////////////////////////////////////

"""
Core RichWizard class for Ezpl logging framework.

This module provides the main RichWizard class that combines all mixins
for panels, tables, JSON, and progress functionality.
"""

from __future__ import annotations

# ///////////////////////////////////////////////////////////////
# IMPORTS
# ///////////////////////////////////////////////////////////////
# Third-party imports
from rich.console import Console
from rich.text import Text

# Local imports
from ...types import Pattern, get_pattern_color
from ...types.enums.patterns import _PATTERN_PREFIX
from ._json import JsonMixin
from ._panels import PanelMixin
from ._progress import ProgressMixin
from ._tables import TableMixin
from .dynamic import DynamicProgressMixin

# ///////////////////////////////////////////////////////////////
# CLASSES
# ///////////////////////////////////////////////////////////////


class RichWizard(
    PanelMixin, TableMixin, JsonMixin, ProgressMixin, DynamicProgressMixin
):
    """
    Rich Wizard for advanced console display capabilities.

    This class provides specialized methods for creating and displaying
    Rich-based panels, tables, JSON, and other formatted outputs,
    including advanced progress bars.

    The class combines multiple mixins to provide a unified API:
    - PanelMixin: Panel display methods
    - TableMixin: Table display methods
    - JsonMixin: JSON display methods
    - ProgressMixin: Progress bar methods
    - DynamicProgressMixin: Dynamic layered progress bar methods
    """

    # ///////////////////////////////////////////////////////////////
    # INIT
    # ///////////////////////////////////////////////////////////////

    def __init__(self, console: Console) -> None:
        """
        Initialize the Rich Wizard.

        Args:
            console: Rich Console instance to use for output
        """
        self._console = console
        prefix = Text(
            _PATTERN_PREFIX.format(
                name=Pattern.SYSTEM.value,
                separator="|" if self._console.options.ascii_only else "│",
            )
        )
        prefix.stylize(f"bold {get_pattern_color(Pattern.SYSTEM)}", 0, 8)
        prefix.stylize("dim", 8)
        self._progress_prefix = prefix.markup

    # ///////////////////////////////////////////////////////////////
    # REPRESENTATION METHODS
    # ///////////////////////////////////////////////////////////////

    def __str__(self) -> str:
        """String representation of the Rich Wizard."""
        return "RichWizard()"

    def __repr__(self) -> str:
        """Detailed string representation of the Rich Wizard."""
        return "RichWizard(console=Console())"


# ///////////////////////////////////////////////////////////////
# PUBLIC API
# ///////////////////////////////////////////////////////////////

__all__ = [
    "RichWizard",
]
