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
- **Ready on `fork-additions`:**
  - Niri display backend + Wayland `ghelper-gamma` helper + `Desktop.color_temp_supported()` guard
  - AMD sub-minimum CPU PPT limits via `ryzenadj` + root helper bounds validation
  - Hide GPU tab in `Fans + Power` while in Eco mode (live updates)
  - GA403 (2024/2025 G14) Dolby-derived speaker tuning, ALSA `PCM 0dB` pinning, and `SpeakersService` login/resume re-pinning
  - AMD APU iGPU detection via sysfs `uma/` + `iGPU` label in UI & tray tooltip

---

## Completed & Shipped (for Reference)
- [x] Niri display backend (`niri msg --json outputs`, refresh rate, output on/off)
- [x] Niri Wayland `ghelper-gamma` helper (`zwlr_gamma_control_manager_v1`, EDID-calibrated color temps + Eyecare, AppImage bundled, `-lm`, clean pipe closing)
- [x] Sub-minimum AMD CPU power limits via `ryzenadj` (clamped, root-helper validated, failure surfaced in UI)
- [x] Hide GPU tab in `Fans + Power` during Eco mode (live updates)
- [x] GA403 (2024/2025 G14) Dolby speaker EQ/loudness + ALSA `PCM 0dB` + login/resume re-pinning
- [x] AMD APU `uma/` iGPU detection + `iGPU: <temp>°C` label in main window & tray tooltip
- [x] Clean fork branch split (`fork-additions` upstream-clean vs `myfork` release branch without CI double-runs)
