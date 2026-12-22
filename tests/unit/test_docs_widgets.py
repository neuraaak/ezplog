# ///////////////////////////////////////////////////////////////
# test_docs_widgets - Interactive documentation widget tests
# Project: ezpl
# ///////////////////////////////////////////////////////////////

"""Unit tests for the interactive widgets of the documentation.

They check that the committed fragments match the current ezplog, run the
snippets the documentation can produce, and compare the JavaScript renderer
used in the browser with the Python one.
"""

from __future__ import annotations

# ///////////////////////////////////////////////////////////////
# IMPORTS
# ///////////////////////////////////////////////////////////////
# Standard library imports
import ast
import json
import logging
import os
import runpy
import shutil
import subprocess
from pathlib import Path
from typing import Any

# Third-party imports
import pytest

# Local imports
from ezplog import Ezpl
from ezplog.config import DefaultConfiguration

# ///////////////////////////////////////////////////////////////
# CONSTANTS
# ///////////////////////////////////////////////////////////////

pytestmark = pytest.mark.unit

ROOT = Path(__file__).resolve().parents[2]
WIDGETS = runpy.run_path(str(ROOT / ".scripts/dev/generate_docs_widgets.py"))
TASKS: dict[str, dict[str, Any]] = {t["id"]: t for t in WIDGETS["build_tasks"]()}
HOSTILE = "C:\\new\\\"</script><img src=x>{log_level}\n\u2028'é😀.log"


def _field_choices(task: dict[str, Any], name: str) -> list[Any]:
    field = next(field for field in task["fields"] if field["name"] == name)
    if "choices" in field:
        return [choice["value"] for choice in field["choices"]]
    return [True, False]


CONFIG_ANSWERS = [
    {field["name"]: value}
    for field in TASKS["configure"]["fields"]
    if "key" in field and field["name"] != "log_file"
    for value in _field_choices(TASKS["configure"], field["name"])
]

# ///////////////////////////////////////////////////////////////
# HELPERS
# ///////////////////////////////////////////////////////////////


def render(task_id: str, **answers: Any) -> str:
    """Render the snippet of a task."""
    return WIDGETS["render_snippet"](TASKS[task_id], answers)


def run(source: str) -> dict[str, Any]:
    """Execute a snippet and return its globals."""
    scope: dict[str, Any] = {"__name__": "__main__"}
    exec(compile(source, "app.py", "exec"), scope)  # noqa: S102
    return scope


def settings(ezpl: Ezpl) -> dict[str, Any]:
    """Read the settings that are really in effect."""
    logger = ezpl.get_logger()
    return {
        "printer_level": ezpl.printer_level,
        "logger_level": ezpl.logger_level,
        "log_file": logger.get_log_file().resolve(),
        "rotation": logger.rotation,
        "retention": logger.retention,
        "compression": logger.compression,
        "diagnose": logger.diagnose,
    }


@pytest.fixture
def workdir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Work in an empty folder that also holds the user configuration."""
    for name in [name for name in os.environ if name.startswith("EZPL_")]:
        monkeypatch.delenv(name)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(DefaultConfiguration, "CONFIG_DIR", tmp_path)
    monkeypatch.setattr(DefaultConfiguration, "CONFIG_FILE", tmp_path / "config.json")
    return tmp_path


def settings_from_config(workdir: Path, answers: dict[str, Any]) -> dict[str, Any]:
    """Start ezplog with the generated config.json only."""
    Ezpl.reset()
    config = WIDGETS["render_config"](TASKS["configure"], answers)
    (workdir / "config.json").write_text(config, encoding="utf-8")
    return settings(Ezpl())


# ///////////////////////////////////////////////////////////////
# TESTS — generated fragments
# ///////////////////////////////////////////////////////////////


def test_should_match_the_committed_fragments_when_regenerated() -> None:
    """A changed default, signature or output must come with new fragments."""
    for path, expected in WIDGETS["render_all"]().items():
        assert path.read_text(encoding="utf-8") == expected, (
            f"{path.name} is out of date: run `uv run poe docs-widgets`"
        )


def test_should_ignore_the_user_settings_when_running_the_demo(
    workdir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The fragments must not depend on who generates them."""
    expected = WIDGETS["render_demo"]()
    (workdir / "config.json").write_text('{"indent-symbol": "*"}', encoding="utf-8")
    monkeypatch.setenv("EZPL_INDENT_STEP", "9")

    assert WIDGETS["render_demo"]() == expected


# ///////////////////////////////////////////////////////////////
# TESTS — configuration snippets
# ///////////////////////////////////////////////////////////////


@pytest.mark.parametrize("answers", CONFIG_ANSWERS, ids=str)
def test_should_configure_the_same_when_using_python_or_the_config_file(
    workdir: Path, answers: dict[str, Any]
) -> None:
    """The two files of the generator are presented as equivalent."""
    from_python = settings(run(render("configure", **answers))["ezpl"])

    assert settings_from_config(workdir, answers) == from_python
    assert from_python["log_file"] == (workdir / "ezpl.log").resolve()


@pytest.mark.usefixtures("workdir")
def test_should_apply_every_option_when_running_the_configure_snippet() -> None:
    """Every option of the form reaches ezplog."""
    source = render(
        "configure",
        log_file="other.log",
        log_level="DEBUG",
        file_logger_level="ERROR",
        log_rotation="10 MB",
        log_retention="7 days",
        log_compression="zip",
        log_diagnose=True,
        lock_config=True,
    )

    assert settings(run(source)["ezpl"]) == {
        "printer_level": "DEBUG",
        "logger_level": "ERROR",
        "log_file": Path("other.log").resolve(),
        "rotation": "10 MB",
        "retention": "7 days",
        "compression": "zip",
        "diagnose": True,
    }
    assert Ezpl.is_locked()


