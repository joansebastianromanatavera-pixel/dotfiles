#!/usr/bin/env bash
# Avisa al 15% y al 5%; suspende al 3% (solo si está descargando)
n15=0; n5=0
while true; do
  B=$(ls -d /sys/class/power_supply/BAT* 2>/dev/null | head -n1)
  [ -z "$B" ] && exit 0
  c=$(cat "$B/capacity"); s=$(cat "$B/status")
  if [ "$s" = "Discharging" ]; then
    if [ "$c" -le 3 ]; then
      notify-send -u critical -a Batería "Batería agotada (${c}%)" "Suspendiendo para no perder tu trabajo..."
      sleep 8; systemctl suspend
    elif [ "$c" -le 5 ] && [ $n5 -eq 0 ]; then
      notify-send -u critical -a Batería "Batería al ${c}%" "Conecta el cargador ya"; n5=1
    elif [ "$c" -le 15 ] && [ $n15 -eq 0 ]; then
      notify-send -u normal -a Batería "Batería baja: ${c}%" "Conecta el cargador pronto"; n15=1
    fi
  else
    n15=0; n5=0
  fi
  sleep 60
done
