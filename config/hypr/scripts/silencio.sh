#!/usr/bin/env bash
# Alterna modo silencio: notificaciones y sonidos del sistema. No toca el volumen general.
F="$XDG_RUNTIME_DIR/modo-silencio"
ID="string:x-canonical-private-synchronous:silencio"
if [ -f "$F" ]; then
  rm -f "$F"
  swaync-client --dnd-off >/dev/null 2>&1
  gsettings set org.gnome.desktop.sound event-sounds true 2>/dev/null
  notify-send -t 1500 -h "$ID" "Sonidos activados"
else
  notify-send -t 1500 -h "$ID" "Modo silencio" "Notificaciones y sonidos del sistema en silencio"
  sleep 0.4
  touch "$F"
  swaync-client --dnd-on >/dev/null 2>&1
  gsettings set org.gnome.desktop.sound event-sounds false 2>/dev/null
fi
pkill -RTMIN+8 waybar
