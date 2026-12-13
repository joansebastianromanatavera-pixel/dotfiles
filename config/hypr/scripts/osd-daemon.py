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
def _principal():
    d = Gdk.Display.get_default()
    for i in range(d.get_n_monitors()):
        m = d.get_monitor(i); g = m.get_geometry()
        if g.x == 0 and g.y == 0: return m
    return d.get_monitor(0)
win = Gtk.Window()
vis = win.get_screen().get_rgba_visual()
if vis: win.set_visual(vis)
win.set_app_paintable(True)
GtkLayerShell.init_for_window(win)
GtkLayerShell.set_monitor(win, _principal())
GtkLayerShell.set_namespace(win, "osd")
GtkLayerShell.set_layer(win, GtkLayerShell.Layer.OVERLAY)
GtkLayerShell.set_anchor(win, GtkLayerShell.Edge.TOP, True)
GtkLayerShell.set_anchor(win, GtkLayerShell.Edge.RIGHT, True)
GtkLayerShell.set_margin(win, GtkLayerShell.Edge.TOP, 34)
GtkLayerShell.set_margin(win, GtkLayerShell.Edge.RIGHT, 12)
GtkLayerShell.set_keyboard_mode(win, GtkLayerShell.KeyboardMode.NONE)
try: MT = GtkLayerShell.get_margin(win, GtkLayerShell.Edge.TOP)
except Exception: MT = 38
try:
    import json as _j, subprocess as _sp
    RAD = int(_j.loads(_sp.run(["hyprctl", "getoption", "decoration:rounding", "-j"], capture_output=True, text=True, timeout=2).stdout).get("int", 14))
except Exception: RAD = 14
p2 = Gtk.CssProvider(); p2.load_from_data(("#osd.isla { border-radius: %dpx; padding: 12px 20px; }" % RAD).encode())
Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), p2, Gtk.STYLE_PROVIDER_PRIORITY_USER + 1)
GtkLayerShell.set_exclusive_zone(win, -1)

caja = Gtk.Box(spacing=12); caja.set_name("osd"); caja.set_size_request(240, -1)
icono = Gtk.Label(); icono.get_style_context().add_class("icono"); icono.set_size_request(22, -1)
texto = Gtk.Label(xalign=0); texto.set_line_wrap(True); texto.set_max_width_chars(38)
barra = Gtk.ProgressBar(); barra.set_valign(Gtk.Align.CENTER); barra.set_hexpand(True)
caja.pack_start(icono, False, False, 0); caja.pack_start(texto, True, True, 0); caja.pack_start(barra, True, True, 0)
win.add(caja)

# ---- Luz neón de la isla (escuchando: sigue tu voz · pensando: destellos que dan la vuelta) ----
import math as _m, time as _t
L = {"modo": None, "obj": 0.0, "nivel": 0.0, "aparece": 0.0, "fase": 0.0, "t": _t.monotonic(), "timer": None, "clave": None, "pts": []}
_HALO = ((26, 0.10), (14, 0.22), (6, 0.45))

def _perimetro(x, y, w, h, r, paso=5.0):
    r = max(0.0, min(r, w / 2, h / 2)); pts = []
    for t in (("l", x + r, y, x + w - r, y), ("a", x + w - r, y + r, -_m.pi / 2, 0), ("l", x + w, y + r, x + w, y + h - r),
              ("a", x + w - r, y + h - r, 0, _m.pi / 2), ("l", x + w - r, y + h, x + r, y + h), ("a", x + r, y + h - r, _m.pi / 2, _m.pi),
              ("l", x, y + h - r, x, y + r), ("a", x + r, y + r, _m.pi, 1.5 * _m.pi)):
        if t[0] == "l":
            _, x0, y0, x1, y1 = t; n = max(1, int(_m.hypot(x1 - x0, y1 - y0) / paso))
            pts += [(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n) for k in range(n)]
        else:
            _, cx, cy, a0, a1 = t; n = max(1, int(r * (a1 - a0) / paso))
            pts += [(cx + r * _m.cos(a0 + (a1 - a0) * k / n), cy + r * _m.sin(a0 + (a1 - a0) * k / n)) for k in range(n)]
    return pts

def _luz(f, fase, t):
    c1 = fase % 1; c2 = (c1 + 0.5) % 1
    def cometa(c, sig):
        d = abs(f - c); d = min(d, 1 - d); return _m.exp(-(d / sig) ** 2)
    return min(1.0, 0.30 + 0.10 * _m.sin(t * 1.7) + 0.90 * cometa(c1, 0.07) + 0.50 * cometa(c2, 0.05))

def _camino(cr, x, y, w, h, r):
    r = max(0.0, min(r, w / 2, h / 2)); cr.new_path()
    cr.arc(x + w - r, y + r, r, -_m.pi / 2, 0); cr.arc(x + w - r, y + h - r, r, 0, _m.pi / 2)
    cr.arc(x + r, y + h - r, r, _m.pi / 2, _m.pi); cr.arc(x + r, y + r, r, _m.pi, 1.5 * _m.pi); cr.close_path()

