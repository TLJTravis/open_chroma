# Changelog

All notable changes to OpenChroma will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

---

## [1.3.3] - 2026-12-28

### Added
- **Graceful Process Signal Handling (`SIGINT`/`SIGTERM`):** Added `signal` handlers and a 250 ms `QTimer` keep-alive in the application entrypoint (`openchroma`) so `Ctrl+C`, `kill`, and system shutdowns cleanly trigger `ex.close()` / `closeEvent` before exiting.

### Changed
- **Roadmap Cleanup (`ROADMAP.md`):** Separated forward-looking plans from release history, adding upcoming items for 4-button side-panel mouse support and monitor-edge pixel-reactive Govee LAN lighting.

### Fixed
- **Keyboard Editor Hex Input Crash (`KeyboardEditorDialog.apply_hex_color`):** Added the missing `apply_hex_color()` method (and kept `hex_input` synced in `on_color_picked()`) to resolve the `AttributeError` preventing the full keyboard lighting editor from opening.

---

## [1.3.2] - 2026-12-24

### Added
- **Original Custom Mouse SVG Assets (`mmomouse.svg`, `gamingmouse.svg`):** Added custom top-down mouse silhouettes based on the Razer Naga design—with a 4-button side keypad column for MMO mice and a clean side-profile variant for standard gaming mice—stored in `assets/` and deployed to `/usr/share/openchroma/assets/`.
- **Dynamic SVG Tinting & Glow (`_paint_mouse`):** Replaced the procedural mouse preview with `QSvgRenderer` rendering that dynamically tints the scroll wheel (`#00ff01`), palm logo (`#00ff02`), and side keypad (`#00ff03`) from the active preset or custom zone buffer, paired with a soft radial glow behind the palm emblem.
- **Auto-Scaling Keyboard Preview (`_paint_keyboard`):** Updated the keyboard preview canvas to read detected matrix dimensions (`_get_keyboard_matrix_dims()`) and proportionally scale the chassis silhouette for full-size (≥20 cols), TKL/75% (16–19 cols), and compact/60% (<16 cols) layouts, with a subtle ambient underglow.

### Changed
- **Govee Bulb Preview Polish (`_paint_govee`):** Centered a soft radial glow (`QRadialGradient`) over the Govee bulb dome with dynamic tinting from the active room color.

### Fixed
- **Missing PyQt6 Gradient Imports:** Added `QPointF` to `PyQt6.QtCore` and `QRadialGradient` to `PyQt6.QtGui` imports in `openchroma` to resolve the blank Govee bulbs preview frame.
---

## [1.3.1] - 2026-12-22

### Fixed
- **Cross-Device Matrix Leakage (`_build_current_lighting_payload`):** Fixed a logic error where `active_paint_widget.color_buffer` was read before verifying `paint_widget.target == self.current_target`, preventing keyboard matrix keymaps (e.g., `Esc`, `F1`–`F4`) from being written into the `"mousepad"` entry of `lighting_environments.json` when saving profiles from another device tab.
- **Version Bump & System Sync:** Updated `__version__` and header metadata to `1.3.1` across both local source and `/usr/share/openchroma/`.
---

## [1.2.9] - 2026-12-17

### Added
- **Lighting Editor:** Added a standalone **Save** button beside **+ Save As** in `LightingEditorDialog` so presets can be saved incrementally without closing the editor window.

### Fixed
- **Mouse Zone Persistence:** Added `cached_mouse_buffer` synchronization across `MouseZoneWidget.flush_frame()`, `_build_current_lighting_payload()`, and `_apply_lighting_environment()` so custom 3-zone mouse colors persist across tab switches, preset changes, and restarts without reintroducing frame stutters.
- **Startup & Fallback Mouse Color:** Fixed `paint_mouse_zones()` fallbacks in `_hw_rgb_worker()` and `apply_startup_lighting_buffers()` (plus the `UnboundLocalError` for `saved_mouse_col`) to preserve the saved static mouse color instead of resetting to default green.
- **Keyboard Custom Editor Dark-Out:** Updated `RazerGenieKeyboardWidget` to read the active preset matrix from `lighting_mgr` instead of the legacy `profiles` dictionary, preventing the keyboard from going dark when switching to the Zone Paint Canvas screen.
- **Profile Creation:** Fixed `create_profile()` schema keys (`bindings`, `dpi`, `aliases`, `lighting_profile`) and `lighting_mgr.save()` / `change_profile(0)` calls.
---

