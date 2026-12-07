#!/usr/bin/env bash
DIR="$(xdg-user-dir PICTURES)/Screenshots"
mkdir -p "$DIR"
FILE="$DIR/Captura_$(date +%Y-%m-%d_%H-%M-%S).png"
case "$1" in
  region) g=$(slurp) || exit 0; grim -g "$g" "$FILE" ;;
  window) g=$(hyprctl activewindow -j | jq -r '"\(.at[0]),\(.at[1]) \(.size[0])x\(.size[1])"'); grim -g "$g" "$FILE" ;;
  *)      grim "$FILE" ;;
esac
wl-copy < "$FILE"
notify-send -a Captura -i "$FILE" "Captura guardada y copiada" "$(basename "$FILE")"
