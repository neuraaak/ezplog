# ///////////////////////////////////////////////////////////////
# EZPL - Log Statistics Utility
# Project: ezpl
# ///////////////////////////////////////////////////////////////

"""
Log statistics utility for CLI operations.

This module provides functionality to calculate statistics from log files.
"""

from __future__ import annotations

# ///////////////////////////////////////////////////////////////
# IMPORTS
# ///////////////////////////////////////////////////////////////
# Standard library imports
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

# Local imports
from ._log_parser import LogParser

# ///////////////////////////////////////////////////////////////
# CLASSES
# ///////////////////////////////////////////////////////////////


@dataclass
class _LogAggregates:
    """Aggregates collected in a single pass over a log file."""

    entry_count: int = 0
    level_counts: Counter[str] = field(default_factory=Counter)
    hour_counts: Counter[str] = field(default_factory=Counter)
    day_counts: Counter[str] = field(default_factory=Counter)
    first: datetime | None = None
    last: datetime | None = None


class LogStatistics:
    """
    Calculate and store statistics from log files.

    The file is read once, and only aggregates are kept: level counts,
    hourly and daily buckets and the first and last timestamps. Entries are never
    retained, so memory does not grow with the number of lines.
    """

    # ///////////////////////////////////////////////////////////////
    # INIT
    # ///////////////////////////////////////////////////////////////

    def __init__(self, log_file: Path) -> None:
        """
        Initialize log statistics calculator.

        Args:
            log_file: Path to the log file
        """
        self.log_file = Path(log_file)
        self.parser = LogParser(self.log_file)
        self._aggregates: _LogAggregates | None = None

    # ------------------------------------------------
    # PRIVATE HELPER METHODS
    # ------------------------------------------------

    def _get_aggregates(self) -> _LogAggregates:
        """Compute the aggregates in one pass over the file (cached)."""
        if self._aggregates is None:
            agg = _LogAggregates()
            for entry in self.parser.parse():
                agg.entry_count += 1
                agg.level_counts[entry.level] += 1
                ts = entry.timestamp
                if ts is None:
                    continue
                hour = ts.strftime("%Y-%m-%d %H:00")
                agg.hour_counts[hour] += 1
                agg.day_counts[hour[:10]] += 1
                if agg.first is None or ts < agg.first:
                    agg.first = ts
                if agg.last is None or ts > agg.last:
                    agg.last = ts
            self._aggregates = agg
        return self._aggregates

    # ///////////////////////////////////////////////////////////////
    # STATISTICS METHODS
    # ///////////////////////////////////////////////////////////////

    def get_level_counts(self) -> dict[str, int]:
        """
        Get count of messages by level.

        Returns:
            Dictionary mapping level names to counts
        """
        return dict(self._get_aggregates().level_counts)

    def get_file_info(self) -> dict[str, Any]:
        """
        Get basic file information.

        Returns:
            Dictionary with file size, line count, etc.
        """
        try:
            size = self.log_file.stat().st_size if self.log_file.exists() else 0
            agg = self._get_aggregates()

            date_range = None
            if agg.first is not None and agg.last is not None:
                date_range = {"first": agg.first, "last": agg.last}

            return {
                "file_path": str(self.log_file),
                "size_bytes": size,
                "size_mb": round(size / (1024 * 1024), 2),
                "line_count": agg.entry_count,
                "date_range": date_range,
            }
        except (OSError, ValueError, TypeError):
            return {
                "file_path": str(self.log_file),
                "size_bytes": 0,
                "size_mb": 0,
                "line_count": 0,
                "date_range": None,
            }

    def get_temporal_distribution(self, period: str = "hour") -> dict[str, int]:
        """
        Get distribution of logs over time.

        Args:
            period: Time period ('hour' or 'day'; any other value buckets
                by minute, in a separate pass over the file)

        Returns:
            Dictionary mapping time periods to log counts
        """
        if period == "hour":
            return dict(self._get_aggregates().hour_counts)
        if period == "day":
            return dict(self._get_aggregates().day_counts)
        minutes: Counter[str] = Counter(
            entry.timestamp.strftime("%Y-%m-%d %H:%M")
            for entry in self.parser.parse()
            if entry.timestamp is not None
        )
        return dict(minutes)

    def get_all_stats(self) -> dict[str, Any]:
        """
        Get all statistics in a single dictionary.

        Returns:
            Dictionary containing all statistics
        """
        return {
            "file_info": self.get_file_info(),
            "level_counts": self.get_level_counts(),
            "temporal_distribution_hour": self.get_temporal_distribution("hour"),
            "temporal_distribution_day": self.get_temporal_distribution("day"),
        }