## [1.3.0] - 2026-12-21

### Fixed
- **Safe HID Driver Rebinding (`ensure_device_drivers`):** Added a `/sys/bus/hid/drivers/{driver_type}` check before unbinding Razer devices from `hid-generic`/`hid` so mice and keyboards are never left unresponsive if OpenRazer kernel drivers (`razermouse`, `razerkbd`, `razeraccessory`) aren't loaded. Batched all needed rebinds into a single `pkexec` prompt instead of prompting once per HID interface.
- **OpenRGB Connection Diagnostics (`razer_backend.py`):** Upgraded OpenRGB connection failure logging from `DEBUG` to `WARNING` and logged explicit client/device states in `set_mouse_zones()` so missing `openrgb-python` installs or connection issues surface immediately instead of failing silently.
---

## [1.2.7] - 2026-12-16
### Fixed
- Replaced `f21`–`f23` in `HwdbRemapper.CHORD_TRIGGER_NAMES` with non-conflicting keys (`katakana`, `hiragana`, `henkan`) so mouse side buttons 10 and 11 no longer trigger Linux desktop touchpad toggle shortcuts.
---

## [1.2.6] - 2026-12-16

### Added
- **Hold Lighting Toggle:** Added a profile-switching lock that preserves the active lighting preset across automatic window transitions.
- **Instant Default Reversion:** Automatically reverts to `Default Profile` immediately when a matched application window loses focus.

### Changed
- **Zero-Stutter Profile Switching:** Kept `FastChordEngine`'s virtual `uinput` device persistent in memory and pinned Naga keypad hardware triggers to static `F13`–`F24` codes, eliminating `udevadm` device re-enumeration freezes during Alt-Tab transitions.
- **Background Hardware RGB Flushes:** Moved USB/OpenRazer matrix and zone writes off the Qt main thread and tuned the window watcher interval to 500 ms.

### Fixed
- **Keyboard Custom Preview:** Fixed coordinate mapping in `_paint_keyboard` so custom per-key lighting previews render accurately.
---

## [1.2.5] - Govee LAN Ambient Lighting & Hybrid Multi-Key Chord Remapping - 2026-12-14

### Added
- **Govee LAN Ambient Lighting Integration (`GoveeLANController` & `GoveeRoomWidget`):** Added a **Govee Room** subtab under **Lighting** for local UDP multicast discovery (`239.255.255.250:4001`) and direct LAN control (`UDP :4003`) of Govee smart bulbs and light strips with LAN Control enabled—requiring no cloud API keys or internet access.
- **Per-Device Enable Toggles & Right-Click Custom Renaming:** Added individual device enable/disable checkboxes and a right-click **Rename** context menu on discovered Govee device cards, automatically persisting custom nicknames and enabled states to `~/.config/naga_profiles.json`.
- **Active Razer Profile Color Mirroring:** Added a persistent **Mirror Active Razer Profile Color** toggle that syncs Govee room lighting with live spectrum/hex picks and profile switches, prioritizing dominant custom keyboard matrix colors (`Counter` most-common RGB) before falling back to preset device colors or mouse zone buffers.
- **Room Brightness & Power Controls:** Added a **Room Brightness** slider (`1–100%`, persisted via **SAVE & APPLY**) alongside **All On** and **All Off** room power controls.
- **Hybrid Multi-Key Chord Remapping (`FastChordEngine` + `HwdbRemapper`):** Extended Naga button remapping so single-key binds execute at 0 ms in kernel `udev` `hwdb` while multi-key chords (such as `Ctrl+6` or `Shift+7`) and `Top_M` wheel-click actions translate on-demand via passive `evdev` -> `/dev/uinput` with a live **Hardware / Hybrid Mode** status badge.

### Fixed
- **Active Window Process & Steam App ID Inspection:** Added `/proc/<pid>/cmdline` and `/proc/<pid>/environ` (`SteamAppId` / `SteamGameId`) inspection to `handle_auto_window_switch()` for more reliable Wine/Proton and Steam game profile detection and alias learning.
---

