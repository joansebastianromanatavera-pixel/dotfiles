#!/usr/bin/env python3
# Menú de batería: estado, tiempo restante, consumo y modo de energía. Se cierra con clic afuera o Esc.
import os, re, sys, signal, subprocess, threading
import gi
gi.require_version("Gtk", "3.0")
gi.require_version("GtkLayerShell", "0.1")
from gi.repository import Gtk, Gdk, GLib, GtkLayerShell

PID = os.path.join(os.environ.get("XDG_RUNTIME_DIR", "/tmp"), "menu-bateria.pid")
try:
    with open(PID) as f: os.kill(int(f.read()), signal.SIGTERM)
    os.remove(PID); sys.exit(0)
except (FileNotFoundError, ProcessLookupError, ValueError): pass
with open(PID, "w") as f: f.write(str(os.getpid()))

AUTO = os.path.expanduser("~/.config/ahorro-auto")
CSS = b"""
window { background-color: transparent; }
#caja { background-color: rgba(16, 16, 20, 0.55); border-radius: 14px; padding: 8px; }
label { color: #f5f5f7; font-family: "Inter"; font-size: 14px; }
.titulo { font-weight: 700; font-size: 15px; }
.grande { font-weight: 700; font-size: 26px; }
.seccion { color: rgba(245, 245, 247, 0.55); font-size: 12px; font-weight: 600; }
.tenue { color: rgba(245, 245, 247, 0.6); font-size: 12px; }
.icono { font-family: "Symbols Nerd Font Mono", "Symbols Nerd Font"; font-size: 15px; }
.mini { font-family: "Symbols Nerd Font Mono", "Symbols Nerd Font"; font-size: 12px; color: rgba(245,245,247,0.6); }
button { background: transparent; background-image: none; border: none; box-shadow: none;
         outline: none; border-radius: 10px; padding: 0 10px; min-height: 36px; }
button:hover, button:focus { background-color: rgba(255, 255, 255, 0.12); }
button.activa { background-color: rgba(255, 255, 255, 0.16); }
switch { background-color: rgba(255,255,255,0.18); border: none; border-radius: 999px; box-shadow: none; }
switch:checked { background-color: #30d158; }
switch slider { background-color: #ffffff; border: none; border-radius: 999px; box-shadow: none; min-width: 20px; min-height: 20px; }
progressbar trough { background-color: rgba(255,255,255,0.18); border: none; border-radius: 999px; min-height: 6px; }
progressbar progress { background-color: #ffffff; border: none; border-radius: 999px; min-height: 6px; }
progressbar.baja progress { background-color: #ff6961; }
progressbar.carga progress { background-color: #30d158; }
separator { background-color: rgba(255, 255, 255, 0.10); min-height: 1px; margin: 6px 4px; }
"""
CHECK = "\U000F012C"
MODOS = [("power-saver", "\U000F032A", "Ahorro de batería", "Máxima duración"),
         ("balanced",    "\U000F05D1", "Equilibrado",       "Recomendado"),
         ("performance", "\U000F14DE", "Rendimiento",       "Más potencia, más consumo")]
DBUS = [("org.freedesktop.UPower.PowerProfiles", "/org/freedesktop/UPower/PowerProfiles"),
        ("net.hadess.PowerProfiles", "/net/hadess/PowerProfiles")]

def run(*a, timeout=6):
    try: return subprocess.run(list(a), capture_output=True, text=True, timeout=timeout)
    except Exception as e: return subprocess.CompletedProcess(a, 1, "", str(e))

def perfil():
    for srv, ruta in DBUS:
        r = run("busctl", "get-property", srv, ruta, srv, "ActiveProfile")
        m = re.search(r'"([^"]+)"', r.stdout)
        if r.returncode == 0 and m: return m.group(1)
    return ""

def poner_perfil(p):
    for srv, ruta in DBUS:
        if run("busctl", "set-property", srv, ruta, srv, "ActiveProfile", "s", p).returncode == 0: return True
    return False

