#!/usr/bin/env bash
cat /sys/class/backlight/*/brightness | head -n1 > "$XDG_RUNTIME_DIR/brillo-guardado"
brightnessctl -q set 1
