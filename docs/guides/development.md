# How to contribute changes locally

Set up a local development workflow for implementing and validating changes in ezplog.

## 🔧 Prerequisites

- Python 3.13+
- Git
- A local clone of the repository

## 📝 Steps

### 1. Create your environment and install dependencies

=== "uv workflow"

    ```bash
    uv sync --extra dev --extra docs --extra test
    ```

=== "pip editable install"

    ```bash
    python -m venv .venv
    . .venv/Scripts/activate
    pip install -e ".[dev,docs,test]"
    ```

### 2. Apply formatting and linting checks

```bash
ruff format src tests
ruff check src tests
```

### 3. Run type checking

```bash
ty check
```

### 4. Run the test suite

```bash
pytest
```

### 5. Build the documentation in strict mode

```bash
uv run poe docs-build
```

Edit logos and the favicon in `assets/branding/`. Both `uv run poe docs` and
`uv run poe docs-build` copy them to `docs/assets/branding/` before Zensical
starts. Restart the preview after changing the originals.

### 6. Regenerate the interactive widgets

The demo and the [snippet generator](../examples/index.md#build-your-own-snippet)
are generated from `docs/examples/nightly_import.py` and the ezplog sources, by
running them with a fixed clock. A test fails while the fragments are out of
date.

```bash
uv run poe docs-widgets
```

## ✅ Quality gate checklist

- [ ] `ruff format src tests` and `ruff check src tests` complete without errors.
- [ ] `ty check` completes with expected diagnostics only.
- [ ] `pytest` passes for impacted modules.
- [ ] `uv run poe docs-build` succeeds with no warnings.
- [ ] Any changed docs remain ==copy-paste runnable==.

## ✅ Result

Your local environment is ready for safe contributions with formatting, typing, tests, and docs checks.
