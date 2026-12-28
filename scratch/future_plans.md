# GHelper-Linux Fork — Future Plans & Feature Roadmap

Tracked backlog of features, UX improvements, and upstream PR ideas for `Codecity001/GHelper-Linux`.
Work on upstreamable items on `fork-additions` first, then rebase `myfork` on top.

---

## Planned Features

### 1. Flicker-Free Dimming Slider (OLED Software Gamma Dimming)
- **Goal:** Match Windows G-Helper's Flicker-Free Dimming slider (`40%–100%`) so OLED users can keep hardware backlight higher (out of low-duty-cycle PWM) while dimming output smoothly via RGB gamma scaling.
- **Cross-Desktop Design:**
  - **Niri / wlroots (`ghelper-gamma`):** Multiply `(r, g, b)` temperature gains by the dimming factor (`0.40–1.00`) in `Niri.set_night_light()` / `color_visual.py`.
  - **KDE Plasma 6.4+ / GNOME (`colord`) / X11:** Multiply the `gains` tuple passed into `color.build_profile(panel, gamut, gains=...)` so the ICC `vcgt` tag composes gamut + color temperature + dimming cleanly without conflicting with PowerDevil's idle dimming.
- **Scope:** Show slider in `ui/sections/visual.py` when `color_temp_supported()` or `icc_supported()` is available (persisted in `config.json`, reset cleanly in Disabled / HDR modes).

### 2. Fan RPM / Percentage Toggle Discoverability
- **Goal:** Make the existing `fan_rpm` (`RPM` <-> `%`) toggle easier to discover and consistent.
- **Ideas:**
  - Wire `lab_gpu` in `ui/sections/gpu.py` to `win.toggle_rpm()` (matching `lab_cpu` in `ui/sections/performance.py`).
  - Add a subtle hover tooltip (`"Click to toggle RPM / %"`) and pointing-hand cursor on both fan labels.

### 3. Niri Native Color Management / Gamut & HDR Support (Blocked on Upstream Niri)
- **Context:** Niri `26.04` exposes `zwlr_gamma_control_manager_v1` (used by `ghelper-gamma`) but does not yet implement `wp_color_manager_v1` (needed for HDR toggle and 3x3 ICC gamut clamping).
- **Plan:** Once Niri ships `wp_color_manager_v1` / IPC HDR & ICC profile controls, wire `Niri.hdr_supported()`, `Niri.set_hdr()`, and `Niri.icc_supported()` / `Niri.icc_set()`.

### 4. Upstream PRs to `Bansaidnes/GHelper-Linux`
- **Merged upstream:**
  - PR #7 (`a74cf12` + review fixes `b6102a5`): Niri display backend + `ghelper-gamma`, AMD sub-min `ryzenadj` PPT limits, hide GPU tab in Eco mode, GA403 Dolby speakers + ALSA pinning, AMD APU `uma/` iGPU detection.
  - PR #8 (`0c3d9a2` + review fixes `1b1dc93`): Native 256 px `app.png` icon + XDG portal dark-theme fallback for B/W tray icon.

---

## Completed & Shipped (for Reference)
- [x] Niri display backend (`niri msg --json outputs`, refresh rate, output on/off, screen off) — **merged in PR #7**
- [x] Niri Wayland `ghelper-gamma` helper (`zwlr_gamma_control_manager_v1`, EDID-calibrated color temps + Eyecare, AppImage/AUR bundled, parent-death pipe) — **merged in PR #7**
- [x] Sub-minimum AMD CPU power limits via `ryzenadj` (clamped, root-helper validated, dedicated `power_result`) — **merged in PR #7**
- [x] Hide GPU tab in `Fans + Power` during Eco mode (cached `gfx.last_mode()` live updates) — **merged in PR #7**
- [x] GA403 (2024/2025 G14) Dolby speaker EQ/loudness + model-gated ALSA `PCM 0dB` + login/resume re-pinning — **merged in PR #7**
- [x] AMD APU `uma/` iGPU detection + `iGPU: <temp>°C` label in main window & tray tooltip — **merged in PR #7**
- [x] Native 256x256 `app.png` window/launcher icon & XDG portal dark-theme detection for B/W tray icon — **merged in PR #8**
- [x] Clean fork branch split (upstream PR branches deleted after merge; `myfork` release branch rebased onto `main`)
