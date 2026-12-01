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
