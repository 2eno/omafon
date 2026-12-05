---
paths:
  - "omafon/phone.py"
  - "omafon/hybrid.py"
  - "omafon/sip.py"
  - "omafon/modem.py"
  - "omafon/telephony.py"
  - "tests/test_hybrid.py"
---
# Emergency call (safety-critical)
- SOS button and cover are wired directly to Pi GPIOs (`PI_INPUTS`) and polled even if
  the MCP23017 fails. A failed amplifier (TPA2016) must not prevent the emergency call.
- Hybrid: the emergency call always has a second path. If one path fails, try the other
  immediately; 110/112 via cellular even without own network. Say "no network" only
  when both paths are missing.
- Hybrid: reject second calls on the other path, never call waiting.
- Any change here needs matching tests in `tests/test_omafon.py` / `tests/test_hybrid.py`.
