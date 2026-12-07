#!/usr/bin/env bash
# Tapa cerrada + monitor externo -> apaga la pantalla del portátil. Tapa abierta -> la enciende.
INTERNAL="eDP-1"
LID=$(awk '{print $2}' /proc/acpi/button/lid/*/state 2>/dev/null | head -n1)
EXT=$(hyprctl monitors all -j | jq --arg i "$INTERNAL" '[.[] | select(.name != $i)] | length')

if [ "$LID" = "closed" ] && [ "$EXT" -gt 0 ]; then
  wlr-randr --output "$INTERNAL" --off
elif [ "$LID" = "open" ]; then
  wlr-randr --output "$INTERNAL" --on
  sleep 0.5
  hyprctl reload >/dev/null   # vuelve a aplicar tu escala
fi
