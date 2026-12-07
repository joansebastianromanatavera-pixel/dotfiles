#!/usr/bin/env bash
c=$(printf "Bloquear\nSuspender\nCerrar sesión\nReiniciar\nApagar" | wofi --dmenu --prompt "Sistema" --width 260 --height 250)
case "$c" in
  Bloquear)        ~/.config/hypr/scripts/lock.sh ;;
  Suspender)       systemctl suspend ;;
  "Cerrar sesión") hyprctl dispatch 'hl.dsp.exit()' ;;
  Reiniciar)       systemctl reboot ;;
  Apagar)          systemctl poweroff ;;
esac
