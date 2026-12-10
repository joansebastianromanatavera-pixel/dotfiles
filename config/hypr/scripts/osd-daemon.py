#!/usr/bin/env python3
# OSD estilo Apple: cápsula oscura con ícono y barra fina. Recibe órdenes por $XDG_RUNTIME_DIR/osd.fifo
#   vol N | mute | brillo N | silencio on | silencio off
import os, sys, signal
import gi
gi.require_version("Gtk", "3.0")
gi.require_version("GtkLayerShell", "0.1")
from gi.repository import Gtk, Gdk, GLib, GtkLayerShell

RUN = os.environ.get("XDG_RUNTIME_DIR", "/tmp")
FIFO, PID = os.path.join(RUN, "osd.fifo"), os.path.join(RUN, "osd-daemon.pid")
try:
    with open(PID) as f: os.kill(int(f.read()), 0)
    sys.exit(0)                                   # ya hay uno corriendo
except (FileNotFoundError, ProcessLookupError, ValueError): pass
with open(PID, "w") as f: f.write(str(os.getpid()))
if not os.path.exists(FIFO): os.mkfifo(FIFO, 0o600)

CSS = b"""
window { background-color: transparent; }
#osd { background-color: rgba(16, 16, 20, 0.55); border-radius: 14px; padding: 12px 16px; }
label { color: #f5f5f7; font-family: "Inter"; font-size: 14px; font-weight: 600; }
.icono { font-family: "Symbols Nerd Font Mono", "Symbols Nerd Font"; font-size: 17px; font-weight: 400; }
progressbar trough { background-color: rgba(255, 255, 255, 0.18); border: none; border-radius: 999px; min-height: 4px; }
progressbar progress { background-color: #f5f5f7; border: none; border-radius: 999px; min-height: 4px; }
"""
VOL = ["\U000F0581", "\U000F057F", "\U000F0580", "\U000F057E"]
SOL = ["\U000F00DE", "\U000F00DF", "\U000F00E0"]
LUNA, CAMPANA = "\U000F0F65", "\U000F009C"

prov = Gtk.CssProvider(); prov.load_from_data(CSS)
Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), prov, Gtk.STYLE_PROVIDER_PRIORITY_USER)
win = Gtk.Window()
vis = win.get_screen().get_rgba_visual()
if vis: win.set_visual(vis)
win.set_app_paintable(True)
GtkLayerShell.init_for_window(win)
GtkLayerShell.set_namespace(win, "osd")
GtkLayerShell.set_layer(win, GtkLayerShell.Layer.OVERLAY)
GtkLayerShell.set_anchor(win, GtkLayerShell.Edge.TOP, True)
GtkLayerShell.set_anchor(win, GtkLayerShell.Edge.RIGHT, True)
GtkLayerShell.set_margin(win, GtkLayerShell.Edge.TOP, 34)
GtkLayerShell.set_margin(win, GtkLayerShell.Edge.RIGHT, 12)
GtkLayerShell.set_keyboard_mode(win, GtkLayerShell.KeyboardMode.NONE)
GtkLayerShell.set_exclusive_zone(win, -1)

caja = Gtk.Box(spacing=12); caja.set_name("osd"); caja.set_size_request(240, -1)
icono = Gtk.Label(); icono.get_style_context().add_class("icono"); icono.set_size_request(22, -1)
texto = Gtk.Label(xalign=0)
barra = Gtk.ProgressBar(); barra.set_valign(Gtk.Align.CENTER); barra.set_hexpand(True)
caja.pack_start(icono, False, False, 0); caja.pack_start(texto, True, True, 0); caja.pack_start(barra, True, True, 0)
win.add(caja)
ocultar = {"id": None}

def esconder():
    ocultar["id"] = None; win.hide(); return False

def mostrar(ico, valor=None, msg=None):
    icono.set_text(ico)
    caja.show_all()
    if valor is None:
        barra.hide(); texto.set_text(msg or "")
    else:
        texto.hide(); barra.set_fraction(max(0, min(100, valor)) / 100)
    if not win.get_visible(): win.show()
    if ocultar["id"]: GLib.source_remove(ocultar["id"])
    ocultar["id"] = GLib.timeout_add(1400, esconder)

def orden(linea):
    p = linea.split()
    if not p: return
    num = lambda: int(float(p[1])) if len(p) > 1 and p[1].replace(".", "", 1).isdigit() else 0
    if p[0] == "vol":
        v = num(); mostrar(VOL[0] if v == 0 else VOL[1] if v < 34 else VOL[2] if v < 67 else VOL[3], v)
    elif p[0] == "mute":
        mostrar(VOL[0], 0)
    elif p[0] == "brillo":
        v = num(); mostrar(SOL[0] if v < 34 else SOL[1] if v < 67 else SOL[2], v)
    elif p[0] == "silencio":
        on = len(p) > 1 and p[1] == "on"
        mostrar(LUNA if on else CAMPANA, None, "Silencio activado" if on else "Sonidos activados")

lectura = os.open(FIFO, os.O_RDONLY | os.O_NONBLOCK)
escritura = os.open(FIFO, os.O_WRONLY)   # mantiene la tubería abierta (evita EOF continuo)
buf = {"b": b""}
def leer(fd, _cond):
    try: datos = os.read(fd, 4096)
    except BlockingIOError: return True
    buf["b"] += datos
    *lineas, buf["b"] = buf["b"].split(b"\n")
    for l in lineas: orden(l.decode(errors="ignore"))
    return True
GLib.io_add_watch(lectura, GLib.PRIORITY_DEFAULT, GLib.IO_IN, leer)

def salir(*_):
    for f in (PID, FIFO):
        try: os.remove(f)
        except FileNotFoundError: pass
    Gtk.main_quit()
signal.signal(signal.SIGTERM, lambda *_: GLib.idle_add(salir))
win.realize(); win.hide()
Gtk.main()
