#!/usr/bin/env bash
L=~/.cache/waybar-inicio.log
echo "=== $(date '+%T') arranque" > $L
for i in $(seq 1 10); do
  echo "$(date '+%T') intento $i" >> $L
  if [ "$(cat ~/.config/waybar/modo 2>/dev/null)" = mac ]; then
    waybar -c ~/.config/waybar/mac/config.jsonc -s ~/.config/waybar/mac/style.css >> $L 2>&1
  else
    waybar >> $L 2>&1
  fi
  c=$?
  echo "$(date '+%T') waybar salió con código $c" >> $L
  [ $c -eq 0 ] || [ $c -eq 143 ] && exit 0
  sleep 1
done
