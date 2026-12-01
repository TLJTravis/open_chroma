sudo tee /usr/local/bin/openchroma-prelogin.sh > /dev/null <<'EOF'
#!/usr/bin/env python3
import glob
import json
import os
import time

config_path = os.environ.get("OPENCHROMA_CONFIG", "/home/mombery/.config/naga_profiles.json")
r, g, b = 0, 255, 0

try:
    with open(config_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    color = data.get("Default Profile", {}).get("login_color")
    if isinstance(color, list) and len(color) == 3:
        r, g, b = [max(0, min(255, int(c))) for c in color]
except Exception:
    pass

payload = bytes([r, g, b])
for _ in range(5):
    wrote = False
    for path in glob.glob("/sys/bus/hid/devices/0003:1532:*/matrix_effect_static"):
        try:
            with open(path, "wb") as dev:
                dev.write(payload)
            wrote = True
        except OSError:
            pass
    if wrote:
        break
    time.sleep(0.5)
EOF
sudo chmod +x /usr/local/bin/openchroma-prelogin.sh
