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
