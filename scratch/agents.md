---
description: Authoritative GHelper-Linux fork workspace rules, branch policy, codebase map pointer, and verification guardrails.
---

# Agent Instructions — GHelper-Linux Fork Workspace Rules

## 1. Purpose & Scope
This document defines the workflow and guardrails for `Codecity001/GHelper-Linux`:
- **`scratch/codebase.md`** — **Read this first** in new chats for the directory tree, architecture, feature-to-files index, and `[Fork]` file reference instead of scanning the entire repo.
- **`scratch/future_plans.md`** — Tracked roadmap of planned features, UX improvements, and upstream PR notes.

All agents working in this repository **MUST** keep `scratch/codebase.md` updated whenever tracked files are added, renamed, deleted, or gain new `[Fork]` behavior, and update `scratch/future_plans.md` when roadmap items are completed or reprioritized.

---

## 2. Branch Policy (Strict Separation)
- **`main`**: Clean mirror of upstream `Bansaidnes/GHelper-Linux`. Never commit fork work directly to `main`.
- **`fork-additions`**: Upstream-PR-ready features and bugfixes only.
  - Must stay **100% free** of fork-specific URLs (`Codecity001/GHelper-Linux`) and free of `scratch/`.
  - Every commit must be cross-model and cross-desktop safe (Intel + AMD + all-AMD + iGPU-only handhelds; KDE, GNOME, Niri, Hyprland, Sway, X11).
  - Write only necessary, minimal code — no bloat or speculative abstractions.
- **`myfork`**: Personal daily-driver & release branch (`fork-additions` + fork CI/updater commit + `scratch/`).
  - Always implement upstreamable features/fixes on `fork-additions` first, then rebase `myfork` onto `fork-additions`.
  - Keep fork-only commits (`ci(release): ...` and `scratch/` docs) cleanly at the tip of `myfork`.
- **Commit Signoff**: Always sign off commits with `git commit -s` (`Codecity001 <sanganiharish263@gmail.com>`). Apply and test **one atomic change per commit**.

---

## 3. Pre-Implementation Checklist
Before editing any file:
1. Check `scratch/codebase.md` and inspect the target module(s) + matching `tests/test_*.py`.
2. Verify cross-model and cross-desktop impact:
   - Does it affect Intel laptops (`GU605CW`), all-AMD laptops (`GA402R`, `G513QY`), or iGPU-only handhelds (`ally_rc71l`, `ally_xbox`)?
   - Does it affect GNOME (with/without `colord`), KDE (Plasma < 6.4 and >= 6.4), Hyprland/Sway, or X11?
   - Does it leave `panel_overdrive` untouched on OLED (user preference)?
3. Never edit `~/.config/ghelper-linux/config.json` while `ghelper-linux --tray` is running (the GUI overwrites it from in-memory state on exit/save).

---

## 4. Verification & Runtime Guardrails
- **Run targeted `pytest` suites** after every change (use `QT_QPA_PLATFORM=offscreen` for Qt widget tests):
  ```bash
  QT_QPA_PLATFORM=offscreen pytest tests/test_desktop.py tests/test_perf.py tests/test_helper.py tests/test_speakers.py tests/test_sensors.py tests/test_shell.py
  ```
  *(Note: `tests/test_display.py::test_panels_gu605cw_kde` has a known pre-existing Python 3.14 interpreter-shutdown race unrelated to fork changes.)*
- **C Wayland helpers**: Whenever `gamma-helper/` or `idle-helper/` changes, verify a clean build:
  ```bash
  make -C gamma-helper clean && make -C gamma-helper
  ```
- **Restarting G-Helper live**: Never kill `ghelper-linux-speakers.service` (`--speakers-daemon`), never match your own shell with `pgrep`/`pkill`, and **always** launch with `--tray --show` via `systemd-run --user` (not `nohup ... &`, which dies when the command shell exits), then verify in a separate command with `ps -ef | grep -E "[g]helper_linux"`:
  ```bash
  pids=$(pgrep -f "[m] ghelper_linux --tray" || true)
  [ -n "$pids" ] && kill $pids && sleep 1
  systemd-run --user --collect --description="G-Helper Linux" /home/g14/.local/bin/ghelper-linux --tray --show
  ```
- **Root helper updates**: If `helper/ghelper-linux-helper` changes, remind the user to install it to `/usr/local/libexec/ghelper-linux-helper` (never run blocking `sudo` commands directly).
- **Hardware / Drive Safety**: Never write to or modify anything on `/run/media/g14/Disk` (internal Windows NVMe — strictly read-only reference).

---

## 5. Post-Implementation Checklist
After committing a feature or fix on `fork-additions` and rebasing `myfork`:
1. Confirm `git status` is clean and `git log --oneline --decorate main..myfork` shows the expected clean linear stack.
2. Update `scratch/codebase.md` (Section 3 & Section 4 `[Fork]` table) if files or fork capabilities changed.
3. Update `scratch/future_plans.md` if a planned item was completed or refined.
4. **Always mirror `scratch/` to `G14_cachy`**: Whenever any file in `scratch/` changes, copy it to `/mnt/G14_linux/G14_cachy/ghelper-linux/scratch/` (e.g. `mkdir -p /mnt/G14_linux/G14_cachy/ghelper-linux/scratch && cp -a scratch/. /mnt/G14_linux/G14_cachy/ghelper-linux/scratch/`) and commit/push `G14_cachy` too so a backup copy always lives alongside the system configs.