## [1.2.2] Dynamic Multi-Model Razer Naga PID Detection - 2026-12-11

### Added
- **Dynamic Multi-Model Razer Naga PID Detection (`HwdbRemapper`):** Replaced the hardcoded Naga Trinity USB PID (`0x0067`) with dynamic hardware resolution (`_resolve_naga_pids()`) across `/sys/bus/hid/devices` and `RazerBackend`, supporting USB (`b0003`) and Bluetooth (`b0005`) `udev` `hwdb` side-button remapping for the **Naga Trinity** (`0067`), **Naga V2 HyperSpeed** (`00b4` / `00b5`), **Naga V2 Pro** (`00a7` / `00a8`), **Naga Pro** (`008f` / `0090`), **Naga X** (`0096`), **Naga Left-Handed** (`008d`), and **Naga Hex V2** (`0050`), with automatic `hwdb` cache invalidation during live hardware rescans.
---

## What's Changed in v1.2.1

### Hardware Discovery & Hot-Plug Support
- **Dynamic Matrix & LED Sizing:** OpenChroma now queries real hardware matrix dimensions (`rows x cols`) and mousemat LED counts directly from `RazerBackend`, adapting lighting animations and custom frames to the connected Razer keyboard or mousemat.
- **Live Hardware Rescan:** Added a **Rescan** button to the top status bar to re-enumerate connected Razer keyboards, mice, and mousemats on the fly without restarting the application.

### Lighting Fixes
- **Single-Color Keyboard Breathe:** Fixed an issue where single-color **Breathe** mode left the keyboard dark if the active profile did not have a custom per-key layout saved; it now pulses the selected primary color across the full keyboard matrix.
---

## [1.2.0] - MouseMat Detection, Chase Controls & Profile Backup Rotation - 2026-12-04

### Added
* **Clockwise & Anticlockwise Chase Direction Controls:** Added directional toggle buttons to the Mouse Pad Chase lighting module (defaulting to anticlockwise) with per-profile direction persistence and step-sign inversion in `_step_mousepad_animation()`.
* **Top Bar MouseMat Hardware Detection & Icon:** Added a **MouseMat** status indicator and thumbnail (`mousemat_icon_lbl` / `mousemat_lbl`) to the top hardware bar in `initUI()` and `update_detected_hardware_labels()` using `self.razer.name("mousemat")`.
* **Custom Klingon-Emblem Firefly V2 MouseMat Asset (`assets/mousemat_default.png`):** Added a custom default icon styled after the Razer Firefly V2 with a neon green perimeter and Klingon Empire trefoil emblem.
* **3-Slot Profile Backup Rotation & Auto-Recovery (`~/.config/naga_profiles.json.bak.1`–`.bak.3`):** Added `_is_valid_profile_json()` and `_rotate_profile_backups()` to validate existing profile JSON prior to rotation and maintain up to three rolling backups during `save_to_disk()` and `save_profiles_to_disk_silent()`.
* **Automatic Corrupt Profile Fallback:** Updated `load_profiles()` to fall back cleanly across `.bak.1`, `.bak.2`, and `.bak.3` if the primary `naga_profiles.json` file is missing or corrupted, automatically restoring the primary file when recovered.

### Changed
* **Stepped Chaser Count Slider:** Replaced free/odd chaser count behavior on `mp_chasers_slider` with a stepped slider mapped to `CHASER_COUNTS = (1, 2, 4, 6, 8)` (slider indices `0..4`, defaulting to `2`), paired with `_normalize_chaser_count()` to snap legacy values.
* **Conditional Chase Color Box Visibility:** Tied `secondary_color_preview` visibility in Chase mode to `chasers > 1` (hiding Chaser Color 2 when `chasers == 1` and resetting `active_slot` to `1`), alternating `c1` and `c2` evenly across the 19 LEDs when multiple chasers are active.

### Fixed
* **PyInstaller Bundled Asset Resolution (`get_asset_path()`):** Added `sys._MEIPASS` lookup ahead of local and `/usr/share/openchroma/assets` paths so standalone GitHub-built binaries resolve bundled `assets/` files without manual copying.
* **OpenRazer-First MousePad Static Color Control:** Updated `razer_backend.py` to prioritize OpenRazer driver writes for static mousepad colors while reserving OpenRGB SDK for multi-zone mouse lighting.
---

