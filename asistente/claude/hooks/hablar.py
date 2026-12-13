#!/usr/bin/env python3
# Hook "Stop" de Claude Code: limpia la respuesta y la muestra + lee en voz alta.
import json, os, re, sys, subprocess
if os.path.exists(os.path.expanduser("~/.config/claude-voz-off")): sys.exit(0)
if os.path.exists(os.path.join(os.environ.get("XDG_RUNTIME_DIR", "/tmp"), "modo-silencio")): sys.exit(0)
try:
    d = json.load(sys.stdin); t = d.get("last_assistant_message") or ""; cwd = d.get("cwd") or ""
except Exception: sys.exit(0)
R = os.environ.get("XDG_RUNTIME_DIR", "/tmp")
# Directo si se lo pediste por voz o con Super + A; si viene de VSCodium u otro proyecto, primero pregunta.
DIRECTO = os.path.exists(os.path.join(R, "asistente-pensando")) or \
          os.path.realpath(cwd or "/") == os.path.realpath(os.path.expanduser("~/asistente"))
t = re.sub(r"```.*?```", " ", t, flags=re.S)
t = re.sub(r"`([^`]*)`", r"\1", t)
t = re.sub(r"https?://\S+", " ", t)
t = re.sub(r"(?m)^[ \t]*[-*+][ \t]+", "• ", t)          # viñetas: cada punto en su línea
t = re.sub(r"[#*_>|~\[\]\(\)]", " ", t)
t = re.sub(r"[ \t]+", " ", t)
t = re.sub(r" *\n[ \t\n]*", "\n", t).strip()             # conserva los saltos de línea
if not t: sys.exit(0)
HM = os.path.expanduser("~/.config/hypr/scripts/hablar-mostrar.py")
if not DIRECTO:
    open(os.path.join(R, "asistente-pendiente.txt"), "w").write(t)
    lugar = os.path.basename(cwd.rstrip("/")) or "tu proyecto"
    subprocess.Popen([HM, f"Terminé en {lugar}. ¿Quieres que te lo lea?"], env=dict(os.environ, ASISTENTE_TURNO="1"),
                     start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    sys.exit(0)
subprocess.Popen([HM, t],
                 start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
