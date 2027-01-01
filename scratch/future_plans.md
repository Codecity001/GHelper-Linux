# GHelper-Linux Fork — Future Plans & Feature Roadmap

Tracked backlog of features, UX improvements, and upstream PR ideas for `Codecity001/GHelper-Linux`.
Work on upstreamable items on `fork-additions` first, then rebase `myfork` on top.

---

## Planned Features

### 1. Fan RPM / Percentage Toggle Discoverability
- **Goal:** Make the existing `fan_rpm` (`RPM` <-> `%`) toggle easier to discover and consistent.
- **Ideas:**
  - Wire `lab_gpu` in `ui/sections/gpu.py` to `win.toggle_rpm()` (matching `lab_cpu` in `ui/sections/performance.py`).
  - Add a subtle hover tooltip (`"Click to toggle RPM / %"`) and pointing-hand cursor on both fan labels.

### 2. Niri Native Color Management / Gamut & HDR Support (Blocked on Upstream Niri)
- **Context:** Niri `26.04` exposes `zwlr_gamma_control_manager_v1` (used by `ghelper-gamma`) but does not yet implement `wp_color_manager_v1` (needed for HDR toggle and 3x3 ICC gamut clamping).
- **Plan:** Once Niri ships `wp_color_manager_v1` / IPC HDR & ICC profile controls, wire `Niri.hdr_supported()`, `Niri.set_hdr()`, and `Niri.icc_supported()` / `Niri.icc_set()`.

### 3. Upstream PRs to `Bansaidnes/GHelper-Linux`
- **Merged upstream:**
  - PR #7 (`a74cf12` + review fixes `b6102a5`): Niri display backend + `ghelper-gamma`, AMD sub-min `ryzenadj` PPT limits, hide GPU tab in Eco mode, GA403 Dolby speakers + ALSA pinning, AMD APU `uma/` iGPU detection.
  - PR #8 (`0c3d9a2` + review fixes `1b1dc93`): Native 256 px `app.png` icon + XDG portal dark-theme fallback for B/W tray icon.

---

## Completed & Shipped (for Reference)
- [x] Flicker-Free Dimming slider (`40%–100%` OLED software gamma dimming via `ghelper-gamma` on Niri and ICC `vcgt` on KDE/GNOME/X11, persisted as `dimming`) — **implemented on `fork-additions`**
- [x] Niri display backend (`niri msg --json outputs`, refresh rate, output on/off, screen off) — **merged in PR #7**
- [x] Niri Wayland `ghelper-gamma` helper (`zwlr_gamma_control_manager_v1`, EDID-calibrated color temps + Eyecare, AppImage/AUR bundled, parent-death pipe) — **merged in PR #7**
- [x] Sub-minimum AMD CPU power limits via `ryzenadj` (clamped, root-helper validated, dedicated `power_result`) — **merged in PR #7**
- [x] Hide GPU tab in `Fans + Power` during Eco mode (cached `gfx.last_mode()` live updates) — **merged in PR #7**
- [x] GA403 (2024/2025 G14) Dolby speaker EQ/loudness + model-gated ALSA `PCM 0dB` + login/resume re-pinning — **merged in PR #7**
- [x] AMD APU `uma/` iGPU detection + `iGPU: <temp>°C` label in main window & tray tooltip — **merged in PR #7**
- [x] Native 256x256 `app.png` window/launcher icon & XDG portal dark-theme detection for B/W tray icon — **merged in PR #8**
- [x] Clean fork branch split (upstream PR branches deleted after merge; `myfork` release branch rebased onto `main`)
