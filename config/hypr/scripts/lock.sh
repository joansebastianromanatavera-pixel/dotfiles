#!/usr/bin/env bash
pidof hyprlock >/dev/null && exit 0
W=$(grep -E '^wallpaper' ~/.config/waypaper/config.ini 2>/dev/null | head -n1 | cut -d= -f2- | xargs)
W="${W/#\~/$HOME}"
[ -f "$W" ] && cp -f "$W" ~/.cache/hypr-lock-bg
hyprlock "$@"
