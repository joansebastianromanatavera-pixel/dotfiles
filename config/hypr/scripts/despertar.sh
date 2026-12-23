#!/usr/bin/env bash
F="$XDG_RUNTIME_DIR/brillo-guardado"
[ -f "$F" ] || exit 0
T=$(cat "$F"); C=$(cat /sys/class/backlight/*/brightness | head -n1)
PASOS=${PASOS:-60}        # más pasos = más continuo
DURACION=${DURACION:-2.3}    # segundos
P=$(awk -v d=$DURACION -v n=$PASOS 'BEGIN{print d/n}')
for i in $(seq 1 $PASOS); do
  # curva suave: empieza y termina despacio
  V=$(awk -v t="$T" -v c="$C" -v i=$i -v n=$PASOS 'BEGIN{p=i/n; e=(1-cos(3.14159265*p))/2; printf "%d", c+(t-c)*e}')
  [ "$V" -lt 1 ] && V=1
  brightnessctl -q set "$V"
  sleep $P
done
brightnessctl -q set "$T"
rm -f "$F"
