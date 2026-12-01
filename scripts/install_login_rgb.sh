#!/usr/bin/env bash
set -euo pipefail

if [ "$(id -u)" -ne 0 ]; then
    echo "Error: run this script with pkexec or sudo." >&2
    exit 1
fi

REAL_USER="${SUDO_USER:-$USER}"
REAL_HOME="$(getent passwd "$REAL_USER" | cut -d: -f6)"
if [ -z "$REAL_HOME" ] || [ ! -d "$REAL_HOME" ]; then
    echo "Error: could not determine home directory for user '$REAL_USER'." >&2
    exit 1
fi

USER_CONFIG="$REAL_HOME/.config/naga_profiles.json"
RAZER_CONF="$REAL_HOME/.config/openrazer/razer.conf"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# 1. Install pre-login script
install -o root -g root -m 0755 "$SCRIPT_DIR/openchroma-prelogin.py" /usr/local/bin/openchroma-prelogin.sh

# 2. Record the installing user's config path
install -d -o root -g root -m 0755 /etc/openchroma
cat > /etc/openchroma/prelogin.conf <<EOF
[prelogin]
config_path = $USER_CONFIG
EOF
chmod 0644 /etc/openchroma/prelogin.conf

# 3. Configure LightDM greeter-setup-script if LightDM is installed
if [ -d /etc/lightdm ]; then
    install -d -o root -g root -m 0755 /etc/lightdm/lightdm.conf.d
    cat > /etc/lightdm/lightdm.conf.d/50-openchroma.conf <<'EOF'
[Seat:*]
greeter-setup-script=/usr/local/bin/openchroma-prelogin.sh
EOF
    chmod 0644 /etc/lightdm/lightdm.conf.d/50-openchroma.conf
fi

# 4. Prevent openrazer-daemon from blanking LEDs on desktop login
mkdir -p "$(dirname "$RAZER_CONF")"
if grep -q "restore_persistence" "$RAZER_CONF" 2>/dev/null; then
    sed -i 's/^restore_persistence = True/restore_persistence = False/' "$RAZER_CONF"
else
    printf '\n[startup]\nrestore_persistence = False\n' >> "$RAZER_CONF"
fi
chown -R "$REAL_USER:$REAL_USER" "$(dirname "$RAZER_CONF")"

echo "OpenChroma login screen RGB installed for user: $REAL_USER"
```[cite: 4]

### 2. Disable Script (`uninstall_login_rgb.sh`)

```bash
#!/usr/bin/env bash
set -euo pipefail

if [ "$(id -u)" -ne 0 ]; then
    echo "Error: run this script with pkexec or sudo." >&2
    exit 1
fi

rm -f /etc/lightdm/lightdm.conf.d/50-openchroma.conf
rm -f /usr/local/bin/openchroma-prelogin.sh
rm -rf /etc/openchroma

echo "OpenChroma login screen RGB removed."
```[cite: 6]

### 3. Pre-Login Script (`openchroma-prelogin.py`)

```python
#!/usr/bin/python3
import configparser
import glob
import json
import os
import time

DEFAULT_RGB = (0, 255, 0)
SYS_CONF = "/etc/openchroma/prelogin.conf"


def get_config_path():
    if os.path.exists(SYS_CONF) and not os.path.islink(SYS_CONF):
        cfg = configparser.ConfigParser()
        try:
            cfg.read(SYS_CONF, encoding="utf-8")
            return cfg.get("prelogin", "config_path", fallback="")
        except Exception:
            pass
    return os.environ.get("OPENCHROMA_CONFIG", "")


def get_login_rgb(config_path):
    if config_path and os.path.isfile(config_path) and not os.path.islink(config_path):
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            default_profile = data.get("Default Profile")
            color = (
                default_profile.get("login_color")
                if isinstance(default_profile, dict)
                else None
            )
            if isinstance(color, list) and len(color) == 3:
                if all(
                    isinstance(c, (int, float)) and not isinstance(c, bool)
                    for c in color
                ):
                    return tuple(max(0, min(255, int(c))) for c in color)
        except Exception:
            pass
    return DEFAULT_RGB


def main():
    r, g, b = get_login_rgb(get_config_path())
    payload = bytes([r, g, b])

    for _ in range(5):
        wrote = False
        for path in glob.glob(
            "/sys/bus/hid/devices/0003:1532:*/matrix_effect_static"
        ):
            if os.path.islink(path):
                continue
            try:
                with open(path, "wb") as dev:
                    dev.write(payload)
                wrote = True
            except OSError:
                pass
        if wrote:
            break
        time.sleep(0.5)


if __name__ == "__main__":
    main()
```[cite: 5]

### Quick Note Before Packaging
If `install_login_rgb.sh` is run via `pkexec` from your PyQt6 toggle button rather than `sudo`, `SUDO_USER` is usually unset while `USER` or `PKEXEC_UID` is set—if `REAL_USER` ever resolves to `root` when launched via `pkexec`, looking up the non-root owner from `PKEXEC_UID` is a handy follow-up improvement[cite: 4]. Are you ready to push these changes to your GitHub repo and run a `.deb` build?
