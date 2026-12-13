# ///////////////////////////////////////////////////////////////
# EZPL - Tests unitaires CLI Utils
# Project: ezpl
# ///////////////////////////////////////////////////////////////

"""
Unit tests for CLI utility modules.

Tests cover:
- UserEnvManager behavior and error paths
- LogParser trailing-entry retrieval
- LogStatistics aggregation and fallback behavior
"""

from __future__ import annotations

# ///////////////////////////////////////////////////////////////
# IMPORTS
# ///////////////////////////////////////////////////////////////
# Standard library imports
from pathlib import Path
from unittest.mock import patch

# Local imports
from ezplog.cli.utils import LogParser, LogStatistics, UserEnvManager

# ///////////////////////////////////////////////////////////////
# TESTS
# ///////////////////////////////////////////////////////////////


class TestUserEnvManager:
    """Tests for UserEnvManager."""

    def test_should_set_get_and_remove_env_var_when_full_cycle_is_performed(
        self, temp_dir: Path
    ) -> None:
        """Set, read, then remove a managed environment variable."""
        manager = UserEnvManager()
        manager.env_file = temp_dir / ".env"

        assert manager.set_user_env("log-level", "DEBUG") is True
        assert manager.get_user_env("log-level") == "DEBUG"

        assert manager.remove_user_env("log-level") is True
        assert manager.get_user_env("log-level") is None

    def test_should_return_false_when_set_user_env_encounters_io_error(
        self, temp_dir: Path
    ) -> None:
        """set_user_env should return False on I/O errors."""
        manager = UserEnvManager()
        manager.env_file = temp_dir / ".env"

        with patch.object(manager, "_save_env_file", side_effect=OSError("write")):
            assert manager.set_user_env("log-level", "INFO") is False

    def test_should_return_false_when_remove_all_user_env_encounters_load_error(
        self,
    ) -> None:
        """remove_all_user_env should return False when loading fails."""
        manager = UserEnvManager()

        with patch.object(manager, "_load_env_file", side_effect=ValueError("bad")):
            assert manager.remove_all_user_env() is False


def _write_numbered_log(path: Path, count: int) -> Path:
    """Write ``count`` INFO entries whose messages are ``msg 1`` .. ``msg N``."""
    path.write_text(
        "".join(
            f"2026-02-14 10:00:00 | INFO      | app:main:10 - msg {i}\n"
            for i in range(1, count + 1)
        ),
        encoding="utf-8",
    )
    return path


class TestLogParserLastLines:
    """Tests for LogParser.get_last_lines."""

    def test_should_return_trailing_entries_in_order_when_log_is_longer(
        self, temp_dir: Path
    ) -> None:
        """Return only the last N entries, oldest first."""
        parser = LogParser(_write_numbered_log(temp_dir / "tail.log", 10))

        entries = parser.get_last_lines(3)

        assert [e.message for e in entries] == ["msg 8", "msg 9", "msg 10"]

    def test_should_return_all_entries_when_log_is_shorter_than_limit(
        self, temp_dir: Path
    ) -> None:
        """Return every entry when fewer than N exist."""
        parser = LogParser(_write_numbered_log(temp_dir / "short.log", 2))

        assert len(parser.get_last_lines(5)) == 2

    def test_should_return_empty_list_when_limit_is_zero_or_negative(
        self, temp_dir: Path
    ) -> None:
        """A zero or negative limit returns no entries."""
        parser = LogParser(_write_numbered_log(temp_dir / "zero.log", 5))

        assert parser.get_last_lines(0) == []
        assert parser.get_last_lines(-2) == []


class TestLogStatistics:
    """Tests for LogStatistics."""

    def test_should_compute_level_counts_and_file_info_when_log_file_is_valid(
        self, temp_dir: Path
    ) -> None:
        """Compute counts and basic file information from a valid log file."""
        log_file = temp_dir / "stats.log"
        log_file.write_text(
            "2026-02-14 10:00:00 | INFO      | app:main:10 - Hello\n"
            "2026-02-14 10:01:00 | ERROR     | app:main:11 - Boom\n",
            encoding="utf-8",
        )

        stats = LogStatistics(log_file)

        level_counts = stats.get_level_counts()
        assert level_counts.get("INFO") == 1
        assert level_counts.get("ERROR") == 1

        file_info = stats.get_file_info()
        assert file_info["line_count"] == 2
        assert file_info["size_bytes"] > 0

    def test_should_aggregate_dates_and_buckets_in_one_pass(
        self, temp_dir: Path
    ) -> None:
        """Compute date range and hour/day/minute buckets from a single read."""
        log_file = temp_dir / "buckets.log"
        log_file.write_text(
            "2026-02-14 10:05:00 | INFO      | app:main:10 - a\n"
            "2026-02-14 10:05:30 | INFO      | app:main:10 - b\n"
            "2026-02-14 11:00:00 | WARNING   | app:main:10 - c\n"
            "2026-02-15 09:00:00 | ERROR     | app:main:10 - d\n",
            encoding="utf-8",
        )
        stats = LogStatistics(log_file)

        with patch.object(stats.parser, "parse", wraps=stats.parser.parse) as parse_spy:
            all_stats = stats.get_all_stats()

        assert parse_spy.call_count == 1
        date_range = all_stats["file_info"]["date_range"]
        assert date_range["first"].isoformat() == "2026-02-14T10:05:00"
        assert date_range["last"].isoformat() == "2026-02-15T09:00:00"
        assert all_stats["temporal_distribution_hour"] == {
            "2026-02-14 10:00": 2,
            "2026-02-14 11:00": 1,
            "2026-02-15 09:00": 1,
        }
        assert all_stats["temporal_distribution_day"] == {
            "2026-02-14": 3,
            "2026-02-15": 1,
        }
        assert stats.get_temporal_distribution("minute")["2026-02-14 10:05"] == 2

    def test_should_return_fallback_file_info_when_aggregation_raises_error(
        self, temp_dir: Path
    ) -> None:
        """Return fallback file info structure when stats computation fails."""
        log_file = temp_dir / "stats_error.log"
        log_file.write_text(
            "2026-02-14 10:00:00 | INFO      | app:main:10 - Hello\n",
            encoding="utf-8",
        )

        stats = LogStatistics(log_file)
        with patch.object(stats, "_get_aggregates", side_effect=ValueError("broken")):
            file_info = stats.get_file_info()

        assert file_info["line_count"] == 0
        assert file_info["date_range"] is None
