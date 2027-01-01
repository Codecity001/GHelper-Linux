# GHelper-Linux Fork — AI Agent Codebase Map

> **Read this file first** in new chats instead of scanning or grepping the whole repository.
> For workspace rules, branch policy, and maintenance checklists, see [`scratch/agents.md`](agents.md).
> For planned features and backlog items, see [`scratch/future_plans.md`](future_plans.md).

## Quick Project Facts
- **Repo / Fork**: `Codecity001/GHelper-Linux` (fork of `Bansaidnes/GHelper-Linux`, Linux port of `seerge/g-helper`)
- **Branches**:
  - `main` — mirrors upstream `Bansaidnes/GHelper-Linux` (PR #7 and PR #8 are now merged upstream as of `0.6.4`)
  - Feature/fix branches (e.g. `fork-additions`) — upstream-PR-ready commits only (no fork URLs, no `scratch/`); deleted once merged upstream
  - `myfork` — personal release branch (`main` + fork CI/updater URLs + `scratch/` + fork version bump)
- **Stack**: Python 3.13/3.14, PySide6 (Qt 6 widgets), `dbus-python`, `numpy`, `evdev`, C Wayland helpers (`idle-helper/`, `gamma-helper/`), privileged Python root helper (`helper/ghelper-linux-helper` via `pkexec` + Polkit), AppImage packaging (`packaging/appimage/`)
- **Test Hardware**: 2025 ASUS ROG Zephyrus G14 (`GA403WR`, Ryzen AI 9 HX 370 / Radeon 890M, RTX 5070 Ti Laptop GPU, Samsung `ATNA40CU05-0` 2880x1800 60/120 Hz OLED) on CachyOS + Niri + `cardwired`
- **Legend**: `[Fork]` = fork-only on `myfork` (CI/updater/scratch). Previously `[Fork]` features from PR #7 & PR #8 are now upstream in `main`.

---

## 1. Architecture & Runtime Flow
- **Entry & Modes**: `ghelper_linux/__main__.py` parses CLI flags (`--tray`, `--show`, `--key`, `--status`, `--speakers-daemon`, `--simulate`, etc.) and launches either the Qt tray app (`app.py`), IPC client (`ipc.py`), CLI ops (`cli_ops.py`), or standalone daemons.
- **Controller & Config**: `controller.py` is the central hub coordinating performance modes, fan curves, CPU/GPU power limits (`asus-armoury` + `ryzenadj`), undervolting, battery charge limits, GPU modes (`cardwire` / `asus-armoury`), and hardware quirks (`model.py`). Settings persist to `~/.config/ghelper-linux/config.json` via `config.py`.
- **Events & Sensors**: `events.py` polls `backend/sensors.py` (CPU/GPU/iGPU temps, fan RPMs, AC/battery watts, sleep-gap resume detection) and emits Qt signals (`tick`, `power_changed`, `resumed`, `lid_changed`) to the UI and background `services/`.
- **Desktop Abstraction**: `desktop/__init__.py` auto-detects KDE, GNOME, Niri, wlroots (Hyprland/Sway), or X11. Backends implement refresh rate, output toggling, HDR, ICC profiles, Night Light / color temp (`color_visual.py`), global shortcuts, idle watching (`idle-helper`), and OSD notifications.
- **Root Boundary**: Privileged sysfs writes, `ryzenadj`, NVIDIA NVML offsets/clocks, `cardwire` setup, and XG Mobile switches are strictly allowlisted and range-validated inside `helper/ghelper-linux-helper` (installed at `/usr/local/libexec/ghelper-linux-helper`).
- **UI**: `ui/settings.py` hosts the main window assembled from modular `ui/sections/*` cards, plus secondary windows (`ui/fans.py`, `ui/extra.py`, `ui/speakers.py`, `ui/peripherals.py`, `ui/matrix.py`, `ui/slash.py`, `ui/updates.py`) and `tray.py`.

---

## 2. Clean Directory Tree

```text
GHelper-Linux/
├── .github/workflows/           # CI: appimage.yml [Fork], tests, lint
├── gamma-helper/                # C Wayland zwlr_gamma_control_manager_v1 helper for Niri color temp/Eyecare
├── idle-helper/                 # C Wayland ext-idle-notify-v1 helper for keyboard backlight idle timeout
├── helper/                      # Privileged pkexec root helper (ghelper-linux-helper) + Polkit policy
├── packaging/                   # udev rules, systemd units, .desktop, KDE scripts, AUR, AppImage build, release-install.md [Fork]
│   └── appimage/                # build.sh, trim_qt.py
├── docs/                        # NOT-PORTED.md, user/reference site docs
├── ghelper_linux/
│   ├── __main__.py, app.py, controller.py, config.py, events.py, model.py, sysfs.py
│   ├── actions.py, cli_ops.py, ipc.py, status.py, tray.py, osd.py, shortcuts.py, hotkeys.py
│   ├── autostart.py, audio.py, hid.py, idle.py, logind.py, applog.py, errors.py, simulate.py
│   ├── backend/                 # Hardware & system backends (power, sensors, pci, gfx, speakers, color, aura, etc.)
│   │   └── peripherals/         # ASUS ROG mouse/headset HID protocol drivers
│   ├── desktop/                 # Compositor/DE backends: base, kde, gnome, niri, wlroots, x11, portal
│   ├── services/                # Background Qt services (display, games, gpu_watch, mode_watch, speakers, update_check [Fork], etc.)
│   ├── overlay/                 # On-screen performance HUD / MangoHud integration
│   ├── kwin/                    # KWin window placement script
│   └── ui/                      # Main window, secondary windows, theme, icons, and sections/
│       └── sections/            # Modular main-window cards (performance, gpu, screen, visual, keyboard, etc.)
├── tests/                       # pytest suite + sysfs/CLI fixtures (tests/fixtures/sysfs/*)
├── install.sh, get.sh [Fork], pyproject.toml
└── scratch/                     # [Fork] Agent docs (codebase.md, agents.md, future_plans.md) — myfork only
```

---

## 3. Feature-to-Files Quick Lookup Index

| Feature / Domain | Core / Controller | Backend / Desktop / Helper | UI / Services / Tests |
| :--- | :--- | :--- | :--- |
| **Performance modes, fan curves, CPU power limits & sub-min `ryzenadj`** | `controller.py`, `config.py`, `model.py` | `backend/power.py`, `backend/asusd.py`, `backend/platform_sysfs.py`, `backend/ryzen.py`, `helper/ghelper-linux-helper` | `ui/sections/performance.py`, `ui/fans.py`, `services/mode_watch.py`, `tests/test_perf.py`, `tests/test_helper.py` |
| **GPU modes (Eco/Standard/Ultimate/Optimized), dGPU/iGPU detection & sensors** | `controller.py`, `events.py` | `backend/pci.py`, `backend/sensors.py`, `backend/gfx.py`, `backend/gpu_switch.py`, `backend/nvgpu.py`, `backend/nvml.py` | `ui/sections/gpu.py`, `ui/fans.py`, `tray.py`, `services/gpu_watch.py`, `tests/test_sensors.py`, `tests/test_gpu_switch.py` |
| **Niri display backend, refresh rate & Wayland gamma color temp / Eyecare** | — | `desktop/niri.py`, `desktop/base.py`, `backend/color_visual.py`, `backend/color.py`, `backend/edid.py`, `gamma-helper/` | `ui/sections/screen.py`, `ui/sections/visual.py`, `services/display.py`, `tests/test_desktop.py`, `tests/test_display.py` |
| **Zephyrus Speakers (PipeWire EQ/loudness + ALSA 0dB pinning + login/resume)** | — | `backend/speakers.py` | `ui/speakers.py`, `ui/sections/speakers.py`, `services/speakers.py`, `services/registry.py`, `tests/test_speakers.py` |
| **Keyboard backlight, Aura RGB, Slash lighting, AniMe Matrix** | `controller.py`, `hid.py` | `backend/aura.py`, `backend/leds.py`, `backend/slash.py`, `backend/anime.py`, `idle-helper/` | `ui/sections/keyboard.py`, `ui/extra.py`, `ui/slash.py`, `ui/matrix.py`, `services/lighting.py`, `services/matrix.py` |
| **Battery charge limit & AC/battery auto-switch** | `controller.py`, `events.py` | `backend/battery.py`, `backend/sensors.py` | `ui/sections/battery.py`, `packaging/ghelper-linux-charge.service` |
| **AppImage build, installer & fork update checker** `[Fork]` | — | `install.sh`, `get.sh` `[Fork]`, `packaging/appimage/build.sh`, `packaging/release-install.md` `[Fork]`, `.github/workflows/appimage.yml` `[Fork]` | `services/update_check.py` `[Fork]`, `services/self_update.py`, `tests/test_shell.py` `[Fork]` |

---

## 4. Key Fork-Only Files (`myfork`)

| File | Tag | What Our Fork Changes (`fork-additions` & `myfork`) |
| :--- | :--- | :--- |
| `ghelper_linux/backend/color.py`, `ghelper_linux/backend/color_visual.py`, `ghelper_linux/desktop/base.py`, `ghelper_linux/desktop/niri.py`, `ghelper_linux/ui/sections/visual.py`, `tests/test_display.py`, `tests/test_desktop.py` | `[Fork]` (`fork-additions`) | Flicker-Free Dimming slider (`40%–100%`, persisted as `config.json["dimming"]`) in `VisualSection`: scales RGB gamma gains via `Desktop.set_gamma()` (`ghelper-gamma` on Niri) or ICC `vcgt` (`color.scale_gains()` on KDE Plasma 6.4+ / GNOME / X11), disabled in Disabled / HDR modes and restored on startup/resume. |
| `ghelper_linux/backend/gpu_switch.py`, `packaging/ghelper-linux-dgpu-on.service`, `tests/test_gpu_switch.py`, `tests/test_xgm_helper.py` | `[Fork]` (`fork-additions`) | Restores saved `config.json["gpu_mode"]` (`eco`/`standard`) at startup after a 2 s settle delay (`RESTORE_DELAY_S`) when `gpu_auto` is off and the live mode differs (e.g. after Windows Eco → shutdown → Linux or `cardwired` falling back to Hybrid), and adds `RemainAfterExit=yes` to `ghelper-linux-dgpu-on.service` to prevent `start-limit-hit`. |
| `.github/workflows/appimage.yml`, `get.sh`, `packaging/release-install.md`, `ghelper_linux/services/update_check.py`, `tests/test_shell.py` | `[Fork]` | Triggers AppImage release CI on `v*` tag pushes (fetches annotated tag body into release notes) and points `get.sh`, release notes, and the in-app updater to `Codecity001/GHelper-Linux`. |
| `scratch/codebase.md`, `scratch/agents.md`, `scratch/future_plans.md` | `[Fork]` | Agent codebase map, workspace guardrails, PR review lessons, and feature roadmap. **Always mirrored** to `/mnt/G14_linux/G14_cachy/ghelper-linux/scratch/` whenever updated. |

*(All previous fork features — Niri display backend + `ghelper-gamma`, sub-minimum AMD `ryzenadj` PPT limits, hiding GPU tab in Eco mode, GA403 Dolby speakers + ALSA pinning, AMD APU `uma/` iGPU detection, native 256 px `app.png` icon, and XDG portal dark-theme detection — have been merged upstream in PR #7 and PR #8.)*

---

## 5. Upstream Maintainer Review Lessons & Pitfalls to Avoid

> **Read before writing any new fix or feature.** These are concrete bugs and design issues caught by upstream (`Bansaidnes`) after merging PR #7 (`b6102a5`) and PR #8 (`1b1dc93`). Do not repeat them.

### D-Bus & GUI Thread Safety (PR #8 → `1b1dc93`)
- **Never use `dbus.SessionBus().get_object()` on the GUI thread for optional services (like XDG portals).** A proxy object can block up to **25 s** waiting for a service that fails to start, ignoring the method call's `timeout=0.5`. Call `dbus.SessionBus().call_blocking(service, path, iface, method, sig, args, timeout=0.5)` directly on the bus instead.
- **Never initialize monotonic caches with `last_ts = 0.0` and check `now - last_ts < ttl`.** Right after boot, `time.monotonic()` is `< 30 s`, so the cache falsely reports "fresh" and skips the first lookup. Store a `next` deadline (`next = 0.0`, check `time.monotonic() < next`, then set `next = time.monotonic() + wait`) instead.
- **Preserve last-known state and back off on transient D-Bus failures.** On exception, keep the last known value (don't clobber it with `None`), log at `debug`, and exponentially back off (`wait = min(wait * 2, MAX)`, resetting to base interval on success).

### Daemon & Timer Polling Discipline (PR #7 → `b6102a5`)
- **Never query `gfx.mode()` / `cardwired` from periodic UI timers.** `cardwired` logs every query; calling `ctl.gpu_off()` inside a 1 s timer (`FansWindow.check_mode()`) spams system logs. Use cached `gfx.last_mode()` in timers and only update UI widgets when the state actually changes.

### Hardware & Firmware Edge Cases (PR #7 → `b6102a5`)
- **When overriding firmware minimums via `ryzenadj`, handle returning *back* to `fw.min` and clamping to `fw.max`.** Below `fw.min`, the sysfs attribute stays at `fw.min`; raising the slider back to exactly `fw.min` causes `set_limit()` to skip the sysfs write, leaving the CPU stuck at `ryzenadj`'s lower limit. Track `_ryzen_low` and also send `ryzen.apply()` when `below or at_min or self._ryzen_low`. Clamp `hi = min(hi, fw.max)` when `fw.max > 0` (limits can be lower on battery than on AC).
- **Keep error channels separate and self-clearing.** Don't overload `ctl.fans_result` with power-limit errors — use dedicated `ctl.power_result` (cleared at the start of `auto_power()` and combined with `fans_result` in `FansWindow.after_apply()`).
- **Gate model/codec-specific hardware tweaks behind explicit allowlists.** Don't run `amixer sset PCM 0dB` unconditionally for all speaker models; scope it to `PCM_PIN = ("GA403",)` passed via `model_name` so other laptops (e.g. `GU605`, `GA605`) are unaffected.

### Subprocess & C Helper Lifecycle (PR #7 → `b6102a5`)
- **Tie long-lived helper processes to parent lifetime via a `stdin` pipe.** Pass `stdin=subprocess.PIPE` (never written to) and have the C helper (`ghelper-gamma.c`) `poll()` `STDIN_FILENO` when `S_ISFIFO` for `POLLHUP`/`POLLERR` so it exits immediately if the parent dies/crashes instead of leaking and holding Wayland protocol objects.
- **Never read `proc.stderr` before the child has exited.** Reading stderr on a silent/hung helper blocks until EOF. Terminate/kill and `wait()` on the child first, then read `stderr`, then close all pipes (`stdin`, `stdout`, `stderr`).

### Cross-Cutting Completeness (PR #7 → `b6102a5`)
- **Check every compositor dispatch site and every packaging target.** When adding a desktop backend, also wire `backend/toggles.py` (e.g. `screen_off()` → `niri msg action power-off-monitors`). When adding a compiled helper binary (`gamma-helper`), wire *all* build/install paths: `install.sh`, `packaging/appimage/build.sh`, and `packaging/aur/PKGBUILD`.

---

## 6. Local AppImage Update, Launch & Verification

- **Install / Update from a Fork Release** (no `sudo` needed; replaces `~/Applications/GHelper-Linux-x86_64.AppImage` atomically after SHA-256 verification):
  ```bash
  tmp=$(mktemp -d) && trap 'rm -rf "$tmp"' EXIT
  base="https://github.com/Codecity001/GHelper-Linux/releases/download/<tag>"
  curl -fL -o "$tmp/GHelper-Linux-x86_64.AppImage" "$base/GHelper-Linux-x86_64.AppImage"
  curl -fL -o "$tmp/GHelper-Linux-x86_64.AppImage.sha256" "$base/GHelper-Linux-x86_64.AppImage.sha256"
  (cd "$tmp" && sha256sum -c GHelper-Linux-x86_64.AppImage.sha256)
  chmod +x "$tmp/GHelper-Linux-x86_64.AppImage"
  mv -f "$tmp/GHelper-Linux-x86_64.AppImage" "$HOME/Applications/GHelper-Linux-x86_64.AppImage"
  ```
  *(If `helper/ghelper-linux-helper` or systemd units changed, remind the user to click **Update system files** in the UI or run `sudo /home/g14/.local/bin/ghelper-linux --install-system`.)*
- **Restart & Launch (ALWAYS use `--tray --show` via `systemd-run --user`):**
  - Never use `nohup ... &` from a command shell — the child exits when the shell closes.
  - Never kill `ghelper-linux-speakers.service` (`--speakers-daemon`).
  ```bash
  pids=$(pgrep -f "[m] ghelper_linux --tray" || true)
  [ -n "$pids" ] && kill $pids && sleep 1
  systemd-run --user --collect --description="G-Helper Linux" /home/g14/.local/bin/ghelper-linux --tray --show
  ```
- **Verify Running:** Always confirm in a **separate** command after launch that the process stayed alive under `systemd --user` and reports the expected version:
  ```bash
  ps -ef | grep -E "[g]helper_linux"
  /home/g14/.local/bin/ghelper-linux --version
  ```
