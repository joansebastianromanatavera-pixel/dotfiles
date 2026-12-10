#!/usr/bin/env bash
notify-send(){ local v="" t=""; for a in "$@"; do case "$a" in int:value:*) v="${a#int:value:}";; -*|string:*|int:*) ;; *) t="$a";; esac; done
  case "$t" in *[Vv]olumen*) ~/.config/hypr/scripts/osd-mostrar vol "$v";; *[Bb]rillo*) ~/.config/hypr/scripts/osd-mostrar brillo "$v";; *[Ss]ilencio*) ~/.config/hypr/scripts/osd-mostrar mute;; *) command notify-send "$@";; esac; }
pw-play(){ [ -f "$XDG_RUNTIME_DIR/modo-silencio" ] || command pw-play "$@"; }
paplay(){ [ -f "$XDG_RUNTIME_DIR/modo-silencio" ] || command paplay "$@"; }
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
# Sonido sutil
S=~/.local/share/sounds/hypr
case "$1" in
  vol-up)   pw-play --volume 0.4 $S/vol-up.wav   >/dev/null 2>&1 & ;;
  vol-down) pw-play --volume 0.4 $S/vol-down.wav >/dev/null 2>&1 & ;;
  bri-*)    pw-play --volume 0.25 $S/bright.wav  >/dev/null 2>&1 & ;;
esac
