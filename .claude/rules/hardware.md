---
paths:
  - "omafon/hardware.py"
  - "docs/verkabelung*.md"
  - "docs/stueckliste*.md"
---
# Hardware / pins
- Change the pin assignment only together: GPIO/MCP assignment in `omafon/hardware.py`
  and `docs/verkabelung.md` plus `docs/verkabelung.de.md`. A test checks docs against `hardware.py`.
- Keys are polled at 100 Hz with debouncing (`KeyTracker`); keep the polling path non-blocking.
- Hardware libraries are imported only locally inside functions (tests run without them).
