#!/usr/bin/env bash
case "$1" in
  lock)     ~/.config/hypr/scripts/lock.sh ;;
  suspend)  systemctl suspend ;;
  logout)   hyprctl dispatch 'hl.dsp.exit()' ;;
  reboot)   systemctl reboot ;;
  shutdown) systemctl poweroff ;;
esac
