#!/usr/bin/env bash
# Tapa cerrada + monitor: todo pasa al monitor. Al abrir, la pantalla del portátil se enciende al instante.
exec 9>"$XDG_RUNTIME_DIR/lid.lock"; flock 9          # nunca dos a la vez (abrir dispara dos eventos)
INTERNAL="eDP-1"
STATE="$XDG_RUNTIME_DIR/edp-off"
BR="$XDG_RUNTIME_DIR/brillo-guardado"
read -r _ LID < <(cat /proc/acpi/button/lid/*/state 2>/dev/null | head -n1)
EXT=0
for s in /sys/class/drm/card*-{HDMI,DP}-*/status; do
  [ -f "$s" ] && [ "$(< "$s")" = "connected" ] && EXT=1 && break
done

if [ "$LID" = "closed" ] && [ $EXT -eq 1 ] && [ ! -f "$STATE" ]; then
  WS=$(hyprctl monitors -j | jq -r --arg i "$INTERNAL" '.[] | select(.name == $i) | .activeWorkspace.id')
  cat /sys/class/backlight/*/brightness | head -n1 > "$BR"
  wlr-randr --output "$INTERNAL" --off && touch "$STATE"
  [ -n "$WS" ] && hyprctl dispatch "hl.dsp.focus({ workspace = $WS })" >/dev/null
elif [ "$LID" = "open" ] && [ -f "$STATE" ]; then
  [ -s "$BR" ] || cat /sys/class/backlight/*/brightness | head -n1 > "$BR"
  brightnessctl -q set 1
  ESC=$(grep "output = \"$INTERNAL\"" ~/.config/hypr/hyprland.lua | grep -o 'scale = [0-9.]*' | awk '{print $3}')
  wlr-randr --output "$INTERNAL" --on --preferred --scale "${ESC:-1}" --pos 0,0 && rm -f "$STATE"
  DURACION=0.35 PASOS=10 ~/.config/hypr/scripts/despertar.sh     # aparece con un fundido rápido
fi
