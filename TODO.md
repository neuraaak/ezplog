# TODO

## EzPlog audit follow-up

Findings from the review of commit `4fa8829`. Track progress in the linked issues.

### Blocking

- [ ] Preserve the active log sink when changing the log file fails · 01-ARCH-001 · [#31](https://github.com/neuraaak/ezplog/issues/31)

### Major

- [ ] Restore application logger state when removing the stdlib bridge · 01-ARCH-002 · [#32](https://github.com/neuraaak/ezplog/issues/32)
- [ ] Prevent duplicate logging with overlapping stdlib bridges · 01-ARCH-003 · [#33](https://github.com/neuraaak/ezplog/issues/33)
- [ ] Preserve stdlib log records emitted from stdin · 01-QUAL-001 · [#34](https://github.com/neuraaak/ezplog/issues/34)
- [ ] Isolate user profiles in the test suite · 01-QUAL-002 · [#35](https://github.com/neuraaak/ezplog/issues/35)
- [ ] Keep invalid-filename test artifacts out of the source tree · 01-QUAL-003 · [#38](https://github.com/neuraaak/ezplog/issues/38)
- [ ] Bound the memory used by logs tail · 01-PERF-001 · [#36](https://github.com/neuraaak/ezplog/issues/36)
- [ ] Aggregate logs stats without retaining every record · 01-PERF-002 · [#37](https://github.com/neuraaak/ezplog/issues/37)
- [ ] Align the advertised Python minimum with package metadata · 01-CONF-001 · [#42](https://github.com/neuraaak/ezplog/issues/42)
- [ ] Add Python 3.15 and platform-sensitive checks to CI · 01-CONF-002 · [#40](https://github.com/neuraaak/ezplog/issues/40)
- [ ] Verify the version tag commit before publishing to PyPI · 01-CONF-004 · [#41](https://github.com/neuraaak/ezplog/issues/41)

### Minor

- [ ] Emit PEP 639 SPDX license metadata in the wheel · 01-CONF-003 · [#39](https://github.com/neuraaak/ezplog/issues/39)

## Documentation

- [ ] Add an animated terminal demo and an interactive configuration generator · [#52](https://github.com/neuraaak/ezplog/issues/52)
