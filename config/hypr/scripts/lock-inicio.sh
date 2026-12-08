#!/usr/bin/env bash
# Bloqueo al encender (solo si se entró automáticamente). Registro en ~/.cache/lock-inicio.log
L=~/.cache/lock-inicio.log
SVC=$(loginctl show-session "$XDG_SESSION_ID" -p Service --value 2>&1)
echo "=== $(date '+%H:%M:%S.%N') inicio | SESSION=$XDG_SESSION_ID SERVICE=$SVC WAYLAND=$WAYLAND_DISPLAY" > $L
[ "$SVC" = "gdm-autologin" ] || { echo "No es inicio automático: no bloqueo" >> $L; exit 0; }
sleep 0.4
for i in $(seq 1 15); do
  if pidof hyprlock >/dev/null; then echo "$(date +%T.%N) intento $i: hyprlock abierto, OK" >> $L; exit 0; fi
  echo "$(date +%T.%N) intento $i: lanzando hyprlock" >> $L
  ~/.config/hypr/scripts/lock.sh >> $L 2>&1 &
  sleep 0.6
done
echo "$(date +%T.%N) FALLÓ: hyprlock nunca quedó abierto" >> $L