def bateria():
    dev = next((l for l in run("upower", "-e").stdout.split() if "BAT" in l.upper()), "")
    info = run("upower", "-i", dev).stdout if dev else ""
    def campo(n):
        m = re.search(rf"^\s*{n}:\s*(.+)$", info, re.M); return m.group(1).strip() if m else ""
    pct = int(float(campo("percentage").rstrip("%") or 0))
    estado = campo("state")
    rate = campo("energy-rate").split()[0] if campo("energy-rate") else ""
    tiempo = campo("time to empty") if estado == "discharging" else campo("time to full")
    return pct, estado, rate, tiempo

def traducir_tiempo(t):
    if not t: return ""
    n, u = (t.split() + [""])[:2]
    try: v = float(n.replace(",", "."))
    except ValueError: return t
    if u.startswith("hour"):
        h = int(v); m = round((v - h) * 60); return f"{h} h {m} min" if m else f"{h} h"
    if u.startswith("minute"): return f"{round(v)} min"
    return t

def salir(*_):
    try: os.remove(PID)
    except FileNotFoundError: pass
    Gtk.main_quit()

signal.signal(signal.SIGTERM, lambda *_: GLib.idle_add(salir))
prov = Gtk.CssProvider(); prov.load_from_data(CSS)
Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), prov, Gtk.STYLE_PROVIDER_PRIORITY_USER)

win = Gtk.Window()
vis = win.get_screen().get_rgba_visual()
if vis: win.set_visual(vis)
win.set_app_paintable(True)
GtkLayerShell.init_for_window(win)
GtkLayerShell.set_namespace(win, "menu-bateria")
GtkLayerShell.set_layer(win, GtkLayerShell.Layer.OVERLAY)
for b in (GtkLayerShell.Edge.TOP, GtkLayerShell.Edge.BOTTOM, GtkLayerShell.Edge.LEFT, GtkLayerShell.Edge.RIGHT):
    GtkLayerShell.set_anchor(win, b, True)
GtkLayerShell.set_exclusive_zone(win, -1)
GtkLayerShell.set_keyboard_mode(win, GtkLayerShell.KeyboardMode.EXCLUSIVE)

caja = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
caja.set_name("caja"); caja.set_size_request(300, -1)
caja.set_halign(Gtk.Align.END); caja.set_valign(Gtk.Align.START)
caja.set_margin_top(34); caja.set_margin_end(12)

tit = Gtk.Label(label="Batería", xalign=0); tit.get_style_context().add_class("titulo")
tit.set_margin_start(8); tit.set_margin_top(34)
caja.pack_start(tit, False, False, 0)

info = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4); info.set_margin_start(10); info.set_margin_end(12); info.set_margin_top(34)
fila_pct = Gtk.Box(spacing=8)
lbl_pct = Gtk.Label(xalign=0); lbl_pct.get_style_context().add_class("grande")
lbl_estado = Gtk.Label(xalign=1); lbl_estado.get_style_context().add_class("tenue"); lbl_estado.set_valign(Gtk.Align.END)
fila_pct.pack_start(lbl_pct, False, False, 0); fila_pct.pack_end(lbl_estado, False, False, 0)
barra = Gtk.ProgressBar()
lbl_detalle = Gtk.Label(xalign=0); lbl_detalle.get_style_context().add_class("tenue")
info.pack_start(fila_pct, False, False, 0); info.pack_start(barra, False, False, 2); info.pack_start(lbl_detalle, False, False, 0)
caja.pack_start(info, False, False, 0)

caja.pack_start(Gtk.Separator(), False, False, 0)
sec = Gtk.Label(label="Modo de energía", xalign=0); sec.get_style_context().add_class("seccion"); sec.set_margin_start(10)
caja.pack_start(sec, False, False, 2)
modos_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
caja.pack_start(modos_box, False, False, 0)

