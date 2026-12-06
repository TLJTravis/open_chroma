# OpenChroma Controls

**OpenChroma Controls** is a free, lightweight desktop control center for Linux that brings Synapse-style RGB lighting, key remapping, DPI staging, and automatic per-app profile switching to your Razer peripherals—without bloated background suites, subscriptions, or online accounts.

Built for both **X11** (Linux Mint / Cinnamon, XFCE, KDE) and **Wayland** (Ubuntu / GNOME) desktop environments, OpenChroma unifies your Razer mouse, keyboard, and mousemat into a single, intuitive interface.

> 📖 **New to OpenChroma?** Check out the **[Project Wiki](../../wiki)** for a plain-English overview, screenshots, and quick-start tips!

---

## ✨ Key Features

* **Unified Multi-Device Control:** Manage your Razer **Mouse**, **Keyboard**, and **MouseMat** from one clean, tabbed window with live device rescanning.
* **Custom Chroma RGB Lighting & Animations:**
  * Interactive gamut color picker with 16 million colors, quick-preset swatches, and brightness controls.
  * Built-in animated lighting modes including **Static**, **Breathing**, **Spectrum Cycle**, and **Chase** (with adjustable speed and clockwise/anticlockwise direction).
  * **Per-Key & Per-Zone Customization:** Paint individual keys on a 6x22 keyboard matrix canvas or customize independent mouse zones (Scroll Wheel, Logo, Keypad) and mousemat LED strips.
* **Automatic App & Game Profile Switching:** Automatically switches your lighting, keybinds, macros, and DPI settings when you focus different games or applications (powered by `xdotool` on X11 and GNOME Shell DBus on Wayland).
* **Pre-Login Hardware Lighting:** Keeps your favorite colors active on your mouse and keyboard immediately at boot—before you even reach the desktop login screen.
* **Driver-Level Side-Button & Macro Remapping:** Rebind extra MMO thumb buttons (such as the Razer Naga Trinity 2, 7, and 12-button side plates) to custom shortcuts or macros via kernel `udev` `hwdb` rules—no laggy virtual devices or exclusive input grabs required.
* **Per-Profile DPI Staging & Non-Intrusive OSD:** Configure custom DPI stages with snap-to-preset sliders and a clean, non-focus-stealing on-screen display (OSD) notification when switching stages or profiles.
* **Smart Game RGB Handoff:** Automatically pauses background RGB daemons after a game finishes loading (~9 seconds), preventing software conflicts while keeping your lighting intact.
* **System Tray & Autostart Integration:** Minimize to the system tray for one-click profile switching, profile renaming, and seamless desktop startup via XDG autostart.

---

## 🚀 Installation

### Option 1: Install via `.deb` Package (Recommended for Ubuntu, Debian & Linux Mint)
1. Download the latest `.deb` package from the **[Releases](../../releases)** page.
2. Double-click the downloaded file to install it with your system package manager, or run:
   ```bash
   sudo apt install ./openchroma*.deb
   ```
3. Launch **OpenChroma Controls** from your desktop application menu.

---

### Option 2: Run or Install from Source

#### 1. Install System Dependencies
**Ubuntu / Debian / Linux Mint:**
```bash
sudo apt update
sudo apt install -y python3-pyqt6 python3-evdev python3-dbus python3-xlib xdotool openrazer-meta flatpak python3-pip desktop-file-utils libglib2.0-bin
```

#### 2. Ensure Your User Has Device Permissions
Make sure your Linux user account belongs to the `plugdev` group so OpenChroma and OpenRazer can communicate with your Razer hardware:
```bash
sudo gpasswd -a $USER plugdev
```
*(Log out and back in, or reboot, if you were newly added to `plugdev`.)*

#### 3. Clone & Launch
```bash
git clone https://github.com/YOUR_USERNAME/open_chroma.git
cd open_chroma
python3 main.py
```

---

## 📁 Where Are My Profiles Saved?

All of your custom lighting setups, button mappings, and app rules are saved locally in:
```text
~/.config/openchroma/
```
Updating or reinstalling OpenChroma will never overwrite your personal profiles.

---

## 🤝 Acknowledgments

* Built on top of the open-source **[OpenRazer](https://github.com/openrazer/openrazer)** drivers and daemon for Linux Razer hardware support.
* Utilizes **[OpenRGB](https://openrgb.org/)** SDK capabilities for multi-zone and per-LED lighting control.

---

## 📄 License

This project is open-source software. See the `LICENSE` file in this repository for full details.