# GHelper-Linux Fork — AI Agent Codebase Map

> **Read this file first** in new chats instead of scanning or grepping the whole repository.
> For workspace rules, branch policy, and maintenance checklists, see [`scratch/agents.md`](agents.md).
> For planned features and backlog items, see [`scratch/future_plans.md`](future_plans.md).

## Quick Project Facts
- **Repo / Fork**: `Codecity001/GHelper-Linux` (fork of `Bansaidnes/GHelper-Linux`, Linux port of `seerge/g-helper`)
- **Branches**:
  - `main` — mirrors upstream `Bansaidnes/GHelper-Linux`
  - `fork-additions` — upstream-PR-ready feature & fix commits (no fork URLs, no `scratch/`)
  - `myfork` — personal release branch (`fork-additions` + fork CI/updater URLs + `scratch/`)
- **Stack**: Python 3.13/3.14, PySide6 (Qt 6 widgets), `dbus-python`, `numpy`, `evdev`, C Wayland helpers (`idle-helper/`, `gamma-helper/`), privileged Python root helper (`helper/ghelper-linux-helper` via `pkexec` + Polkit), AppImage packaging (`packaging/appimage/`)
- **Test Hardware**: 2025 ASUS ROG Zephyrus G14 (`GA403WR`, Ryzen AI 9 HX 370 / Radeon 890M, RTX 5070 Ti Laptop GPU, Samsung `ATNA40CU05-0` 2880x1800 60/120 Hz OLED) on CachyOS + Niri + `cardwired`
- **Legend**: `[Fork]` = added or extended in `fork-additions` / `myfork`.

---

## 1. Architecture & Runtime Flow
- **Entry & Modes**: `ghelper_linux/__main__.py` parses CLI flags (`--tray`, `--show`, `--key`, `--status`, `--speakers-daemon`, `--simulate`, etc.) and launches either the Qt tray app (`app.py`), IPC client (`ipc.py`), CLI ops (`cli_ops.py`), or standalone daemons.
- **Controller & Config**: `controller.py` is the central hub coordinating performance modes, fan curves, CPU/GPU power limits (`asus-armoury` + `ryzenadj`), undervolting, battery charge limits, GPU modes (`cardwire` / `asus-armoury`), and hardware quirks (`model.py`). Settings persist to `~/.config/ghelper-linux/config.json` via `config.py`.
- **Events & Sensors**: `events.py` polls `backend/sensors.py` (CPU/GPU/iGPU temps, fan RPMs, AC/battery watts, sleep-gap resume detection) and emits Qt signals (`tick`, `power_changed`, `resumed`, `lid_changed`) to the UI and background `services/`.
- **Desktop Abstraction**: `desktop/__init__.py` auto-detects KDE, GNOME, Niri `[Fork]`, wlroots (Hyprland/Sway), or X11. Backends implement refresh rate, output toggling, HDR, ICC profiles, Night Light / color temp (`color_visual.py`), global shortcuts, idle watching (`idle-helper`), and OSD notifications.
- **Root Boundary**: Privileged sysfs writes, `ryzenadj`, NVIDIA NVML offsets/clocks, `cardwire` setup, and XG Mobile switches are strictly allowlisted and range-validated inside `helper/ghelper-linux-helper` (installed at `/usr/local/libexec/ghelper-linux-helper`).
- **UI**: `ui/settings.py` hosts the main window assembled from modular `ui/sections/*` cards, plus secondary windows (`ui/fans.py`, `ui/extra.py`, `ui/speakers.py`, `ui/peripherals.py`, `ui/matrix.py`, `ui/slash.py`, `ui/updates.py`) and `tray.py`.

---

## 2. Clean Directory Tree

