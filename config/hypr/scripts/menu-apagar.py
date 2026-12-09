#!/usr/bin/env python3
# Menú de apagado: tamaño fijo, se cierra con clic afuera, Esc o al elegir.
import os, sys, signal, subprocess
import gi
gi.require_version("Gtk", "3.0")
gi.require_version("GtkLayerShell", "0.1")
from gi.repository import Gtk, Gdk, GtkLayerShell

PID = os.path.join(os.environ.get("XDG_RUNTIME_DIR", "/tmp"), "menu-apagar.pid")
try:  # si ya está abierto, cerrarlo (alternar)
    with open(PID) as f: os.kill(int(f.read()), signal.SIGTERM)
    os.remove(PID); sys.exit(0)
except (FileNotFoundError, ProcessLookupError, ValueError): pass
with open(PID, "w") as f: f.write(str(os.getpid()))

P = os.path.expanduser("~/.config/hypr/scripts/powermenu.sh")
OPC = [("\U000F033E", "Bloquear", "lock"), ("\U000F0594", "Suspender", "suspend"),
       ("\U000F0343", "Cerrar sesión", "logout"), ("\U000F0709", "Reiniciar", "reboot"),
       ("\U000F0425", "Apagar", "shutdown")]
CSS = b"""
window { background-color: transparent; }
#caja { background-color: rgba(16, 16, 20, 0.55); border-radius: 14px; padding: 6px; }
button { background: transparent; background-image: none; border: none; box-shadow: none;
         outline: none; border-radius: 10px; padding: 0 12px; min-height: 36px; }
button:hover, button:focus { background-color: rgba(255, 255, 255, 0.12); }
label { color: #f5f5f7; font-family: "Inter"; font-size: 14px; }
.icono { font-family: "Symbols Nerd Font Mono", "Symbols Nerd Font"; font-size: 15px; }
"""

def salir(*_):
    try: os.remove(PID)
    except FileNotFoundError: pass
    Gtk.main_quit()

def elegir(_b, accion):
    salir(); subprocess.Popen([P, accion], start_new_session=True)

signal.signal(signal.SIGTERM, lambda *_: salir())
prov = Gtk.CssProvider(); prov.load_from_data(CSS)
Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), prov, Gtk.STYLE_PROVIDER_PRIORITY_USER)

win = Gtk.Window()
vis = win.get_screen().get_rgba_visual()
if vis: win.set_visual(vis)
win.set_app_paintable(True)
GtkLayerShell.init_for_window(win)
GtkLayerShell.set_namespace(win, "menu-apagar")
GtkLayerShell.set_layer(win, GtkLayerShell.Layer.OVERLAY)
for b in (GtkLayerShell.Edge.TOP, GtkLayerShell.Edge.BOTTOM, GtkLayerShell.Edge.LEFT, GtkLayerShell.Edge.RIGHT):
    GtkLayerShell.set_anchor(win, b, True)
GtkLayerShell.set_exclusive_zone(win, -1)
GtkLayerShell.set_keyboard_mode(win, GtkLayerShell.KeyboardMode.EXCLUSIVE)

caja = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
caja.set_name("caja"); caja.set_size_request(230, -1)
caja.set_halign(Gtk.Align.END); caja.set_valign(Gtk.Align.START)
caja.set_margin_top(38); caja.set_margin_end(10)
primero = None
for icono, texto, accion in OPC:
    fila = Gtk.Box(spacing=12)
    li = Gtk.Label(label=icono); li.get_style_context().add_class("icono"); li.set_size_request(22, -1)
    lt = Gtk.Label(label=texto); lt.set_xalign(0)
    fila.pack_start(li, False, False, 0); fila.pack_start(lt, True, True, 0)
    b = Gtk.Button(); b.add(fila); b.set_relief(Gtk.ReliefStyle.NONE)
    b.connect("clicked", elegir, accion); caja.pack_start(b, False, False, 0)
    primero = primero or b
win.add(caja)

def clic(_w, e):
    a = caja.get_allocation()
    if not (a.x <= e.x <= a.x + a.width and a.y <= e.y <= a.y + a.height): salir()
win.add_events(Gdk.EventMask.BUTTON_PRESS_MASK)
win.connect("button-press-event", clic)
win.connect("key-press-event", lambda _w, e: salir() if e.keyval == Gdk.KEY_Escape else False)
win.connect("destroy", salir)
win.show_all(); primero.grab_focus()
Gtk.main()
