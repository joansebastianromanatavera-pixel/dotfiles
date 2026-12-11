#!/usr/bin/env bash
# Alterna modo silencio: notificaciones y sonidos del sistema. No toca el volumen general.
F="$XDG_RUNTIME_DIR/modo-silencio"
O=~/.config/hypr/scripts/osd-mostrar
if [ -f "$F" ]; then
  rm -f "$F"
  timeout 1 swaync-client --dnd-off >/dev/null 2>&1
  gsettings set org.gnome.desktop.sound event-sounds true 2>/dev/null
  $O silencio off
else
  touch "$F"
  timeout 1 swaync-client --dnd-on >/dev/null 2>&1
  gsettings set org.gnome.desktop.sound event-sounds false 2>/dev/null
  $O silencio on
fi
pkill -RTMIN+8 waybar