## [1.1.7] - Atomic Profile Serialization & State Merge Hotfix - 2026-12-01

### Fixed
- **Atomic `QColor` JSON Serialization:** Updated `save_to_disk()` to convert `QColor` instances inside `color_buffer` to hex strings and write via a temporary file (`os.replace`) before updating `~/.config/naga_profiles.json`, preventing mid-write `TypeError` truncation.
- **Safe Profile Lighting State Merge:** Updated `change_profile()` to merge saved `lighting_states` per device target (`mouse`, `keyboard`, `mousepad`) rather than overwriting `self.device_states`, preventing `KeyError` crashes when loading partial profile states.
---

## [1.1.6] - Save Workflow & JSON Profile Cleanup - 2026-12-01

### Fixed
- **Decoupled Pre-Login `pkexec` Prompt from Standard Saves:** Removed `sync_boot_lighting_system()` from `save_to_disk()` so clicking **SAVE & APPLY** on regular lighting, DPI, or button profiles no longer prompts for a superuser password unless pre-login lighting controls are modified directly.
- **Profile Lighting State Persistence:** Fixed `save_to_disk()` so `lighting_states` always updates on save even when a profile already contains saved `matrix` data.

### Changed
- **Dynamic JSON-Driven Game Profiles & Aliases:** Removed hardcoded game blueprints and alias overwrites from `load_profiles()` and `save_to_disk()`, allowing `~/.config/naga_profiles.json` to act as the single source of truth for custom profiles and learned window aliases.
---

## [1.1.5] - Razer Firefly V2 Mouse Pad Module & Animations - 2026-12-01

### Added
- **Razer Firefly V2 Mouse Pad Support:** Added a dedicated **Mouse Pad** subtab under Lighting with full 19-LED matrix rendering, per-profile state persistence, and preview/configuration fallback mode when hardware is disconnected.
- **Custom Mouse Pad Animations:** Implemented **Chase**, **Bounce** (dual-color clockwise/counter-clockwise), **Cardinal Bloom** (quadrant expansion), and **Static (Custom Color)** modes.
- **Calibrated Animation Speed & Tail Controls:** Added real-time sliders for animation speed (`1–30 RPM`, `Bounces/min`, or `Cycles/min` depending on the active effect), active chaser count (`1–6`), and tail fade (`0–100%`).
- **Pre-Login Lighting Configuration:** Integrated LightDM pre-login color swatch, hex selector, and toggle controls directly into the Lighting tab header.

### Changed
- **Hardware Driver Binding (`ensure_device_drivers`):** Extended automatic kernel HID driver binding to recognize Razer mouse pads (`firefly`, `mousemat`, `mousepad`, `goliathus`, `strider`) and bind them to `razeraccessory`.
- **Kernel udev `hwdb` Remapping:** Migrated Naga Trinity side-plate key remapping to `HwdbRemapper` (`/usr/local/bin/openchroma-apply-hwdb`) for native Wayland/X11 compatibility without exclusive `evdev` grabs.
---

## [1.1.0] - Universal X11 & Dual-Backend Linux Architecture - 2026-11-22

### Added
- **Universal X11 Window & Display Integration:** Refactored desktop environment interfacing to provide universal X11 compatibility across Linux distributions alongside graceful Wayland fallback support.
- **Profile Rename Functionality:** Added a dedicated **Rename** button in the game profile management UI to easily rename existing lighting and macro profiles.

### Changed
- **Dual-Backend USB & Input Architecture:** Transitioned hardware communication to a unified Linux pipeline combining **OpenRazer**, **OpenRGB SDK**, custom `udev` rules, and `evdev`/`UInput` virtual device grabbing for lower-latency input remapping and lighting control.
- **Linux Mint Wayland/X11 Architecture Preparation:** Aligned core display and window-tracking hooks with upcoming Linux Mint Wayland and X11 fallback updates.
---

## [1.0.9] - Launch Lighting & Window Alias Fixes - 2026-11-11

