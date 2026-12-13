#!/usr/bin/env bash
# Super + X: cancela lo que esté haciendo el asistente (escuchar, pensar, trabajar o hablar). No envía nada.
R=$XDG_RUNTIME_DIR; S=~/.config/hypr/scripts
touch "$R/asistente-cancelado"                                  # si te estaba escuchando: descarta lo grabado
P=$(cat "$R/asistente-rec.pid" 2>/dev/null); [ -n "$P" ] && kill -INT "$P" 2>/dev/null
for p in $(pgrep -f "asistente.sh procesar"); do kill -TERM -- -"$(ps -o pgid= -p $p | tr -d ' ')" 2>/dev/null; done
pkill -f borde-claude.py 2>/dev/null
~/.local/bin/voz callar 2>/dev/null
rm -f "$R/asistente-pensando" "$R/asistente-turno"
$S/osd-mostrar aviso "Cancelado"
( sleep 2; rm -f "$R/asistente-cancelado" ) &
