# EzPrinter

Rich console printer handler.

## Console output

Labels and indentation convey the meaning of each message. Labels are aligned
beside a dim separator and multiline messages wrap beneath their text:

```text
INFO     │ Application started
SUCCESS  │ Ready
```

The separator falls back to `|` for legacy terminal encodings. If the output
stream cannot encode a character, the printer and its wizard (panels, tables,
JSON, progress bars, tracebacks) use a replacement character without changing
the stream's encoding or error handler. Message text uses the terminal's default foreground color.
`NO_COLOR` is respected. Panels and tables use quieter borders, and explicit
Rich style overrides remain available.

## Rich console access

`printer.console` is a read-only property returning the same `rich.console.Console`
used by the printer and its wizard. Use it for Rich renderables or integrations
that need a console, without accessing private attributes:

```python
from ezplog import Ezpl
from rich.panel import Panel

printer = Ezpl().get_printer()
printer.console.print(Panel("Ready", title="Application"))
```

Subclasses of `EzPrinter` inherit this property. Direct console calls use Rich's
output behavior and bypass ezplog's log-level filtering, labels and indentation.
The property does not create or replace a console, or initialize application
logging; obtain the concrete printer from an initialized `Ezpl` application or
construct `EzPrinter` directly.

## 🔍 API

::: ezplog.handlers.console.EzPrinter
    options:
      show_source: false
      show_root_heading: true
      show_root_full_path: false
      show_symbol_type_heading: true
      show_symbol_type_toc: true
      members_order: source
      group_by_category: true
      show_category_heading: true
      show_if_no_docstring: false
      show_signature_annotations: true
      separate_signature: true
      signature_crossrefs: true
      merge_init_into_class: true
      docstring_style: google
      docstring_section_style: table
