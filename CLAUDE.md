# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A small Windows Tkinter GUI (`main.py`, French-language UI) that end users run to re-flash the firmware of an **Orphée** device (an ESP32-based product connected over a CP210x USB-to-UART bridge). There are no tests, linter config, or git history.

## Commands

The venv (`venv/`, Python 3.9, based on `C:\Python39`) contains esptool 4.6.1, pyserial 3.5 and PyInstaller 5.11.

```powershell
.\venv\Scripts\python.exe main.py
```

Build the distributable single-file, windowed exe (output in `dist/Orphee.exe`; the checked-in `Orphee.exe` at the root is a previous build):

```powershell
.\venv\Scripts\pyinstaller.exe Orphee.spec
```

## Architecture and gotchas

- **The whole app is `main.py`**: a root window with four step buttons, each wired to one function:
  1. `installation_python` – shows install instructions (`install_python_helper`) then launches the bundled `ress/python-3.11.3-amd64.exe` installer.
  1bis. `installation_pilote` – runs the bundled CP210x driver installer.
  2. `connexion_en_cours` – pip-installs esptool/pyserial if missing, then runs `esptool.py erase_flash`.
  3. `flash_orphee` – runs `esptool.py write_flash 0x01000 ress/firmware-prod.bin`.
- **esptool is invoked as an external shell command** (`subprocess.Popen("esptool.py ...", shell=True)`), so it resolves from the user's system `PATH` (that's why step 1 installs Python with "Add to PATH"), not from the frozen exe and not necessarily from the vendored `esptool.py` at the repo root (an older v3.2-dev copy). No `--port` is passed; esptool auto-detects the serial port.
- **Progress/error handling is done by parsing esptool's stdout line by line**: lines starting with `A fatal error occurred` or `serial.serialutil.SerialException` raise; `successfully` marks erase completion; the flash percentage is sliced out around the `%` character and pushed into the `result_display_prog` label, and success is detected heuristically (`findpurcent == 30`). Changes to esptool versions/output format can break this parsing.
- **Resources are loaded by relative path** (`ress/...`) and `Orphee.spec` has `datas=[]`, so the `ress/` folder is *not* bundled into the exe — it must ship next to `Orphee.exe` and the app must be run with that folder as the working directory. `ress/` holds the firmware binary (`firmware-prod.bin`), the CP210x driver, the Python installer, the icon and help images.
- Paths in code mix case (`.\Ress\...`, `ress/install.png` vs `ress/Install.png`); this only works because Windows filesystems are case-insensitive.
- Popups (`connect_succes`, `maj_succes`, `install_python_helper`) share a global `pop` and keep `PhotoImage` objects in globals to avoid garbage collection.
- UI strings are user-facing French; keep them in French.

## New device firmware (`firmware/`)

A from-scratch MicroPython replacement for the app inside `ress/firmware-prod.bin` (whose source is not available; that binary is MicroPython v1.19.1 with the original app frozen in). Hardware pins (read from a real device) are in `firmware/config.py`: SSD1680 e-ink 128x250 portrait on SPI1, RGB LED on PWM pins 17/16/4 (common anode → `led_inverted`).

- **Launch path:** on the original firmware a *frozen* `main.py` takes precedence over a filesystem `main.py`, so the app is started from `boot.py` (`import orphee`), but only after a hard reset: after a soft reset (Ctrl-D, mpremote's raw REPL) `boot.py` skips the app so the console stays free. If the app crashes or is interrupted with Ctrl-C, the frozen original app starts as a fallback and needs more Ctrl-C presses before the REPL is reachable. Removing `boot.py`/`orphee.py` from the device restores the original behaviour.
- **Deploy** (needs `pip install mpremote`; device on COM4 here): first get to the REPL by sending Ctrl-C repeatedly (the running app, then the frozen fallback), then from `firmware/`:
  `python -m mpremote connect COM4 resume cp boot.py orphee.py face.py gfx.py ... :` and `python -m mpremote connect COM4 reset` to restart into the app.
- **Screen design (for a ~5-year-old, no numbers):** `face.py` draws a 24 h round dial (noon at top, midnight at bottom; night arc black with moon and stars, day white with a sun, siesta hatched, ticks only at bed/wake/siesta times) with a single hand, plus a mascot whose mood follows the mode (sleep / tired yawning / joy / happy / wink, party hat on birthdays). Below: Zzz at night, sun at wake, bed at routine time, weather in the day; bottom row = routine pictos or the child's name. Dial rendering is per-pixel (`atan2`) and takes ~1.7 s on the device.
- **Display driver:** `epd.py` replays the original driver's exact command sequences (captured by running the frozen `DEPG0213BN` driver with fake SPI/Pin objects): RAM X window bytes 1..16, SW reset before each update, and for partial refresh the 159-byte `WF_PARTIAL` waveform sent with 0x32. Without that waveform a partial refresh leaves the panel unchanged.
- **Refresh policy:** the hand is quantised to `REFRESH_MIN` (15 min); `orphee._view_key()` decides when to redraw (quarter hour, mode change, wink/info overlays, day change, weather arrival). Full (flashing) refresh only at boot, after saving settings, and when entering `wake` or `day`; everything else is a partial refresh.
- **No button on the device** (the old firmware's `BP` pin 19 is not wired to a button). Parents' info (digital time, Wi-Fi, URL, temperatures) is shown for the first minute after power-on (`INFO_MS`, based on `ticks_ms` because NTP makes `time.time()` jump). The mascot winks automatically one quarter-hour out of three during the day. The STA sets `dhcp_hostname="orphee"` so it is easy to find in the router.
- **Power off:** e-ink keeps its last image without power and the device cannot detect an unplug, so the web page has an « Éteindre » button (`POST /off` → `orphee.power_off()`): LED and Wi-Fi off, full white refresh, panel sleep, then an endless idle loop. No `machine.deepsleep()`: the LED pins are no longer driven there and the LED lights up; `led.shutdown()` drives them statically instead. It restarts on replug.
- **Modules:** `orphee.py` (layout, uasyncio tasks: display, button, NTP + weather every 3 h), `schedule.py` (night/siesta/wake/routine/day logic; wake uses that day's rule, bedtime uses the next day's rule), `web.py` (settings page on port 80), `settings.py` (JSON in `settings.json` on the device), `epd.py` (driver), `gfx.py`/`icons.py` (scaled built-in 8x8 font, accents stripped; circles/thick lines/stars; 16x16 ASCII-art pictos), `weather.py` (Open-Meteo), `clock.py` (RTC kept in UTC, offset + European DST).
- **Settings/time:** no Wi-Fi configured, or home Wi-Fi unreachable at boot → access point `Orphee-XXXX` / password in `config.AP_PASSWORD`, page at http://192.168.4.1; saving the form also sets the clock from the phone. With Wi-Fi, time comes from NTP. The RTC is lost on power cut.
- **Testing without looking at the screen:** run a script with `mpremote run` that calls `render()` and prints `ubinascii.hexlify(display.buf)`, then convert the 128x250 MONO_HLSB buffer (1 = white) to a PNG on the PC.