### Fixed
- **Launch Lighting Initialization:** Resolved a bug where connected keyboards and mice failed to light up or apply active lighting profiles automatically upon application startup.
- **Bottles Window Alias Recognition:** Fixed window tracking logic to properly detect and resolve application window aliases running inside Bottles environments.
- **Profile Activity Filtering:** Corrected auto-profile switching behavior to prevent improper window aliases and background process titles from web browsers and Discord from triggering incorrect lighting profiles.

---

## [1.0.8] - Keyboard/Mouse editor US/UI upgrades & fixes for bugs in those modules - 2026-10-28

### Added
- **Keyboard Matrix Grid & Paint Canvas:** Implemented per-key 6x22 matrix RGB lighting editor, visual painting canvas, color gamut color picker, and real-time hardware flushing.
- **Mouse Zone Customization UI & Backend:** Added interactive mouse zone selection (Scroll Wheel, Logo, Keypad) and guarded `set_mouse_zone` handling in `RazerBackend` to safely interface with OpenRazer mouse features while preventing `NoneType` crashes.
- **OpenRGB Background Daemon Integration:** Integrated OpenRGB Flatpak installation and automatic autostart configuration (`openrgb-server.desktop`) into `install.sh` to handle low-level USB communication over SDK port 6742.

### Fixed
- **Keyboard Matrix Persistence:** Fixed profile saving logic so clicking "Clear All" and saving cleanly flushes empty matrix data from JSON profiles instead of retaining prior color states.
- **Editor Initialization:** Resolved initial launch state so the editor starts up clean without pre-selecting or prematurely highlighting keys.
- **Mouse Logo Highlight Alignment:** Adjusted `MouseZoneWidget` Y-coordinate positioning (fine-tuned to `85`) to ensure the interactive highlight box aligns cleanly over the Naga Trinity logo graphic.
---

## Keyboard Matrix & Mouse Lighting(basic)m Fixed Editor memory &initialization - 2026-10-27

### Added
- **Keyboard Matrix Grid & Paint Canvas:** Implemented per-key 6x22 matrix RGB lighting editor, visual painting canvas, color gamut color picker, and real-time hardware flushing.
- **Mouse Zone Customization UI & Backend:** Added interactive mouse zone selection (Scroll Wheel, Logo, Keypad) and guarded `set_mouse_zone` handling in `RazerBackend` to safely interface with OpenRazer mouse features while preventing `NoneType` crashes.

### Fixed
- **Keyboard Matrix Persistence:** Fixed profile saving logic so clicking "Clear All" and saving cleanly flushes empty matrix data from JSON profiles instead of retaining prior color states.
- **Editor Initialization:** Resolved initial launch state so the editor starts up clean without pre-selecting or prematurely highlighting keys.
---

## [1.0.6] - Debian Packaging Fixes & Path Resolution - 2026-10-25

### Fixed
- **Debian Packaging (`debian/control`)**: Corrected package dependencies and build configurations to ensure smooth installation via `.deb` packages.
- **Module Paths & Symlinks**: Fixed binary symlinks and module resolution paths so OpenChroma executes reliably from system paths.
- **Hardware Detection**: Verified proper udev rules and user permission mappings for seamless Razer peripheral detection across both X11 and Wayland sessions.

---

## [1.0.5] - Wayland/X11 Hybrid Support & Pointer Freedom - 2026-10-24

### Added
- **Hybrid X11 & Wayland Display Engine**: Automatic runtime environment detection fallback using `QT_QPA_PLATFORM="wayland;xcb"`.
- **Cross-Platform Auto-Profile Switcher**: Dual-backend window tracking incorporating `xdotool` for X11/Cinnamon (Linux Mint) and GNOME Shell DBus for Wayland (Ubuntu).
- **Universal Hardware Peripheral Scanner**: Dynamic detection and support for any connected Razer mouse or keyboard via OpenRazer and `evdev`.
- **XDG Autostart Integration**: Desktop autostart toggle within UI settings with automatic `.desktop` file creation and removal.
- **System Tray Management**: System tray icon with quick game profile switching and window visibility controls.

### Fixed
- **System Cursor Freeze**: Isolated input grabbing logic specifically to keypad/macro nodes, excluding relative motion (`EV_REL`) devices to preserve system pointer movement.
- **X11 Display Scaling**: Prevented interface clipping on various desktop environments and display configurations.
- **Python Bytecode Cache Invalidation**: Ensured reliable module loading during cross-machine deployments.