def test_should_ignore_the_file_level_when_it_is_in_the_config_file(
    workdir: Path,
) -> None:
    """The note of the generator says so; drop it once this no longer holds."""
    (workdir / "config.json").write_text(
        '{"log-dir": ".", "file-logger-level": "ERROR"}', encoding="utf-8"
    )

    assert Ezpl().logger_level == DefaultConfiguration.LOG_LEVEL


# ///////////////////////////////////////////////////////////////
# TESTS — other snippets
# ///////////////////////////////////////////////////////////////


@pytest.mark.parametrize(("scope", "other_is_logged"), [("all", True), ("one", False)])
def test_should_capture_the_chosen_loggers_when_running_the_hooks_snippet(
    workdir: Path, scope: str, other_is_logged: bool
) -> None:
    """The namespace option decides which records reach the log file."""
    run(render("hooks", scope=scope))
    logging.getLogger("vendor.http.pool").warning("From a child")
    logging.getLogger("other").warning("From another logger")

    logged = (workdir / "ezpl.log").read_text(encoding="utf-8")
    assert "Slow response" in logged
    assert "From a child" in logged
    assert ("From another logger" in logged) is other_is_logged


def test_should_capture_info_when_the_namespace_level_is_set(
    workdir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """One captured namespace still inherits WARNING from the root logger."""
    monkeypatch.setattr(logging.getLogger(), "level", logging.WARNING)
    run(render("hooks", scope="one"))
    logger = logging.getLogger("vendor.http")
    logger.info("Too low")
    logger.setLevel(logging.INFO)
    logger.info("High enough")

    logged = (workdir / "ezpl.log").read_text(encoding="utf-8")
    assert "Too low" not in logged
    assert "High enough" in logged


@pytest.mark.usefixtures("workdir")
@pytest.mark.parametrize("hook_printer", [True, False])
def test_should_follow_the_application_when_running_the_library_snippet(
    capsys: pytest.CaptureFixture[str], hook_printer: bool
) -> None:
    """The library is silent, then uses the application created afterwards."""
    library = run(render("library"))
    library["synchronize"]()
    assert capsys.readouterr().out == ""

    run(render("hooks", hook_printer=hook_printer))
    library["synchronize"]()

    assert ("Synchronization done" in capsys.readouterr().out) is hook_printer
    assert "Synchronization started" in Path("ezpl.log").read_text(encoding="utf-8")


@pytest.mark.usefixtures("workdir")
@pytest.mark.parametrize("output", ["logger", "printer"])
def test_should_run_when_the_library_uses_one_output(output: str) -> None:
    """Each variant imports what it uses."""
    run(render("library", output=output))["synchronize"]()


def test_should_show_real_output_when_displaying_any_element() -> None:
    """ezplog reports a rendering failure in its output instead of raising."""
    fragment = WIDGETS["render_generator"]()

    for answers in WIDGETS["static_answers"](TASKS["display"]):
        source = WIDGETS["render_snippet"](TASKS["display"], answers)
        assert WIDGETS["_preview"](source, hidden=True) in fragment
    assert " error:" not in fragment


# ///////////////////////////////////////////////////////////////
# TESTS — escaping and browser parity
# ///////////////////////////////////////////////////////////////


def test_should_keep_the_exact_path_when_it_contains_special_characters() -> None:
    """A path typed by the reader stays one string, in both files."""
    tree = ast.parse(render("configure", log_file=HOSTILE))
    config = WIDGETS["render_config"](TASKS["configure"], {"log_file": HOSTILE})

    strings = [n.value for n in ast.walk(tree) if isinstance(n, ast.Constant)]
    assert HOSTILE in strings
    assert json.loads(config)["log-file"] == HOSTILE


@pytest.mark.skipif(shutil.which("node") is None, reason="Node.js is not installed")
def test_should_render_the_same_snippet_when_using_the_browser_script() -> None:
    """The page must show the snippets tested above, not a variant."""
    cases: list[tuple[dict[str, Any], dict[str, Any]]] = []
    for task in TASKS.values():
        cases.append((task, {}))
        for field in task["fields"]:
            is_text = "choices" not in field and isinstance(field["value"], str)
            values = ["", HOSTILE] if is_text else _field_choices(task, field["name"])
            cases.extend((task, {field["name"]: value}) for value in values)
    script = ROOT / "docs/javascripts/snippet-generator.js"
    harness = """
        const { readFileSync } = require("node:fs");
        const { runInThisContext } = require("node:vm");
        globalThis.document$ = { subscribe() {} };
        runInThisContext(readFileSync(process.argv[1], "utf8"));
        const cases = JSON.parse(readFileSync(0, "utf8"));
        const rendered = cases.map(([task, answers]) => [
          renderSnippet(task, answers), renderConfig(task, answers),
        ]);
        process.stdout.write(JSON.stringify(rendered));
    """

    result = subprocess.run(  # noqa: S603
        ["node", "-e", harness, str(script)],  # noqa: S607
        input=json.dumps(cases),
        capture_output=True,
        encoding="utf-8",
        check=True,
    )

    assert json.loads(result.stdout) == [
        [WIDGETS["render_snippet"](*case), WIDGETS["render_config"](*case)]
        for case in cases
    ]