caja.pack_start(Gtk.Separator(), False, False, 0)
fila_auto = Gtk.Box(spacing=8); fila_auto.set_margin_start(10); fila_auto.set_margin_end(12)
txt_auto = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
a1 = Gtk.Label(label="Ahorro automático", xalign=0)
a2 = Gtk.Label(label="Activa el ahorro al bajar del 20 %", xalign=0); a2.get_style_context().add_class("tenue")
txt_auto.pack_start(a1, False, False, 0); txt_auto.pack_start(a2, False, False, 0)
sw_auto = Gtk.Switch(); sw_auto.set_valign(Gtk.Align.CENTER); sw_auto.set_active(os.path.exists(AUTO))
fila_auto.pack_start(txt_auto, True, True, 0); fila_auto.pack_end(sw_auto, False, False, 0)
caja.pack_start(fila_auto, False, False, 4)
win.add(caja)

def cambio_auto(sw, _p):
    if sw.get_active(): open(AUTO, "w").close()
    else:
        try: os.remove(AUTO)
        except FileNotFoundError: pass
sw_auto.connect("notify::active", cambio_auto)

def pintar_modos(actual):
    for h in modos_box.get_children(): modos_box.remove(h)
    for clave, icono, nombre, desc in MODOS:
        b = Gtk.Button()
        if clave == actual: b.get_style_context().add_class("activa")
        h = Gtk.Box(spacing=10)
        i = Gtk.Label(label=icono); i.get_style_context().add_class("icono"); i.set_size_request(20, -1)
        t = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        n = Gtk.Label(label=nombre, xalign=0); d = Gtk.Label(label=desc, xalign=0); d.get_style_context().add_class("tenue")
        t.pack_start(n, False, False, 0); t.pack_start(d, False, False, 0)
        h.pack_start(i, False, False, 0); h.pack_start(t, True, True, 0)
        if clave == actual:
            c = Gtk.Label(label=CHECK); c.get_style_context().add_class("mini"); h.pack_end(c, False, False, 0)
        b.add(h); b.connect("clicked", lambda _b, k=clave: elegir(k))
        modos_box.pack_start(b, False, False, 0)
    modos_box.show_all()

def elegir(clave):
    def hacer():
        poner_perfil(clave)
        try:
            if clave != "power-saver" and os.path.exists(AUTO): open(AUTO + ".manual", "w").close()
        except OSError: pass
        return perfil()
    threading.Thread(target=lambda: GLib.idle_add(pintar_modos, hacer()), daemon=True).start()

def pintar_bateria(datos):
    pct, estado, rate, tiempo = datos
    lbl_pct.set_text(f"{pct} %")
    ctx = barra.get_style_context()
    for c in ("baja", "carga"): ctx.remove_class(c)
    if estado in ("charging", "fully-charged", "pending-charge"): ctx.add_class("carga")
    elif pct <= 20: ctx.add_class("baja")
    barra.set_fraction(pct / 100)
    lbl_estado.set_text({"charging": "Cargando", "discharging": "Con batería", "fully-charged": "Carga completa",
                         "pending-charge": "Conectado"}.get(estado, "Conectado" if estado else ""))
    partes = []
    t = traducir_tiempo(tiempo)
    if t: partes.append(("Quedan " if estado == "discharging" else "Llena en ") + t)
    if rate and estado == "discharging":
        try: partes.append(f"{float(rate.replace(',', '.')):.1f} W")
        except ValueError: pass
    lbl_detalle.set_text("  ·  ".join(partes) if partes else "Calculando…")
    return False

def actualizar():
    threading.Thread(target=lambda: GLib.idle_add(pintar_bateria, bateria()), daemon=True).start()
    return True

def clic(_w, e):
    a = caja.get_allocation()
    if not (a.x <= e.x <= a.x + a.width and a.y <= e.y <= a.y + a.height): salir()
win.add_events(Gdk.EventMask.BUTTON_PRESS_MASK)
win.connect("button-press-event", clic)
win.connect("key-press-event", lambda _w, e: salir() if e.keyval == Gdk.KEY_Escape else False)
win.connect("destroy", salir)

pintar_bateria(bateria()); pintar_modos(perfil())
win.show_all()
GLib.timeout_add_seconds(5, actualizar)
Gtk.main()
