# ///////////////////////////////////////////////////////////////
# EZPL - CLI Integration Tests
# Project: ezpl
# ///////////////////////////////////////////////////////////////

"""
Integration tests for CLI commands with real Ezpl instance.

Tests cover:
- CLI commands with real Ezpl
- Log parsing with real logs
- Statistics on real logs
- Config management via CLI
"""

from __future__ import annotations

# ///////////////////////////////////////////////////////////////
# IMPORTS
# ///////////////////////////////////////////////////////////////
# Standard library imports
import os
import subprocess
import sys
import tomllib
import webbrowser
from pathlib import Path
from unittest.mock import patch

# Third-party imports
import pytest
from typer.testing import CliRunner

# Local imports
from ezplog import Ezpl, __version__
from ezplog.cli.main import cli
from ezplog.cli.utils import UserEnvManager
from ezplog.config import ConfigurationManager
from ezplog.config._defaults import DefaultConfiguration

pytestmark = [pytest.mark.integration, pytest.mark.cli]

# ///////////////////////////////////////////////////////////////
# TESTS
# ///////////////////////////////////////////////////////////////


@pytest.fixture
def cli_runner(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """Create a Typer CLI runner for testing."""
    monkeypatch.setattr(DefaultConfiguration, "CONFIG_FILE", tmp_path / "config.json")
    monkeypatch.setattr(DefaultConfiguration, "LOG_DIR", tmp_path / "logs")
    monkeypatch.setattr(
        UserEnvManager, "_get_env_file_path", lambda _: tmp_path / ".env"
    )
    return CliRunner()


class TestCLIWithEzpl:
    """Tests for CLI commands with real Ezpl instance."""

    def test_should_display_version_when_version_flag_is_given(
        self, cli_runner: CliRunner
    ) -> None:
        """Test version command."""
        result = cli_runner.invoke(cli, ["--version"])
        assert result.exit_code == 0
        assert "version" in result.output.lower() or "ezpl" in result.output.lower()

    def test_should_display_version_when_short_version_flag_is_given(
        self, cli_runner: CliRunner
    ) -> None:
        """Test short version flag."""
        result = cli_runner.invoke(cli, ["-v"])
        assert result.exit_code == 0
        assert "version" in result.output.lower() or "ezpl" in result.output.lower()

    @pytest.mark.parametrize("opened", [True, False])
    def test_should_open_docs_when_docs_command_is_invoked(
        self, cli_runner: CliRunner, opened: bool
    ) -> None:
        """Test docs command."""
        with patch(
            "ezplog.cli.commands._docs.webbrowser.open", return_value=opened
        ) as mocked_open:
            result = cli_runner.invoke(cli, ["docs"])

        assert result.exit_code == 0
        assert (
            "documentation" in result.output.lower()
            or "https://" in result.output.lower()
        )
        mocked_open.assert_called_once_with(
            f"https://neuraaak.github.io/ezplog/{__version__}/", new=2
        )
        url = f"https://neuraaak.github.io/ezplog/{__version__}/"
        assert result.output.strip() == (
            f"Opened documentation: {url}" if opened else url
        )

    @pytest.mark.parametrize("error", [OSError, RuntimeError, webbrowser.Error])
    def test_should_report_error_when_docs_browser_fails(
        self, cli_runner: CliRunner, error: type[Exception]
    ) -> None:
        with patch(
            "ezplog.cli.commands._docs.webbrowser.open",
            side_effect=error("Browser unavailable"),
        ):
            result = cli_runner.invoke(cli, ["docs"])
        assert result.exit_code == 1
        assert "Error: Browser unavailable" in result.output

    def test_should_list_log_files_when_logs_list_command_is_invoked(
        self, cli_runner: CliRunner, temp_log_file: Path
    ) -> None:
        """Test logs list command."""
        # Create some logs
        ezpl = Ezpl(log_file=temp_log_file)
        logger = ezpl.get_logger()
        logger.info("Test message 1")
        logger.info("Test message 2")

        result = cli_runner.invoke(
            cli,
            ["logs", "list", "--dir", str(temp_log_file.parent)],
        )
        assert result.exit_code == 0

    def test_should_return_config_value_when_config_get_command_is_invoked(
        self, cli_runner: CliRunner
    ) -> None:
        """Test config get command."""
        result = cli_runner.invoke(cli, ["config", "get", "log-level"])
        assert result.exit_code == 0

    def test_should_set_config_value_when_config_set_command_is_invoked(
        self,
        cli_runner: CliRunner,
        clean_env: None,  # noqa: ARG002
    ) -> None:
        """Test config set command."""
        result = cli_runner.invoke(cli, ["config", "set", "log-level", "DEBUG"])
        assert result.exit_code == 0

    def test_should_reset_config_when_reset_command_is_confirmed(
        self, cli_runner: CliRunner
    ) -> None:
        """Test config reset command."""
        result = cli_runner.invoke(cli, ["config", "reset", "--confirm"])
        assert result.exit_code == 0


class TestCLILogParsing:
    """Tests for CLI log parsing with real logs."""

    def test_should_view_log_entries_when_log_file_contains_real_logs(
        self, cli_runner: CliRunner, temp_log_file: Path
    ) -> None:
        """Test logs view command with real log file."""
        # Create logs
        ezpl = Ezpl(log_file=temp_log_file)
        logger = ezpl.get_logger()
        logger.info("Test message 1")
        logger.warning("Test message 2")
        logger.error("Test message 3")

        result = cli_runner.invoke(
            cli,
            ["logs", "view", "--file", str(temp_log_file)],
        )
        assert result.exit_code == 0

    def test_should_search_log_entries_when_keyword_pattern_is_given(
        self, cli_runner: CliRunner, temp_log_file: Path
    ) -> None:
        """Test logs search command with real log file."""
        # Create logs
        ezpl = Ezpl(log_file=temp_log_file)
        logger = ezpl.get_logger()
        logger.info("Test message with keyword")
        logger.info("Another message")

        result = cli_runner.invoke(
            cli,
            [
                "logs",
                "search",
                "--pattern",
                "keyword",
                "--file",
                str(temp_log_file),
            ],
        )
        assert result.exit_code == 0

    def test_should_display_log_statistics_when_log_file_contains_real_logs(
        self, cli_runner: CliRunner, temp_log_file: Path
    ) -> None:
        """Test logs stats command with real log file."""
        # Create logs
        ezpl = Ezpl(log_file=temp_log_file)
        logger = ezpl.get_logger()
        logger.info("Test message 1")
        logger.warning("Test message 2")
        logger.error("Test message 3")

        result = cli_runner.invoke(
            cli,
            ["logs", "stats", "--file", str(temp_log_file)],
        )
        assert result.exit_code == 0


class TestCLIConfigManagement:
    """Tests for CLI config management."""

    def test_should_display_all_config_when_no_key_is_specified(
        self, cli_runner: CliRunner
    ) -> None:
        """Test config get all."""
        result = cli_runner.invoke(cli, ["config", "get"])
        assert result.exit_code == 0

    def test_should_reject_extra_arguments_when_config_set_receives_too_many_args(
        self,
        cli_runner: CliRunner,
        clean_env: None,  # noqa: ARG002  # pyright: ignore[reportUnusedVariable]
    ) -> None:
        """Test config set rejects unexpected extra arguments."""
        result = cli_runner.invoke(
            cli, ["config", "set", "log-level", "DEBUG", "printer-level", "INFO"]
        )
        assert result.exit_code != 0


@pytest.mark.parametrize(
    "command",
    [
        "",
        "logs",
        "config",
        "logs view",
        "logs search",
        "logs stats",
        "logs tail",
        "logs list",
        "logs clean",
        "logs export",
        "config get",
        "config set",
        "config reset",
        "docs",
    ],
)
@pytest.mark.parametrize("flag", ["--help", "-h"])
def test_cli_help(cli_runner: CliRunner, command: str, flag: str) -> None:
    result = cli_runner.invoke(cli, [*command.split(), flag])
    assert result.exit_code == 0
    assert "Usage:" in result.output
    assert "--install-completion" not in result.output


def test_cli_without_command(cli_runner: CliRunner) -> None:
    result = cli_runner.invoke(cli, [])
    assert result.exit_code == 0
    assert "Welcome" in result.output
    assert "Usage:" in result.output


@pytest.mark.parametrize(
    "args",
    [
        ["logs", "view", "-f", "missing.log"],
        ["logs", "stats", "--format", "invalid"],
        ["logs", "export", "-F", "invalid"],
        ["logs", "search"],
        ["config", "set"],
    ],
)
def test_cli_usage_errors(cli_runner: CliRunner, args: list[str]) -> None:
    assert cli_runner.invoke(cli, args).exit_code == 2


@pytest.mark.parametrize("command", ["stats", "export"])
def test_cli_formats_ignore_case(
    cli_runner: CliRunner, tmp_path: Path, command: str
) -> None:
    log_file = tmp_path / "case.log"
    log_file.write_text(
        "2024-01-01 10:00:00 | INFO       | test:main:1 - sample\n", encoding="utf-8"
    )
    args = ["logs", command, "-f", str(log_file), "-F"]
    lower = cli_runner.invoke(cli, [*args, "json"])
    upper = cli_runner.invoke(cli, [*args, "JSON"])
    assert lower.exit_code == upper.exit_code == 0
    assert lower.output == upper.output


@pytest.mark.parametrize(
    "answer,confirmed,removed",
    [("n\n", False, False), ("y\n", False, True), ("", True, True)],
)
def test_cli_cleanup_confirmation(
    cli_runner: CliRunner, tmp_path: Path, answer: str, confirmed: bool, removed: bool
) -> None:
    log_file = tmp_path / "clean.log"
    log_file.write_text("sample", encoding="utf-8")
    args = ["logs", "clean", "-f", str(log_file), "--size", "1"]
    if confirmed:
        args.append("-y")
    result = cli_runner.invoke(cli, args, input=answer)
    assert result.exit_code == 0
    assert log_file.exists() is not removed


@pytest.mark.parametrize(
    "answer,confirmed,level",
    [("n\n", False, "DEBUG"), ("y\n", False, "INFO"), ("", True, "INFO")],
)
def test_cli_reset_confirmation(
    cli_runner: CliRunner, answer: str, confirmed: bool, level: str
) -> None:
    assert (
        cli_runner.invoke(cli, ["config", "set", "log-level", "DEBUG"]).exit_code == 0
    )
    args = ["config", "reset"]
    if confirmed:
        args.append("-y")
    assert cli_runner.invoke(cli, args, input=answer).exit_code == 0
    assert ConfigurationManager().get("log-level") == level


def test_cli_operational_error(cli_runner: CliRunner, tmp_path: Path) -> None:
    log_file = tmp_path / "invalid-size.log"
    log_file.write_text("sample", encoding="utf-8")
    result = cli_runner.invoke(
        cli, ["logs", "clean", "-f", str(log_file), "--size", "invalid", "-y"]
    )
    assert result.exit_code == 1
    assert "Invalid size format" in result.output
    assert log_file.exists()


@pytest.mark.parametrize(
    "args,code",
    [(["-v"], 0), (["logs", "view"], 1), (["logs", "view", "-f", "missing.log"], 2)],
)
def test_console_entry_point(tmp_path: Path, args: list[str], code: int) -> None:
    project = Path(__file__).resolve().parents[2]
    metadata = tomllib.loads((project / "pyproject.toml").read_text(encoding="utf-8"))
    assert metadata["project"]["scripts"]["ezpl"] == "ezplog.cli.main:main"
    env = dict(
        os.environ,
        HOME=str(tmp_path),
        USERPROFILE=str(tmp_path),
        APPDATA=str(tmp_path),
        PYTHONIOENCODING="utf-8",
    )
    for key in list(env):
        if key.startswith("EZPL_"):
            del env[key]
    result = subprocess.run(
        [sys.executable, "-c", "from ezplog.cli.main import main; main()", *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=env,
        check=False,
    )
    assert result.returncode == code, result.stderr
    assert "Traceback" not in result.stderr


def test_typer_does_not_show_locals() -> None:
    assert cli.pretty_exceptions_enable is False
    assert cli.pretty_exceptions_show_locals is False


@pytest.mark.parametrize("encoding", ["utf-8", "cp1252"])
def test_welcome_can_be_redirected(tmp_path: Path, encoding: str) -> None:
    env = dict(
        os.environ,
        HOME=str(tmp_path),
        USERPROFILE=str(tmp_path),
        APPDATA=str(tmp_path),
        PYTHONIOENCODING=encoding,
    )
    result = subprocess.run(
        [sys.executable, "-c", "from ezplog.cli.main import main; main()"],
        capture_output=True,
        env=env,
        check=False,
    )
    assert result.returncode == 0
    assert "Welcome" in result.stdout.decode(encoding)
    assert result.stderr == b""


@pytest.mark.parametrize("command", ["set", "export", "clean"])
def test_commands_are_safe_when_redirected_to_cp1252(
    tmp_path: Path, command: str
) -> None:
    first = tmp_path / "first.log"
    second = tmp_path / "second.log"
    for log in (first, second):
        log.write_text(
            "2024-01-01 10:00:00 | INFO       | test:main:1 - sample\n",
            encoding="utf-8",
        )
    output = tmp_path / "export.json"
    commands = {
        "set": ["config", "set", "log-level", "DEBUG"],
        "export": ["logs", "export", "-f", str(first), "-o", str(output)],
        "clean": ["logs", "clean", "--size", "1", "-y"],
    }
    env = dict(
        os.environ,
        HOME=str(tmp_path),
        USERPROFILE=str(tmp_path),
        APPDATA=str(tmp_path),
        EZPL_LOG_DIR=str(tmp_path),
        PYTHONIOENCODING="cp1252",
    )
    result = subprocess.run(
        [
            sys.executable,
            "-c",
            "from ezplog.cli.main import main; main()",
            *commands[command],
        ],
        capture_output=True,
        env=env,
        check=False,
    )
    assert result.returncode == 0, result.stderr.decode("cp1252")
    assert result.stderr == b""
    if command == "clean":
        assert not first.exists()
        assert not second.exists()
    elif command == "export":
        assert output.exists()


def test_entry_point_preserves_interrupt_exit_code(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from importlib import import_module

    module = import_module("ezplog.cli.main")

    def interrupt() -> None:
        raise SystemExit(130)

    monkeypatch.setattr(module, "cli", interrupt)
    with pytest.raises(SystemExit) as caught:
        module.main()
    assert caught.value.code == 1


def test_logs_with_unencodable_text_are_shown_on_cp1252(tmp_path: Path) -> None:
    log = tmp_path / "app.log"
    log.write_text(
        "2024-01-01 10:00:00 | INFO       | test:main:1 - café ✓\n", encoding="utf-8"
    )
    env = dict(
        os.environ,
        HOME=str(tmp_path),
        USERPROFILE=str(tmp_path),
        APPDATA=str(tmp_path),
        PYTHONIOENCODING="cp1252",
    )
    command = ["logs", "view", "-f", str(log)]
    result = subprocess.run(
        [sys.executable, "-c", "from ezplog.cli.main import main; main()", *command],
        capture_output=True,
        env=env,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert "café ?" in result.stdout.decode("cp1252")
