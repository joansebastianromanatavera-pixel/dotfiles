#!/usr/bin/env bash
# Uso: app.sh <clase-regex> <comando>
# Si la app ya está abierta, va a su espacio; si no, la abre.
ws=$(hyprctl clients -j | jq -r --arg c "$1" '[.[] | select(.class | test($c; "i"))][0].workspace.id // empty')
if [ -n "$ws" ]; then
  hyprctl dispatch "hl.dsp.focus({ workspace = $ws })" >/dev/null
else
  shift; exec "$@"
fi
