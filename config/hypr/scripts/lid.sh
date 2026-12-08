#!/usr/bin/env bash
# Tapa cerrada + monitor: todo pasa al monitor y se muestra lo que había en el portátil.
INTERNAL="eDP-1"
STATE="$XDG_RUNTIME_DIR/edp-off"
read -r _ LID < <(cat /proc/acpi/button/lid/*/state 2>/dev/null | head -n1)
EXT=0
for s in /sys/class/drm/card*-{HDMI,DP}-*/status; do
  [ -f "$s" ] && [ "$(< "$s")" = "connected" ] && EXT=1 && break
done

if [ "$LID" = "closed" ] && [ $EXT -eq 1 ] && [ ! -f "$STATE" ]; then
  # Escritorio que se veía en el portátil
  WS=$(hyprctl monitors -j | jq -r --arg i "$INTERNAL" '.[] | select(.name == $i) | .activeWorkspace.id')
  wlr-randr --output "$INTERNAL" --off && touch "$STATE"
  # Mostrarlo en el monitor
  [ -n "$WS" ] && hyprctl dispatch "hl.dsp.focus({ workspace = $WS })" >/dev/null
elif [ "$LID" = "open" ] && [ -f "$STATE" ]; then
  cat /sys/class/backlight/*/brightness | head -n1 > "$XDG_RUNTIME_DIR/brillo-guardado"; brightnessctl -q set 1
  wlr-randr --output "$INTERNAL" --on --preferred --scale 1 --pos 0,0 && rm -f "$STATE"; ~/.config/hypr/scripts/despertar.sh &
fi
