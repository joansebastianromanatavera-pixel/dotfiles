#!/usr/bin/env bash
# Silencia o activa el micrófono (Super + Espacio) y lo muestra en la barra.
wpctl set-mute @DEFAULT_AUDIO_SOURCE@ toggle
if wpctl get-volume @DEFAULT_AUDIO_SOURCE@ | grep -q MUTED; then E=off; else E=on; fi
~/.config/hypr/scripts/osd-mostrar mic $E
pkill -RTMIN+9 waybar