```text
GHelper-Linux/
├── .github/workflows/           # CI: appimage.yml [Fork], tests, lint
├── gamma-helper/                # [Fork] C Wayland zwlr_gamma_control_manager_v1 helper for Niri color temp/Eyecare
├── idle-helper/                 # C Wayland ext-idle-notify-v1 helper for keyboard backlight idle timeout
├── helper/                      # Privileged pkexec root helper (ghelper-linux-helper) + Polkit policy
├── packaging/                   # udev rules, systemd units, .desktop, KDE scripts, AUR, AppImage build
│   └── appimage/                # build.sh [Fork], trim_qt.py
├── docs/                        # NOT-PORTED.md, user/reference site docs
├── ghelper_linux/
│   ├── __main__.py, app.py, controller.py, config.py, events.py, model.py, sysfs.py
│   ├── actions.py, cli_ops.py, ipc.py, status.py, tray.py [Fork], osd.py, shortcuts.py, hotkeys.py
│   ├── autostart.py, audio.py, hid.py, idle.py, logind.py, applog.py, errors.py, simulate.py
│   ├── backend/                 # Hardware & system backends (power, sensors, pci, gfx, speakers, color, aura, etc.)
│   │   └── peripherals/         # ASUS ROG mouse/headset HID protocol drivers
│   ├── desktop/                 # Compositor/DE backends: base [Fork], kde, gnome, niri [Fork], wlroots, x11, portal
│   ├── services/                # Background Qt services (display, games, gpu_watch, mode_watch, speakers [Fork], etc.)
│   ├── overlay/                 # On-screen performance HUD / MangoHud integration
│   ├── kwin/                    # KWin window placement script
│   └── ui/                      # Main window, secondary windows, theme, icons, and sections/
│       └── sections/            # Modular main-window cards (performance, gpu [Fork], screen, visual, keyboard, etc.)
├── tests/                       # pytest suite + sysfs/CLI fixtures (tests/fixtures/sysfs/*)
├── install.sh [Fork], get.sh [Fork], pyproject.toml
└── scratch/                     # [Fork] Agent docs (codebase.md, agents.md, future_plans.md) — myfork only
```

---

## 3. Feature-to-Files Quick Lookup Index

| Feature / Domain | Core / Controller | Backend / Desktop / Helper | UI / Services / Tests |
| :--- | :--- | :--- | :--- |
| **Performance modes, fan curves, CPU power limits & sub-min `ryzenadj`** `[Fork]` | `controller.py` `[Fork]`, `config.py`, `model.py` | `backend/power.py`, `backend/asusd.py`, `backend/platform_sysfs.py`, `backend/ryzen.py`, `helper/ghelper-linux-helper` `[Fork]` | `ui/sections/performance.py`, `ui/fans.py` `[Fork]`, `services/mode_watch.py`, `tests/test_perf.py`, `tests/test_helper.py` |
| **GPU modes (Eco/Standard/Ultimate/Optimized), dGPU/iGPU detection & sensors** `[Fork]` | `controller.py`, `events.py` | `backend/pci.py` `[Fork]`, `backend/sensors.py` `[Fork]`, `backend/gfx.py`, `backend/gpu_switch.py`, `backend/nvgpu.py`, `backend/nvml.py` | `ui/sections/gpu.py` `[Fork]`, `ui/fans.py` `[Fork]`, `tray.py` `[Fork]`, `services/gpu_watch.py`, `tests/test_sensors.py`, `tests/test_gpu_switch.py` |
| **Niri display backend, refresh rate & Wayland gamma color temp / Eyecare** `[Fork]` | — | `desktop/niri.py` `[Fork]`, `desktop/base.py` `[Fork]`, `backend/color_visual.py` `[Fork]`, `backend/color.py`, `backend/edid.py`, `gamma-helper/` `[Fork]` | `ui/sections/screen.py`, `ui/sections/visual.py`, `services/display.py`, `tests/test_desktop.py`, `tests/test_display.py` |
| **Zephyrus Speakers (PipeWire EQ/loudness + ALSA 0dB pinning + login/resume)** `[Fork]` | — | `backend/speakers.py` `[Fork]` | `ui/speakers.py` `[Fork]`, `ui/sections/speakers.py`, `services/speakers.py` `[Fork]`, `services/registry.py` `[Fork]`, `tests/test_speakers.py` |
| **Keyboard backlight, Aura RGB, Slash lighting, AniMe Matrix** | `controller.py`, `hid.py` | `backend/aura.py`, `backend/leds.py`, `backend/slash.py`, `backend/anime.py`, `idle-helper/` | `ui/sections/keyboard.py`, `ui/extra.py`, `ui/slash.py`, `ui/matrix.py`, `services/lighting.py`, `services/matrix.py` |
| **Battery charge limit & AC/battery auto-switch** | `controller.py`, `events.py` | `backend/battery.py`, `backend/sensors.py` | `ui/sections/battery.py`, `packaging/ghelper-linux-charge.service` |
| **AppImage build, installer & fork update checker** `[Fork]` | — | `install.sh` `[Fork]`, `get.sh` `[Fork]`, `packaging/appimage/build.sh` `[Fork]`, `.github/workflows/appimage.yml` `[Fork]` | `services/update_check.py` `[Fork]`, `services/self_update.py`, `tests/test_shell.py` `[Fork]` |

