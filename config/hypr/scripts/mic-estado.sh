#!/usr/bin/env bash
# Icono de micrófono apagado para la barra (mismo tamaño que el de volumen). Vacío si está encendido.
if wpctl get-volume @DEFAULT_AUDIO_SOURCE@ 2>/dev/null | grep -q MUTED; then
  echo '{"text":"<span font_desc=\"Symbols Nerd Font 16\" rise=\"-1200\">󰍭</span>","tooltip":"Micrófono apagado","class":"off"}'
else echo '{"text":""}'; fi
