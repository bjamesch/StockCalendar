# AGENTS.md

## Cursor Cloud specific instructions

This repo is **hardware-bound firmware** for a Raspberry Pi Zero 2 W driving a
Waveshare 7.3" e-paper panel (see `README.md` and `SETUP.md`). It is not a
typical server app — most of it only fully runs on the physical Pi. Keep this
in mind before assuming something is broken.

### What actually runs in the cloud VM (no Pi hardware)

- **`web_edit.py`** — the only fully runnable service off-device. Stdlib-only
  HTTP form on `0.0.0.0:8080`. Run with `python3 web_edit.py`. Use this for
  end-to-end demos: GET `/` renders the form; POST saves `erin_savings.json`
  and appends to `cash_history.json`.
- The `*_source.py` data-fetch modules (`stock_source.py`, `stock_history.py`,
  `weather_source.py`) are stdlib + `urllib` and import/run off-device; they
  hit external APIs (TWSE, Yahoo, Taiwan CWA) and degrade gracefully to cached
  JSON when the network or `cwa_api_key.txt` is missing.

### What CANNOT fully run off-device (expected failures)

- **`dashboard.py`**, **`test_display.py`**, **`battery_log.py`** require Pi
  peripherals via `spidev` / `gpiozero` (SPI/GPIO) and `smbus` (I2C). These
  libraries are not installable/usable off-Pi.
- Importing `lib.epd7in3e` triggers `lib/epdconfig.py`'s platform auto-detect
  at module load and raises `RuntimeError: Cannot find sysfs_software_spi.so`
  off-device.
- **Important, non-obvious:** when `web_edit.py` saves, it shells out to
  `python3 dashboard.py --force` in the **background**. Off-device that
  subprocess fails with the SPI error above and prints a traceback to the
  server log. This is **expected** and does **not** affect the web service —
  the save + history-record already completed before the subprocess runs.

### Dependencies

- Only pip dependency for the non-hardware code path is **Pillow** (used by
  `dashboard.py` and `lib/epd7in3e.py`). `web_edit.py` needs nothing beyond
  stdlib. Installed by the update script.
- Rendering with `dashboard.py` also needs the **Quicksand** font at
  `/usr/share/fonts/truetype/quicksand/` (Debian/Ubuntu package
  `fonts-quicksand`, installed via apt). Not needed to run `web_edit.py`.
- There is no `requirements.txt` / `pyproject.toml` — this is deliberate,
  stdlib-first project style. Do not add a manifest unless asked.

### Lint / test / build / run

- **No automated test suite** and **no configured linter** exist.
  `test_display.py` is a hardware sanity check, not a unit test.
- Static check available: `python3 -m py_compile *.py lib/*.py`.
- There is no build step (interpreted Python).
- Run the app: `python3 web_edit.py` (port 8080).

### State / secrets

- Runtime state (`*.json`, `*.csv`, `*.log`, `.dashboard.lock`, etc.) and the
  secret `cwa_api_key.txt` are gitignored and regenerated at runtime. It is
  normal for them to be absent on a fresh checkout.

Full architecture, data-source, and cron details are in `SETUP.md`; project
story and layout are in `README.md`.