---

## 4. Key Fork-Modified Files Reference

| File | Tag | What Our Fork Changed |
| :--- | :--- | :--- |
| `ghelper_linux/desktop/niri.py`, `desktop/__init__.py` | `[Fork]` | Niri compositor backend: `niri msg --json outputs`, refresh rate switching, output on/off, `color_temp_supported()`, `ghelper-gamma` lifecycle with clean pipe closing and executable check. |
| `gamma-helper/` (`ghelper-gamma.c`, `Makefile`, protocol XML) | `[Fork]` | Lightweight C Wayland `zwlr_gamma_control_manager_v1` client using `poll()` for clean `SIGTERM` shutdown, linked with `-lm`. |
| `ghelper_linux/desktop/base.py`, `backend/color_visual.py` | `[Fork]` | Added `Desktop.color_temp_supported()` (default `False`, `True` on Niri) so cool/warm color temps use gamma on Niri without hijacking GNOME/KDE Night Light when ICC is unavailable. |
| `ghelper_linux/controller.py`, `helper/ghelper-linux-helper` | `[Fork]` | Lowered AMD CPU PPT slider floors (`SPL/sPPT/fPPT/APU`) to model min (5 W) when `ryzenadj` is available; clamped values to `model_range`, surfaced `ryzen.apply()` failures in `fans_result`, and enforced `1000..250000` mW bounds in the root helper. |
| `ghelper_linux/ui/fans.py` | `[Fork]` | Added `_update_gpu_tab()` (called in `__init__`, `init_all`, `check_mode`) to hide the GPU tab in Eco mode and fall back to tab 0 live. |
| `ghelper_linux/backend/speakers.py`, `services/speakers.py`, `ui/speakers.py` | `[Fork]` | Added GA403 (2024/2025 G14) Dolby-derived EQ & loudness presets, pinned ALSA `PCM` to `0dB`, re-pinned on `Event 'change' on card #`, and added `SpeakersService` (restarts daemon on startup/resume only when enabled). |
| `ghelper_linux/backend/pci.py`, `backend/sensors.py`, `ui/sections/gpu.py`, `tray.py` | `[Fork]` | Detected AMD APU iGPUs via sysfs `uma/` (fixing Strix Point `0x038000` without `boot_vga`), flagged `GpuReading.igpu` / `Snapshot.gpu_is_igpu`, and labelled iGPU readings as `iGPU: <temp>°C` in main window & tray tooltip. |
| `.github/workflows/appimage.yml`, `packaging/appimage/build.sh`, `install.sh`, `get.sh`, `services/update_check.py` | `[Fork]` | Bundled `ghelper-gamma` in AppImage & `install.sh`; (`myfork` only) pointed release CI, `get.sh`, and updater to `Codecity001/GHelper-Linux` on `v*` tag pushes without double CI runs. |
