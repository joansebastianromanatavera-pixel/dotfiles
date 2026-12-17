#!/usr/bin/env bash
# Asistente por voz.  (tecla) escucha hasta que dejas de hablar; tocar otra vez = enviar ya.
#   seguir: vuelve a escuchar cuando ella termina.   procesar ARCHIVO.wav: se lo pasa a Claude.
export PATH="$HOME/.local/bin:$PATH"
R="$XDG_RUNTIME_DIR"; W="$R/asistente.wav"; PIDF="$R/asistente-rec.pid"; PENS="$R/asistente-pensando"
S=~/.config/hypr/scripts; O=$S/osd-mostrar; A=~/.local/share/asistente
# Palabras en inglés que debe reconocer tal cual (puedes añadir las tuyas)
VOCAB="Me llamo Sebastián. Python, commit, pull request. Hablo en español y uso palabras de programación en inglés: Python, JavaScript, TypeScript, React, Node, HTML, CSS, Linux, Fedora, Hyprland, Waybar, GitHub, Git, commit, push, pull request, merge, branch, bug, debug, deploy, frontend, backend, script, function, array, string, API, endpoint, framework, Claude Code."
es_tarea(){   # ¿suena a trabajo de código o algo exigente?
  local n; n=$(echo "$1" | wc -w)
  [ "$n" -gt 30 ] && return 0
  echo "$1" | grep -qiE 'c[oó]digo|archivo|carpeta|script|programa|funci[oó]n|error|bug|arregla|corrige|crea|cr[eé]ame|haz |hazme|escribe|instala|configura|revisa|analiza|compila|commit|github|p[aá]gina|proyecto|terminal|comando|python|javascript|react|html|css|base de datos|investiga|compara|explica.*(detalle|paso)|planea|organiza|clase|documento|informe|presentaci'
}
WH="$A/whisper-cli"; WM="$A/modelo.bin"
[ -s "$A/modelo-small.bin" ] && WM="$A/modelo-small.bin"   # portátil: modelo más preciso      # reconocimiento de voz
[ -x "$A/whisper-gpu" ] && [ -s "$A/modelo-turbo.bin" ] && { WH="$A/whisper-gpu"; WM="$A/modelo-turbo.bin"; }
vivo(){ [ -f "$PIDF" ] && kill -0 "$(cat "$PIDF")" 2>/dev/null; }
pensando(){ [ -n "$(find "$PENS" -mmin -3 2>/dev/null)" ]; }

