#!/usr/bin/env bash
pkill -x wofi && exit 0
wofi --dmenu --prompt "Buscar atajo" --width 640 --lines 16 --cache-file /dev/null \
  -D matching=contains -D insensitive=true < ~/.config/hypr/atajos.txt >/dev/null
