#!/usr/bin/env bash
DIR="$(xdg-user-dir PICTURES)/Wallpapers"
STATE="$HOME/.config/hypr/.wallpaper"
list() { find "$DIR" -maxdepth 1 -type f \( -iname '*.jpg' -o -iname '*.jpeg' -o -iname '*.png' -o -iname '*.webp' \); }
apply() { pkill -x swaybg; swaybg -i "$1" -m fill >/dev/null 2>&1 & disown; }
set_wp() { echo "$1" > "$STATE"; apply "$1"; notify-send -a Fondo "Fondo cambiado" "$(basename "$1")"; }

case "$1" in
  restore)
    f=$(cat "$STATE" 2>/dev/null)
    [ -f "$f" ] || f=$(list | head -n1)
    [ -n "$f" ] && apply "$f" ;;
  random)
    f=$(list | shuf -n1)
    [ -n "$f" ] && set_wp "$f" ;;
  *)
    c=$(list | xargs -d '\n' -n1 basename | sort | wofi --dmenu --prompt "Fondo")
    [ -n "$c" ] && set_wp "$DIR/$c" ;;
esac