procesar(){
  BP=; touch "$PENS"; trap 'rm -f "$PENS"; [ -n "$BP" ] && kill $BP 2>/dev/null' EXIT
  [ -f "$A/sonidos/envio.wav" ] && pw-play --volume 0.45 "$A/sonidos/envio.wav" >/dev/null 2>&1 &
  $O pensando
  if [ "$WH" = "$A/whisper-gpu" ]; then WOPTS="-bs 5"          # con tarjeta gráfica: búsqueda más precisa
  else WOPTS="-ac $(python3 -c 'import wave,math,sys; w=wave.open(sys.argv[1]); print(min(1500, math.ceil(w.getnframes()/w.getframerate()*50)+128))' "$1" 2>/dev/null || echo 0)"; fi
  TXT=$("$WH" -m "$WM" $WOPTS -l es -nt -np -t $(nproc) --prompt "$VOCAB" -f "$1" 2>/dev/null \
        | tr '\n' ' ' | sed 's/\[[^]]*\]//g; s/([^)]*)//g; s/^ *//; s/ *$//')
  if [ ${#TXT} -lt 3 ]; then $O aviso "No te escuché"; exit 0; fi
  PEND="$R/asistente-pendiente.txt"                  # ¿respuesta a "¿quieres que te lo lea?"?
  if [ -n "$(find "$PEND" -mmin -3 2>/dev/null)" ]; then
    L=$(printf '%s' "$TXT" | LC_ALL=C.UTF-8 sed 's/.*/\L&/')
    if echo "$L" | LC_ALL=C.UTF-8 grep -qE '^\W*(s[ií]|claro|dale|ok|okay|vale|por favor|l[eé]e|l[eé]elo|cu[eé]ntame|yes)\b'; then
      $O ocultar; ASISTENTE_TURNO=1 setsid -f ~/.config/hypr/scripts/hablar-mostrar.py "$(cat "$PEND")" >/dev/null 2>&1
      rm -f "$PEND"; exit 0
    elif echo "$L" | LC_ALL=C.UTF-8 grep -qE '^\W*(no|despu[eé]s|luego|ahora no|d[eé]jalo)\b'; then
      rm -f "$PEND"; $O aviso "Vale, ahí queda"; exit 0
    fi
    rm -f "$PEND"                                    # dijiste otra cosa: es un pedido nuevo
  fi
  $O pensando "$TXT"
  J=$(hyprctl activewindow -j 2>/dev/null)
  read -r CLS GEO <<< "$(echo "$J" | python3 -c 'import json,sys
try:
  d=json.load(sys.stdin); x,y=d["at"]; w,h=d["size"]; print(d.get("class","-").replace(" ","_"), f"{x},{y} {w}x{h}")
except Exception: print("- -")' 2>/dev/null)"
  TIT=$(echo "$J" | python3 -c 'import json,sys
try: print(json.load(sys.stdin).get("title",""))
except Exception: pass' 2>/dev/null)
  IMG="$R/asistente-pantalla.png"
  { [ "$GEO" != "-" ] && grim -g "$GEO" "$IMG"; } 2>/dev/null || grim "$IMG" 2>/dev/null
  P="$TXT

[Contexto automático. Úsalo solo si mi petición se refiere a lo que estoy viendo: ventana activa \"$CLS\", título \"$TIT\". Captura de esa ventana: $IMG]"
  SEGUIR=--continue                                  # "Claude, nueva conversación" empieza de cero
  echo "$TXT" | grep -qi "nueva conversaci" && SEGUIR=
  U=~/.cache/asistente-ultima                         # 2 h sin hablarle: empieza conversación nueva
  [ -n "$(find "$U" -mmin -120 2>/dev/null)" ] || SEGUIR=; touch "$U"
  # Preguntas simples → modelo rápido (Haiku). Código o tareas exigentes → Opus.
  if es_tarea "$TXT"; then MOD="--model sonnet --effort medium"; else MOD="--model haiku --effort low"; fi   # Sonnet gasta mucho menos que Opus
  pedir(){ cd ~/asistente && claude -p $SEGUIR $1 --permission-mode auto --add-dir "$HOME" -- "$P" > "$R/asistente-respuesta.txt" 2>&1; }
  { pedir "$MOD" || { [ "$MOD" != "--model sonnet --effort medium" ] && pedir ""; }; } &
  CP=$!; N=0
  while kill -0 $CP 2>/dev/null; do                  # tareas largas: la isla se achica a "borde de luz"
    touch "$PENS"; sleep 1; N=$((N+1)); if [ $N -eq 6 ]; then                            # en segundo plano: solo el borde de luz
      $O ocultar; python3 $S/borde-claude.py >/dev/null 2>&1 & BP=$!
    fi
  done
  wait $CP; RC=$?; [ -n "$BP" ] && kill $BP 2>/dev/null; BP=
  [ $RC -eq 0 ] || { $O aviso "Claude no pudo responder"; exit 1; }
  $O ocultar
}
grabar(){
  voz callar 2>/dev/null
  $O escuchando
  python3 "$A/escuchar.py" "$W" "$1" & echo $! > "$PIDF"; wait $!; rc=$?; rm -f "$PIDF"
  [ $rc -eq 0 ] || { $O ocultar; exit 0; }
  procesar "$W"
}
case "$1" in
  procesar) procesar "$2" ;;
  seguir) exit 0 ;;          # ya no escucha sola: solo con "Claude"
  *) if vivo; then kill -INT "$(cat "$PIDF")"; elif ! pensando; then grabar 8; fi ;;
esac
