#!/usr/bin/env python3
# Borde de luz blanca tipo neón alrededor de la pantalla mientras Claude trabaja en segundo plano.
# Dos destellos recorren el borde; no ocupa espacio ni bloquea clics. Se apaga suave con SIGTERM.
import os, sys, time, signal
import gi
gi.require_version("Gtk", "3.0")
gi.require_version("GtkLayerShell", "0.1")
from gi.repository import Gtk, Gdk, GLib, GtkLayerShell
import cairo
import math
GROSOR = 30          # px de luz hacia dentro de la pantalla
VUELTA = 4.5         # segundos que tarda la luz en dar la vuelta

def brillo(s, P, t):
    c1 = (t / VUELTA % 1) * P; c2 = (c1 + P / 2) % P
    def cometa(c, sig):
        d = abs(s - c); d = min(d, P - d); return math.exp(-(d / sig) ** 2)
    base = 0.38 + 0.10 * math.sin(t * 1.7)
    return min(1.0, base + 0.95 * cometa(c1, 300) + 0.55 * cometa(c2, 200))

def pintar(cairo, cr, lado, w, h, W, H, t, nivel):
    P = 2 * (W + H); horiz = lado in ("arriba", "abajo"); largo = w if horiz else h
    g = cairo.LinearGradient(0, 0, w, 0) if horiz else cairo.LinearGradient(0, 0, 0, h)
    n = max(2, int(largo / 30))
    for i in range(n + 1):
        f = i / n; p = f * largo
        s = {"arriba": p, "derecha": W + p, "abajo": W + H + (W - p), "izquierda": 2 * W + H + (H - p)}[lado]
        g.add_color_stop_rgba(f, 1, 1, 1, brillo(s % P, P, t) * nivel)
    m = {"arriba": (0, 0, 0, h), "abajo": (0, h, 0, 0), "izquierda": (0, 0, w, 0), "derecha": (w, 0, 0, 0)}[lado]
    m = cairo.LinearGradient(*m)
    for f, a in ((0, 1), (0.05, 1), (0.14, 0.62), (0.40, 0.22), (1, 0)): m.add_color_stop_rgba(f, 0, 0, 0, a)
    cr.set_source(g); cr.mask(m)

def _principal():
    d = Gdk.Display.get_default()
    for i in range(d.get_n_monitors()):
        m = d.get_monitor(i); g = m.get_geometry()
        if g.x == 0 and g.y == 0: return m
    return d.get_monitor(0)
PIDF = os.path.join(os.environ.get("XDG_RUNTIME_DIR", "/tmp"), "borde-claude.pid")
with open(PIDF, "w") as f: f.write(str(os.getpid()))
geo = _principal().get_geometry(); W, H = geo.width, geo.height
T0 = time.monotonic(); estado = {"sale": None}
signal.signal(signal.SIGTERM, lambda *_: estado.__setitem__("sale", time.monotonic()))

def nivel():
    ahora = time.monotonic(); v = min(1.0, (ahora - T0) / 0.6)                # aparece suave
    if estado["sale"]: v = min(v, max(0.0, 1 - (ahora - estado["sale"]) / 0.5))  # y se va suave
    return v

E = GtkLayerShell.Edge
anclas = {"arriba": (E.TOP, E.LEFT, E.RIGHT), "abajo": (E.BOTTOM, E.LEFT, E.RIGHT),
          "izquierda": (E.LEFT, E.TOP, E.BOTTOM), "derecha": (E.RIGHT, E.TOP, E.BOTTOM)}
areas = []
for lado, bordes in anclas.items():
    win = Gtk.Window()
    vis = win.get_screen().get_rgba_visual()
    if vis: win.set_visual(vis)
    win.set_app_paintable(True)
    GtkLayerShell.init_for_window(win)
    GtkLayerShell.set_monitor(win, _principal())
    GtkLayerShell.set_namespace(win, "borde-claude")
    GtkLayerShell.set_layer(win, GtkLayerShell.Layer.OVERLAY)
    GtkLayerShell.set_exclusive_zone(win, -1)
    GtkLayerShell.set_keyboard_mode(win, GtkLayerShell.KeyboardMode.NONE)
    for b in bordes: GtkLayerShell.set_anchor(win, b, True)
    horiz = lado in ("arriba", "abajo")
    win.set_size_request(1 if horiz else GROSOR, GROSOR if horiz else 1)
    da = Gtk.DrawingArea()
    def dibujar(w, cr, lado=lado):
        cr.set_operator(cairo.OPERATOR_SOURCE); cr.set_source_rgba(0, 0, 0, 0); cr.paint()
        cr.set_operator(cairo.OPERATOR_OVER)
        pintar(cairo, cr, lado, w.get_allocated_width(), w.get_allocated_height(), W, H, time.monotonic() - T0, nivel())
        return False
    da.connect("draw", dibujar)
    win.add(da); win.show_all()
    try: win.input_shape_combine_region(cairo.Region())    # los clics la atraviesan
    except Exception: pass
    areas.append(da)

def cuadro():
    if estado["sale"] and nivel() <= 0:
        try: os.remove(PIDF)
        except OSError: pass
        Gtk.main_quit(); return False
    for a in areas: a.queue_draw()
    return True
GLib.timeout_add(40, cuadro)                                 # 25 cuadros por segundo
GLib.timeout_add_seconds(7200, lambda: estado.__setitem__("sale", time.monotonic()))  # seguro: máx. 2 horas
Gtk.main()
