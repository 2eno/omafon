# CLAUDE.md – Omafon

Omafon is a talking phone for people with severe visual impairment: every key press
is announced, calls and SMS are read aloud, SMS can be dictated, and an emergency
button calls a chain of contacts. Safety-critical: the emergency call.
Status: software tested in the simulator, hardware untested.

- Variants: **landline** (Fritz!Box via SIP, `backend: sip`) and **hybrid**
  (plus SIM7600 LTE modem, `backend: hybrid`). No pure mobile variant; `modem.py` is only the cellular part.
- Hardware: Raspberry Pi Zero 2 W, MCP23017 keypad (I²C), TPA2016, MAX17048, CM108.
  Wiring and BOM: `docs/verkabelung.md`, `docs/stueckliste.md`.
- Software: Python 3 asyncio, one event queue, one state machine. Piper TTS
  (fallback espeak-ng), Vosk STT (optionally Whisper). Housing: OpenSCAD in `cad/`.

**Language:** code, comments, logs, dev docs are English. Everything the user hears or
reads on the device (`P` announcements, SMS texts, number words), example-config values
and SCAD parameter names (`teil`, `variante`, `ziffer`) stay **German**.
Every doc has a German twin `*.de.md`; keep both in sync.

## Commands

```bash
uv venv .venv && uv pip install -r requirements-dev.txt   # PyYAML only; venv, not system-wide
python3 -m unittest discover -s tests -v                  # tests (71, ~35 s, no hardware)
python3 -m omafon.main --config config.festnetz.example.yaml --sim  # landline simulator
python3 -m omafon.main --config config.hybrid.example.yaml --sim    # hybrid simulator
python3 -m tools.prerender /etc/omafon/config.yaml        # pre-render announcements (Pi)
```
Simulator keys: `0-9 * #`, `a` call, `h` hang up, `m` message, `i` info, `L<key>` long
press, `sos`; network: `!ring <no>`, `!sms <no> <text>`, `!sag <text>`. OpenSCAD: see `.claude/rules/cad.md`.

## Structure

- `omafon/` – main code: `phone.py` state machine and `P` announcements, `telephony.py`
  backend interface, `sip.py`/`hybrid.py`/`modem.py` backends, `hardware.py`, `audio.py`,
  `stt.py`, `fritz.py`, `notify.py`, `pdu.py`, `numbers.py`, `config.py`; `*sim*.py`/`Sim*` classes are test doubles
- `tests/` – `test_omafon.py` (core, wiring docs vs `hardware.py`), `test_festnetz.py`, `test_hybrid.py`
- `tools/` – `prerender.py`; `cad/` – OpenSCAD housing, keys, cradle
- `docs/` – BOM, wiring, print parts; `systemd/` – service with watchdog; `.github/` – CI

## Hard rules (details by topic in `.claude/rules/`)

1. **Key press to announcement must be immediate.** Digits are announced on `down`.
   Handlers never block; long sequences via `start_job`, short ones via `speak()`.
   No synthesis, I/O or slow `await` on that path.
2. **The emergency call must never depend on I²C or the amplifier.** See `rules/emergency.md`.
3. **Announcement texts only in the `P` dict in `omafon/phone.py`**; then re-run `tools/prerender.py`.
4. Tests run without hardware: import `serial`, `smbus2`, `gpiozero`, `vosk` only inside functions.
5. **Never read messages aloud automatically**: only gong (every `news_signal_minutes`)
   and blinking LED; read on key press. No gong during calls, menus or quiet hours.
6. **Phone talks only through `TelephonyBackend`**; no backend special cases in `phone.py`.
   Optional capabilities (`supports_sms`, `online`, `status_words`) need safe defaults.
7. **Landline: a lost connection is never silent** (`link_lost` announced and repeated;
   dialling without connection says so at once).
8. **Caller names only from contacts and the Fritz!Box phone book**, never the SIP display name (fraud).
9. Never commit real numbers, locations or credentials. `config.yaml` is gitignored;
   example configs use `PLATZHALTER_…` for secrets.
