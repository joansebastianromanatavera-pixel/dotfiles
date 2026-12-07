#!/usr/bin/env bash
pkill -x wofi && exit 0
c=$(printf "󰌾   Bloquear\n󰒲   Suspender\n󰍃   Cerrar sesión\n󰜉   Reiniciar\n󰐥   Apagar" | \
  wofi --dmenu --prompt "" --location 3 --xoffset -12 --yoffset 52 --width 230 --lines 5 -D hide_search=true --cache-file /dev/null)
case "$c" in
  *Bloquear)        ~/.config/hypr/scripts/lock.sh ;;
  *Suspender)       systemctl suspend ;;
  *"Cerrar sesión") hyprctl dispatch 'hl.dsp.exit()' ;;
  *Reiniciar)       systemctl reboot ;;
  *Apagar)          systemctl poweroff ;;
esac
