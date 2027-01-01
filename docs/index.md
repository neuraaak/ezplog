---
hide:
  - navigation
  - toc
---

<div class="ez-hero" markdown>

![](assets/branding/logo.svg){ .ez-hero__logo width="128" }

# Ezplog

Readable in the console. Kept on disk. Set up once.
{ .ez-hero__tagline }

[Get started](getting-started.md){ .md-button .md-button--primary }
[Build your snippet](examples/index.md#build-your-own-snippet){ .md-button }

<div class="ez-hero__flow" markdown>

1. [`Ezpl()`](getting-started.md)
2. [Console](api/reference/printer.md)
3. [`app.log`](api/reference/logger.md)

</div>

</div>

--8<-- "includes/logging-demo.md"

Each statement lights up when its result appears. The console output and the log file come from a real run.
{ .ez-demo__caption }

**Ezplog** is a Python logging framework that pairs Rich console output with loguru log files, and lets libraries join in without configuring anything.

[![PyPI version](https://img.shields.io/pypi/v/ezplog?style=flat&logo=pypi&logoColor=white&cacheSeconds=900)](https://pypi.org/project/ezplog/)
[![Python versions](https://img.shields.io/badge/python-3.13%20%7C%203.14%20%7C%203.15-blue?style=flat&logo=python&logoColor=white&cacheSeconds=900)](https://pypi.org/project/ezplog/)
[![PyPI status](https://img.shields.io/pypi/status/ezplog?style=flat&logo=pypi&logoColor=white&cacheSeconds=900)](https://pypi.org/project/ezplog/)
[![License](https://img.shields.io/badge/license-MIT-green?style=flat&logo=github&logoColor=white&cacheSeconds=900)](https://github.com/neuraaak/ezplog/blob/main/LICENSE)
[![CI](https://img.shields.io/github/actions/workflow/status/neuraaak/ezplog/02-tag-sync.yml?branch=main&style=flat&label=ci&logo=githubactions&logoColor=white&cacheSeconds=900)](https://github.com/neuraaak/ezplog/actions/workflows/02-tag-sync.yml?query=branch%3Amain)
[![Docs](https://img.shields.io/badge/docs-GitHub%20Pages-blue?style=flat&logo=materialformkdocs&logoColor=white&cacheSeconds=900)](https://neuraaak.github.io/ezplog/)
[![uv](https://img.shields.io/badge/package%20manager-uv-DE5FE9?style=flat&logo=uv&logoColor=white&cacheSeconds=900)](https://github.com/astral-sh/uv)
[![linter](https://img.shields.io/badge/linter-ruff-D7FF64?style=flat&logo=ruff&logoColor=white&cacheSeconds=900)](https://github.com/astral-sh/ruff)
[![type checker](https://img.shields.io/badge/type%20checker-ty-261230?style=flat&logo=astral&logoColor=white&cacheSeconds=900)](https://github.com/astral-sh/ty)
[![tests](https://img.shields.io/badge/tests-pytest-0A9EDC?style=flat&logo=pytest&logoColor=white&cacheSeconds=900)](https://github.com/pytest-dev/pytest)

## 🚀 Quick start

=== "uv"

    ```bash
    uv add ezplog
    ```

=== "pip"

    ```bash
    pip install ezplog
    ```

```python
from ezplog import Ezpl

ezpl = Ezpl(log_file="app.log", hook_logger=True)  # (1)!
ezpl.info("Application started")
ezpl.get_printer().success("Ready")  # (2)!
```

1. Enables stdlib logger interception for consistent app and library pipelines.
2. Uses Rich console rendering while the file logger writes to disk.

## ✨ Key features

- [Rich console output](api/reference/printer.md): colored patterns, tables, panels, JSON and progress tools.
- [Log files that stay manageable](api/reference/logger.md): a loguru sink with rotation, retention and compression.
- [Works with existing loggers](concepts/dual-mode.md): explicit hooks between app mode, lib mode and the standard logging module.
- [One configuration](guides/configuration.md): arguments, then environment, then file, then defaults.

## 📚 Documentation

<div class="grid cards" markdown>

- :material-rocket-launch: **[Getting started](getting-started.md)**

    ---

    Tutorial for a working setup in a few minutes.

- :material-lightbulb-on: **[Concepts](concepts/index.md)**

    ---

    Architecture rationale and mode interactions.

- :material-map: **[User guides](guides/index.md)**

    ---

    Task-focused configuration and operational recipes.

- :material-api: **[API reference](api/index.md)**

    ---

    Curated API map and auto-generated technical reference.

- :material-console: **[CLI reference](cli/index.md)**

    ---

    Command and option reference for the CLI.

- :material-code-braces: **[Examples](examples/index.md)**

    ---

    A snippet generator and copy-paste runnable scenarios.

- :material-graph: **[Architecture](architecture.md)**

    ---

    Import graph of the package, generated from code.

- :material-shield-check: **[Coverage](coverage.md)**

    ---

    Test coverage report of the package.

- :material-history: **[Changelog](changelog.md)**

    ---

    Released versions and their changes.

</div>

## 📋 Requirements

- Python >= 3.13
- `rich >= 14.0, < 16`
- `loguru >= 0.8.0, < 0.9`
- `typer >= 0.29.3, < 0.30`

## ⚖️ License

MIT. See [LICENSE](https://github.com/neuraaak/ezplog/blob/main/LICENSE).
