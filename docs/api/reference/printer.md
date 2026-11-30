# EzPrinter

Rich console printer handler.

## Console output

Messages retain semantic labels and indentation. Since 2.4, labels are aligned
beside a dim separator and multiline messages wrap beneath their text:

```text
INFO     │ Application started
SUCCESS  │ Ready
```

The separator falls back to `|` for legacy terminal encodings. Message text uses
the terminal's default foreground color; `NO_COLOR` is respected. Panels and
tables use quieter borders, and explicit Rich style overrides remain available.
See the [2.4 migration notes](../../cli/index.md#upgrading-to-24) for display changes.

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
