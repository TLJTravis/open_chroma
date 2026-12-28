# OpenChroma Controls

**OpenChroma Controls** is a free, lightweight desktop control center for Linux that brings Synapse-style RGB lighting, key remapping, DPI staging, and automatic per-app profile switching to your Razer peripherals—and local Govee smart room lighting—without bloated background suites, subscriptions, or online accounts.

Built for both **X11** (Linux Mint / Cinnamon, XFCE, KDE) and **Wayland** (Ubuntu / GNOME) desktop environments, OpenChroma unifies your Razer mouse, keyboard, mousemat, and Govee LAN lights into a single, intuitive interface.

> 📖 **New to OpenChroma?** Check out the **[Project Wiki](../../wiki)** for a plain-English overview, screenshots, and quick-start tips!

---

## ✨ Key Features

- **Dynamic Custom SVG Previews:** Original, lightweight vector previews for MMO/standard gaming mice, mousemats, and Govee smart bulbs with live color tinting and radial glow effects—plus an auto-scaling keyboard layout that adapts automatically to full-size, TKL, and compact boards.
* **Unified Multi-Device & Room Control:** Manage your Razer **Mouse**, **Keyboard**, **MouseMat**, and **Govee LAN Smart Lights** from one clean, tabbed window with live device rescanning.
* **Govee LAN Ambient Lighting Sync:** Discover local Govee bulbs and light strips over UDP LAN Control (no cloud account or API key required), assign custom nicknames via right-click, adjust room brightness, and automatically mirror your active Razer profile color across your room.
* **Custom Chroma RGB Lighting & Animations:**
  * Interactive gamut color picker with 16 million colors, quick-preset swatches, and brightness controls.
  * Built-in animated lighting modes including **Static**, **Breathing**, **Two-Color Breathe**, **Spectrum Cycle**, **Wave**, **Chase** (with adjustable speed and clockwise/anticlockwise direction), **Bounce**, and **Cardinal Bloom**.
  * **Per-Key & Per-Zone Customization:** Paint individual keys on a 6x22 keyboard matrix canvas or customize independent mouse zones (Scroll Wheel, Logo, Keypad) and mousemat LED strips.
* **Automatic App & Game Profile Switching:** Automatically switches your lighting, keybinds, and DPI settings when you focus different games or applications (inspecting X11 window classes, `/proc` executables, `SteamAppId`, and GNOME Shell DBus on Wayland).
* **Pre-Login Hardware Lighting:** Keeps your favorite colors active on your mouse and keyboard immediately at boot—before you even reach the desktop login screen.
* **Hybrid Driver-Level Side-Button Remapping:** Rebind extra MMO thumb buttons (supporting Naga Trinity, Naga V2 HyperSpeed/Pro, Naga Pro, Naga X, Left-Handed, and Hex V2) to single keys at 0 ms via kernel `udev` `hwdb`, or multi-key chords (such as `Ctrl+Shift+1`) via an on-demand `evdev`/`uinput` chord engine.
* **Per-Profile DPI Staging & Non-Intrusive OSD:** Configure custom DPI stages with snap-to-preset sliders and a clean, non-focus-stealing on-screen display (OSD) notification when switching stages or profiles.
* **Smart Game RGB Handoff:** Automatically pauses background RGB daemons after a game finishes loading (~9 seconds), preventing software conflicts while keeping your lighting intact.
* **System Tray, Autostart & Graceful Shutdown:** Minimize to the system tray for one-click profile switching, profile renaming, seamless desktop startup via XDG autostart, and clean `SIGINT`/`SIGTERM` shutdown handling on exit or restart.

---

### ⚙️ Hybrid Hardware & Multi-Key Chord Remapping

OpenChroma automatically chooses the lowest-latency backend for each profile:
* **Hardware Mode (`udev` `hwdb`):** Single-key mappings (`1`–`0`, `F1`–`F24`, `Ctrl`, `Shift`, `Right Alt`, `Tab`, etc.) run 100% inside the Linux kernel input layer with 0 ms latency and full compatibility with kernel anti-cheat systems (such as XIGNCODE3 or Easy Anti-Cheat).
* **Hybrid Mode (`hwdb` + On-Demand Chord Engine):** When a profile includes multi-key chords (such as `Ctrl+6` or `Shift+1`), OpenChroma maps those buttons to neutral `F13`–`F24` triggers and translates them via a passive, non-grabbing `evdev` -> `/dev/uinput` worker that tears down automatically whenever you switch back to a single-key profile.

---

## 🚀 Installation

### Prerequisites (Required for Razer Lighting & Detection)
OpenChroma relies on **OpenRazer** kernel drivers (`razermouse`, `razerkbd`, `razeraccessory`) and **OpenRGB** (`openrgb-python` + the OpenRGB server) for hardware control:
* **OpenRazer:** Required for device detection, DPI, polling rate, and static/matrix lighting.
* **OpenRGB:** Required for per-zone mouse lighting (Scroll Wheel, Logo, Keypad).

---

### Option 1: Install via `.deb` Package (Recommended for Ubuntu, Debian & Linux Mint)
1. Download the latest `.deb` file from the **[Releases](../../releases)** page.
   *(If a release also includes a standalone executable with no file extension, prefer the `.deb` package so system dependencies are installed automatically.)*
2. Double-click the `.deb` file to install it with your system package manager, or run:
   ```bash
   sudo apt install ./openchroma*.deb
   ```
3. Launch **OpenChroma Controls** from your desktop application menu.

---

### Option 2: Run Standalone Executable (No `.deb`)
If you download the extensionless standalone executable from the **[Releases](../../releases)** page, install OpenRazer and `openrgb-python` first so your Razer devices are recognized cleanly:
```bash
sudo apt update
sudo apt install -y openrazer-meta python3-pip
pip install --user --break-system-packages openrgb-python
sudo gpasswd -a $USER plugdev
```
*(Log out and back in—or reboot—after adding your user to `plugdev`.)*

---

### Option 3: Run or Install from Source

#### 1. Install System & Python Dependencies
**Ubuntu / Debian / Linux Mint:**
```bash
sudo apt update
sudo apt install -y python3-pyqt6 python3-evdev python3-dbus python3-xlib xdotool openrazer-meta flatpak python3-pip desktop-file-utils libglib2.0-bin
pip install --user --break-system-packages openrgb-python
```

#### 2. Ensure Your User Has Device Permissions
Make sure your Linux user account belongs to the `plugdev` group so OpenChroma and OpenRazer can communicate with your Razer hardware:
```bash
sudo gpasswd -a $USER plugdev
```
*(Log out and back in, or reboot, if you were newly added to `plugdev`.)*

#### 3. Clone & Launch
```bash
git clone https://github.com/TLJTravis/open_chroma.git
cd open_chroma
python3 openchroma
```