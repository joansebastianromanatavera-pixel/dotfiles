#!/usr/bin/env python3
# Hook "Stop" de Claude Code: limpia la respuesta y la muestra + lee en voz alta.
import json, os, re, sys, subprocess
if os.path.exists(os.path.expanduser("~/.config/claude-voz-off")): sys.exit(0)
if os.path.exists(os.path.join(os.environ.get("XDG_RUNTIME_DIR", "/tmp"), "modo-silencio")): sys.exit(0)
try: t = json.load(sys.stdin).get("last_assistant_message") or ""
except Exception: sys.exit(0)
t = re.sub(r"```.*?```", " ", t, flags=re.S)
t = re.sub(r"`[^`]*`", " ", t)
t = re.sub(r"https?://\S+", " ", t)
t = re.sub(r"[#*_>|~\[\]\(\)]", " ", t)
t = re.sub(r"\s+", " ", t).strip()
if not t: sys.exit(0)
if len(t) > 500:
    corte = t[:500]; t = corte[:corte.rfind(". ") + 1] or corte
subprocess.Popen([os.path.expanduser("~/.config/hypr/scripts/hablar-mostrar.py"), t],
                 start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