---
## [1.0.4] - Dual-Peripheral Header & Custom Device Icons - 2026-10-22
### Added
- **Dual-Peripheral Header Layout:** Refactored top device info card into a dedicated dual-icon and dual-label system (`keyboard_icon_lbl`, `keyboard_lbl`, `mouse_icon_lbl`, `mouse_lbl`) to independently present status and thumbnails for connected devices.
- **Distinct Device Fallback Assets:** Integrated custom fallback asset support (`keyboard_default.png` and `mouse_default.png`) to render tailored gaming-themed graphics when remote hardware images are unavailable.
- **Core Backend Module Integration:** Formally tracked and packaged `razer_backend.py` as a core dependency for direct OpenRazer device communication and lighting control.

### Changed
- **Independent Hardware Label Updates:** Updated `update_detected_hardware_labels` to independently fetch, smooth-scale, and render distinct icon pixmaps alongside text descriptions for both peripherals.

### Fixed
- **Robust Image Caching & Size Validation:** Enhanced `get_cached_device_image` with a dynamic `fallback` parameter and automatic size-validation cleanup to discard invalid or 404 error stubs (< 100 bytes) from `~/.cache/openchroma/images/`.
- **Network Error Resolution:** Prevented HTTP 404 exceptions by gracefully falling back to local project assets (`assets/`) when remote GitHub data paths fail or are omitted.
---
## [1.0.3] - Window Geometry, Asset Path Resolution, UX/UI Changes - 2026-10-20
### Added
- Window geometry tracking: OpenChroma now remembers and retains its exact screen position and monitor when minimized and restored from the system tray.
- Profile deletion confirmation: Added a safety prompt dialog to prevent accidental deletion of custom configuration profiles.
- Startup configuration option: Added a direct checkbox toggle in the main interface to automatically launch OpenChroma on system startup.
- System tray management: Integrated full tray icon support with quick actions to show the app, switch profiles, and quit cleanly.
- DPI preset stage snapping: Smoothly snaps slider adjustments to the closest hardware DPI preset stage with an OSD notification.
- Independent per-device Chroma lighting controls, allowing separate customization for mouse and keyboard effect modes, brightness, and breathing ranges.

### Fixed
- Fixed asset path resolution when installed or run outside the primary source folder, ensuring the tray icon (`OpenChroma.png`) and GUI elements load reliably across all environments.
- Updated `install.sh` to package the full application bundle and assets into a dedicated share directory with proper symlink resolution.

---
## Medium Code Fixes and Syntax Corrections - 10/19/2026

### Fixed
* **Hardware Event Node Binding:** Resolved issue where device detection selected generic mouse pointer endpoints by prioritizing `/dev/input/event9` with dynamic capability verification fallback.
* **Keycode Offset Correction:** Switched from `evdev.ecodes` constants to raw integer keycode mapping (`2`–`13`) in `trinity_map` to accurately align with Naga Trinity side-plate matrix events.
* **Macro Processor Crash:** Restored missing `sanitize_action` method in `LiveInputDaemon` to eliminate `AttributeError` exceptions when parsing key combinations and modifier sequences.

### Changed
* **Terminal Output Optimization:** Commented out verbose raw `evdev` event debug printing in the primary input loop for clean production logging.

---
## [1.0.1] - Minor bug Fixes and Window Switching - 10/18/2026
### Added
A quick summary of what we completed today:

- Author Line: Updated header branding to TLJTravis.
- Code Organization: Applied 9 standard visual section comment blocks across all 1,617 lines.
- Lifecycle Handling: Renamed entry block to Application Entry/Exit Point to accurately reflect
    startup and thread teardown   (sys.exit).
- Auto-Profile Fix: Standardized window title matching so FFXIV / "FINAL FANTASY XIV" auto-switches cleanly out-of-the-box.

---
## [1.0.0] - Initial Release: 10/17/2026

### Added
- Core OpenRazer integration for mouse lighting and button customization.
- One-command terminal installation script (`install.sh`) via `curl`.
- Desktop integration (`.desktop` entry and application icon).
- OpenRazer attribution in documentation and repository metadata.
