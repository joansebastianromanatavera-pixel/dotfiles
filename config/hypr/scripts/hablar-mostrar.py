#!/usr/bin/env python3
# Muestra un panel de vidrio con el texto mientras la voz lo lee; se cierra solo al terminar.
# Uso: hablar-mostrar.py "texto"
import os, sys, signal, subprocess, threading, wave
import gi
gi.require_version("Gtk", "3.0")
gi.require_version("GtkLayerShell", "0.1")
from gi.repository import Gtk, Gdk, GLib, GtkLayerShell

RUN = os.environ.get("XDG_RUNTIME_DIR", "/tmp")
PID = os.path.join(RUN, "claude-voz.pid")
try:                                    # si ya está hablando, lo reemplaza
    with open(PID) as f: os.kill(int(f.read()), signal.SIGTERM)
except (FileNotFoundError, ProcessLookupError, ValueError): pass
with open(PID, "w") as f: f.write(str(os.getpid()))

texto = " ".join(sys.argv[1:]).strip()
if not texto: sys.exit(0)
P = os.path.expanduser("~/.local/share/piper")
WAV = os.path.join(RUN, "claude-voz.wav")
MP3 = os.path.join(RUN, "claude-voz.mp3")
EDGE = os.path.expanduser("~/.local/bin/edge-tts")
# Voz principal (en línea) y velocidad. Cambiar aquí si quieres otra.
VOZ, VELOCIDAD = "es-CO-SalomeNeural", "+10%"

CSS = b"""
window { background-color: transparent; }
#panel { background-color: rgba(16, 16, 20, 0.55); border-radius: 16px; padding: 16px 20px; }
#quien { color: rgba(245, 245, 247, 0.55); font-family: "Inter"; font-size: 12px; font-weight: 600; }
#texto { color: #f5f5f7; font-family: "Inter"; font-size: 15px; }
"""
prov = Gtk.CssProvider(); prov.load_from_data(CSS)
Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), prov, Gtk.STYLE_PROVIDER_PRIORITY_USER)
win = Gtk.Window()
vis = win.get_screen().get_rgba_visual()
if vis: win.set_visual(vis)
win.set_app_paintable(True)
GtkLayerShell.init_for_window(win)
GtkLayerShell.set_namespace(win, "subtitulos")
GtkLayerShell.set_layer(win, GtkLayerShell.Layer.OVERLAY)
GtkLayerShell.set_anchor(win, GtkLayerShell.Edge.TOP, True)
GtkLayerShell.set_margin(win, GtkLayerShell.Edge.TOP, 34)
GtkLayerShell.set_exclusive_zone(win, -1)
GtkLayerShell.set_keyboard_mode(win, GtkLayerShell.KeyboardMode.NONE)

panel = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6); panel.set_name("panel")
panel.set_size_request(560, -1)
quien = Gtk.Label(label="Claude", xalign=0); quien.set_name("quien")
lbl = Gtk.Label(xalign=0); lbl.set_name("texto"); lbl.set_line_wrap(True); lbl.set_max_width_chars(60)
lbl.set_use_markup(True)
panel.pack_start(quien, False, False, 0); panel.pack_start(lbl, False, False, 0)
win.add(panel)

palabras = texto.split()
estado = {"n": 0, "player": None}

def salir(*_):
    if estado["player"] and estado["player"].poll() is None: estado["player"].terminate()
    try:
        with open(PID) as f:
            if f.read().strip() == str(os.getpid()): os.remove(PID)
    except FileNotFoundError: pass
    Gtk.main_quit()
signal.signal(signal.SIGTERM, lambda *_: GLib.idle_add(salir))

def pintar():
    n = estado["n"]
    dicho = GLib.markup_escape_text(" ".join(palabras[:n]))
    resto = GLib.markup_escape_text(" ".join(palabras[n:]))
    lbl.set_markup(f'{dicho} <span alpha="40%">{resto}</span>' if resto else dicho)

def avanzar():
    estado["n"] += 1; pintar()
    return estado["n"] < len(palabras)

def iniciar_audio(archivo, dur):
    paso = max(60, int(dur * 1000 / max(1, len(palabras))))
    GLib.timeout_add(paso, avanzar)
    estado["player"] = subprocess.Popen(["pw-play", archivo], stderr=subprocess.DEVNULL)
    def esperar():
        if estado["player"].wait() != 0 and archivo.endswith(".mp3"):     # sin soporte mp3: ffplay
            estado["player"] = subprocess.Popen(["ffplay", "-nodisp", "-autoexit", "-loglevel", "quiet", archivo])
            estado["player"].wait()
        GLib.timeout_add(900, salir)
    threading.Thread(target=esperar, daemon=True).start()
    return False

def duracion_mp3(f):
    r = subprocess.run(["ffprobe", "-v", "quiet", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                       capture_output=True, text=True)
    try: return float(r.stdout.strip())
    except ValueError: return len(palabras) / 2.9                      # estimado si no hay ffprobe

def generar():
    # 1) Voz en línea (Salomé). 2) Si falla o no hay internet, voz local Piper.
    if os.path.exists(EDGE):
        try:
            r = subprocess.run([EDGE, "--voice", VOZ, f"--rate={VELOCIDAD}", "--text", texto, "--write-media", MP3],
                               capture_output=True, timeout=15)
            if r.returncode == 0 and os.path.getsize(MP3) > 0:
                GLib.idle_add(iniciar_audio, MP3, duracion_mp3(MP3)); return
        except (subprocess.TimeoutExpired, OSError): pass
    r = subprocess.run([f"{P}/piper/piper", "--model", f"{P}/voz.onnx", "--output_file", WAV],
                       input=texto, text=True, capture_output=True)
    if r.returncode != 0 or not os.path.exists(WAV): GLib.idle_add(salir); return
    with wave.open(WAV) as w: dur = w.getnframes() / w.getframerate()
    GLib.idle_add(iniciar_audio, WAV, dur)

pintar(); win.show_all()
threading.Thread(target=generar, daemon=True).start()
Gtk.main()
