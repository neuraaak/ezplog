# CLI reference

Command and option reference for the ezplog command-line interface.

## Upgrading to 2.4

**Version 2.4.0 removes the `ezpl` compatibility package. This is a breaking
import change despite retaining the 2.x version number.** Replace
`from ezpl import ...` with `from ezplog import ...`, and import library proxies
from `ezplog.lib_mode`. The command-line executable is still named `ezpl`.

The CLI uses Typer 0.29.3 or newer. Existing command names, short options,
case-insensitive output formats, confirmation prompts, and exit codes are
preserved: success is 0, an operational error is 1, and a usage error is 2.
Running `ezpl` without arguments still displays the welcome screen and help.

Help now uses Typer's Rich panels. Standalone commands appear before command
groups, and option types and defaults are shown. Typer 0.29.3 displays `<bool>`
next to its automatic `--help` option; `--help` remains a flag and takes no value.
Unexpected exception tracebacks never display local variables.

Typer adds runtime dependencies on Pydantic, its compiled `pydantic-core`
extension, `annotated-doc`, `annotated-types`, `typing-inspection`, and
`shellingham`. They are installed even when only the logging library is used.
Click is no longer a direct runtime dependency of ezplog.

The printer keeps its semantic patterns and indentation, with these visible
changes:

- The old bullet and double colon prefix becomes `PATTERN  | message`
  (a thin vertical line replaces `|` on Unicode terminals).
- Wrapped and multiline messages align beneath their text, including indentation.
  Short messages use the direct rendering path.
- Pattern colors use the normal terminal palette instead of `bright_*`;
  INFO, SYSTEM, and DETECT use cyan. Message text uses the terminal's default color.
- Panels have left-aligned titles and quieter borders. The default `panel` and
  `print_panel` border style changes from `blue` to `dim`.
- Semantic panel titles use words such as `Info` and `Success` instead of emoji,
  and their body text uses the default terminal color. Explicit style overrides
  remain supported.
- Tables use rounded, dim borders and left-aligned titles. CLI status messages
  use ASCII labels such as `OK` and `FAIL`, including when redirected on Windows.

The file logger's output format and the application/library mode APIs are unchanged.

## 💻 Usage

```bash
ezpl [OPTIONS] COMMAND [ARGS]...
```

## ⚙️ Global options

| Option      | Short | Description            |
| :---------- | :---- | :--------------------- |
| `--help`    | `-h`  | Show help and exit.    |
| `--version` | `-v`  | Show version and exit. |

## 📋 Command groups

| Group    | Description                                   |
| :------- | :-------------------------------------------- |
| `logs`   | View, search, analyze, and export log files.  |
| `config` | Read, update, and reset configuration values. |

## 📋 logs commands

| Command            | Key options                                                      |
| :----------------- | :--------------------------------------------------------------- |
| `ezpl logs view`   | `--file/-f`, `--lines/-n`, `--level/-l`, `--follow/-F`           |
| `ezpl logs search` | `--file/-f`, `--pattern/-p`, `--level/-l`, `--case-sensitive/-c` |
| `ezpl logs stats`  | `--file/-f`, `--format/-F`                                       |
| `ezpl logs tail`   | `--file/-f`, `--lines/-n`, `--follow/-F`                         |
| `ezpl logs list`   | `--dir/-d`                                                       |
| `ezpl logs clean`  | `--file/-f`, `--days/-d`, `--size/-s`, `--confirm/-y`            |
| `ezpl logs export` | `--file/-f`, `--format/-F`, `--output/-o`                        |

## 📋 config commands

| Command                     | Key options     |
| :-------------------------- | :-------------- |
| `ezpl config get [KEY]`     | `--show-env/-e` |
| `ezpl config set KEY VALUE` | `--env/-e`      |
| `ezpl config reset`         | `--confirm/-y`  |

## 📋 Standalone commands

| Command        | Description                                 |
| :------------- | :------------------------------------------ |
| `ezpl version` | Show package version details.               |
| `ezpl info`    | Show package and configuration information. |
| `ezpl docs`    | Open the online documentation website.      |

## 🧪 Examples

=== "Bash / Zsh"

    ```bash
    ezpl --help
    ezpl -v
    ezpl config get --show-env
    ezpl config set log-level DEBUG --env
    ezpl logs view --lines 100
    ezpl logs search --pattern "error|exception" --level ERROR
    ezpl logs export --format json --output logs.json
    ezpl docs
    ```

=== "PowerShell"

    ```powershell
    ezpl --help
    ezpl -v
    ezpl config get --show-env
    ezpl config set log-level DEBUG --env
    ezpl logs view --lines 100
    ezpl logs search --pattern "error|exception" --level ERROR
    ezpl logs export --format json --output logs.json
    ezpl docs
    ```
