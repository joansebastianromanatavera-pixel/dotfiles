#!/usr/bin/env bash
# Icono de micrófono apagado para la barra (vacío si está encendido).
if wpctl get-volume @DEFAULT_AUDIO_SOURCE@ 2>/dev/null | grep -q MUTED; then
  echo '{"text":"","tooltip":"Micrófono apagado","class":"off"}'
else echo '{"text":""}'; fi