def _dibujar_luz(cr, nucleo):
    if not nucleo:
        cr.set_operator(0); cr.set_source_rgba(0, 0, 0, 0); cr.paint(); cr.set_operator(2)
    if not L["modo"]: return
    a = caja.get_allocation()
    if a.width < 10: return
    t = _t.monotonic(); v = (0.20 + 0.80 * L["nivel"]) * L["aparece"]
    x, y, w, h = a.x + 0.5, a.y + 0.5, a.width - 1, a.height - 1
    if not nucleo:
        _camino(cr, x, y, w, h, RAD); base = 0.75 + 0.25 * _m.sin(t * 1.7)
        for ancho, k in _HALO:
            cr.set_line_width(ancho); cr.set_source_rgba(1, 1, 1, min(1.0, k * v * base)); cr.stroke_preserve()
        cr.new_path(); return
    if L["clave"] != (a.x, a.y, a.width, a.height):
        L["clave"] = (a.x, a.y, a.width, a.height); L["pts"] = _perimetro(x, y, w, h, RAD)
    pts = L["pts"]; n = len(pts); cr.set_line_width(1.6); cr.set_line_cap(0)
    for i in range(n):
        b = min(1.0, _luz(i / n, L["fase"], t) * v)
        if b < 0.02: continue
        x0, y0 = pts[i]; x1, y1 = pts[(i + 1) % n]
        cr.set_source_rgba(1, 1, 1, b); cr.move_to(x0, y0); cr.line_to(x1, y1); cr.stroke()

win.connect("draw", lambda w, cr: _dibujar_luz(cr, False) or False)
win.connect_after("draw", lambda w, cr: _dibujar_luz(cr, True) or False)

def _tick():
    if not L["modo"] or not win.get_visible():
        L["timer"] = None; L["aparece"] = 0.0; return False
    ahora = _t.monotonic(); dt = ahora - L["t"]; L["t"] = ahora
    if L["modo"] == "piensa": obj, vel = 0.40 + 0.15 * _m.sin(ahora * 2.4), 0.55
    else: obj, vel = L["obj"], 0.25 + 1.4 * L["nivel"]
    L["nivel"] += (obj - L["nivel"]) * (0.55 if obj > L["nivel"] else 0.18)
    L["obj"] *= 0.90                                   # baja sola si dejas de hablar
    L["fase"] += dt * vel / 2.8; L["aparece"] = min(1.0, L["aparece"] + 0.08)
    win.queue_draw(); return True

def luz_modo(isla, ico):
    L["modo"] = ("escucha" if ico == "\U000F036C" else "piensa" if ico == "\U000F0674" else None) if isla else None
    m = 40 if isla else 0
    caja.set_margin_start(m); caja.set_margin_end(m); caja.set_margin_bottom(m); caja.set_margin_top(6 if isla else 0)
    if L["modo"] and not L["timer"]: L["t"] = _t.monotonic(); L["timer"] = GLib.timeout_add(33, _tick)
ocultar = {"id": None}

def esconder():
    ocultar["id"] = None; win.hide(); return False

def mostrar(ico, valor=None, msg=None, fijo=False, dur=1400, isla=False):
    GtkLayerShell.set_anchor(win, GtkLayerShell.Edge.RIGHT, not isla)
    GtkLayerShell.set_margin(win, GtkLayerShell.Edge.TOP, 0 if isla else MT); luz_modo(isla, ico)
    sc = caja.get_style_context(); (sc.add_class if isla else sc.remove_class)("isla")
    icono.set_text(ico)
    caja.show_all()
    if valor is None:
        barra.hide(); texto.set_text(msg or "")
    else:
        texto.hide(); barra.set_fraction(max(0, min(100, valor)) / 100)
    if not win.get_visible(): win.show()
    if ocultar["id"]: GLib.source_remove(ocultar["id"])
    ocultar["id"] = None if fijo else GLib.timeout_add(dur, esconder)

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
    elif p[0] == "nivel":
        try: L["obj"] = max(L["obj"], float(p[1]))
        except (IndexError, ValueError): pass
    elif p[0] in ("escuchando", "pensando", "aviso", "ocultar"):
        resto = linea.split(None, 1)[1] if len(p) > 1 else ""
        if p[0] == "ocultar": esconder()
        elif p[0] == "escuchando": mostrar("󰍬", None, "Escuchando…", fijo=True, isla=True)
        elif p[0] == "pensando": mostrar("󰙴", None, resto or "Pensando…", fijo=True, isla=True)
        else: mostrar("󰗖", None, resto, dur=2500, isla=True)
    elif p[0] == "mic":
        on = len(p) > 1 and p[1] == "on"
        mostrar("\U000F036C" if on else "\U000F036D", None, "Micrófono activado" if on else "Micrófono apagado")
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
