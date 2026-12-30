# ///////////////////////////////////////////////////////////////
# EZPL - Encoding-safe Rich Console
# Project: ezpl
# ///////////////////////////////////////////////////////////////

"""
Rich console that degrades unencodable characters instead of raising.
"""

from __future__ import annotations

# ///////////////////////////////////////////////////////////////
# IMPORTS
# ///////////////////////////////////////////////////////////////
# Standard library imports
from collections.abc import Iterable

# Third-party imports
from rich.console import Console, ConsoleOptions, RenderableType
from rich.segment import Segment

# ///////////////////////////////////////////////////////////////
# CLASSES
# ///////////////////////////////////////////////////////////////


class EncodingSafeConsole(Console):
    """
    Rich console that replaces the characters its stream cannot encode.

    Every renderable goes through `render()`, so this also covers the glyphs
    that Rich adds itself (tracebacks, spinners, progress bars).
    """

    def render(
        self, renderable: RenderableType, options: ConsoleOptions | None = None
    ) -> Iterable[Segment]:
        """Render an object, replacing unencodable characters."""
        for segment in super().render(renderable, options):
            if segment.text.isascii():
                yield segment
            else:
                yield segment._replace(text=self._encodable(segment.text))

    def _encodable(self, text: str) -> str:
        """Return the text with unencodable characters replaced."""
        errors = getattr(self.file, "errors", None) or "strict"
        if errors not in ("strict", "surrogateescape", "surrogatepass"):
            return text  # Leave custom error handlers to the stream.

        # A failed write leaves the unencodable line in Rich's output buffer.
        encoding = self.encoding
        try:
            text.encode(encoding, errors)
        except UnicodeEncodeError:
            return text.encode(encoding, "replace").decode(encoding)
        return text


# ///////////////////////////////////////////////////////////////
# PUBLIC API
# ///////////////////////////////////////////////////////////////

__all__ = [
    "EncodingSafeConsole",
]
