#!/usr/bin/env bash
# Uso: osd.sh vol-up | vol-down | mute | bri-up | bri-down
case "$1" in
  vol-up)   wpctl set-volume -l 1 @DEFAULT_AUDIO_SINK@ 5%+ ;;
  vol-down) wpctl set-volume @DEFAULT_AUDIO_SINK@ 5%- ;;
  mute)     wpctl set-mute @DEFAULT_AUDIO_SINK@ toggle ;;
  bri-up)   brightnessctl -q -e4 -n2 set 5%+ ;;
  bri-down) brightnessctl -q -e4 -n2 set 5%- ;;
esac
case "$1" in
  vol-*|mute)
    out=$(wpctl get-volume @DEFAULT_AUDIO_SINK@)
    v=$(awk '{printf "%d", $2*100}' <<< "$out")
    if grep -q MUTED <<< "$out"; then t="Silencio"; v=0; else t="Volumen  $v%"; fi ;;
  bri-*)
    v=$(brightnessctl -m | awk -F, '{gsub("%","",$4); print $4}')
    t="Brillo  $v%" ;;
esac
notify-send -a OSD -u low -t 1200 \
  -h string:x-canonical-private-synchronous:osd \
  -h int:value:"$v" "$t"
