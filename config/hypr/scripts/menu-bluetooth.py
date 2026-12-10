#!/usr/bin/env python3
# Menú de Bluetooth: interruptor, dispositivos, conectar/desconectar/emparejar. Se cierra con clic afuera o Esc.
import os, re, sys, signal, subprocess, threading
import gi
gi.require_version("Gtk", "3.0")
gi.require_version("GtkLayerShell", "0.1")
from gi.repository import Gtk, Gdk, GLib, GtkLayerShell

PID = os.path.join(os.environ.get("XDG_RUNTIME_DIR", "/tmp"), "menu-bluetooth.pid")
try:
    with open(PID) as f: os.kill(int(f.read()), signal.SIGTERM)
    os.remove(PID); sys.exit(0)
except (FileNotFoundError, ProcessLookupError, ValueError): pass
with open(PID, "w") as f: f.write(str(os.getpid()))

CSS = b"""
window { background-color: transparent; }
#caja { background-color: rgba(16, 16, 20, 0.55); border-radius: 14px; padding: 8px; }
label { color: #f5f5f7; font-family: "Inter"; font-size: 14px; }
.titulo { font-weight: 700; font-size: 15px; }
.seccion { color: rgba(245, 245, 247, 0.55); font-size: 12px; font-weight: 600; }
.tenue { color: rgba(245, 245, 247, 0.55); font-size: 12px; }
.error { color: #ff8a8a; font-size: 12px; }
.icono { font-family: "Symbols Nerd Font Mono", "Symbols Nerd Font"; font-size: 15px; }
.mini { font-family: "Symbols Nerd Font Mono", "Symbols Nerd Font"; font-size: 12px; color: rgba(245,245,247,0.6); }
button { background: transparent; background-image: none; border: none; box-shadow: none;
         outline: none; border-radius: 10px; padding: 0 10px; min-height: 36px; }
button:hover, button:focus { background-color: rgba(255, 255, 255, 0.12); }
button.activa { background-color: rgba(255, 255, 255, 0.16); }
switch { background-color: rgba(255,255,255,0.18); border: none; border-radius: 999px; box-shadow: none; }
switch:checked { background-color: #0a84ff; }
switch slider { background-color: #ffffff; border: none; border-radius: 999px; box-shadow: none; min-width: 20px; min-height: 20px; }
separator { background-color: rgba(255, 255, 255, 0.10); min-height: 1px; margin: 6px 4px; }
scrolledwindow, viewport { background: transparent; border: none; }
"""
ICONOS = {"audio-headphones": "\U000F02CB", "audio-headset": "\U000F02CE", "audio-card": "\U000F04C3",
          "input-mouse": "\U000F037D", "input-keyboard": "\U000F030C", "phone": "\U000F011C",
          "input-gaming": "\U000F0297", "computer": "\U000F0322", "video-display": "\U000F0502",
          "printer": "\U000F042A"}
BT, CHECK = "\U000F00AF", "\U000F012C"
ES_MAC = re.compile(r"^([0-9A-F]{2}[:-]){5}[0-9A-F]{2}$", re.I)

def bt(*args, timeout=25):
    try:
        r = subprocess.run(["bluetoothctl", *args], capture_output=True, text=True, timeout=timeout)
        return r.returncode, r.stdout, r.stderr
    except subprocess.TimeoutExpired:
        return 1, "", "timeout"

def encendido():
    return "Powered: yes" in bt("show")[1]

def lista(filtro=None):
    _, out, _ = bt("devices", *( [filtro] if filtro else [] ))
    d = {}
    for l in out.splitlines():
        p = l.split(" ", 2)
        if len(p) == 3 and p[0] == "Device": d[p[1]] = p[2]
    return d

def leer():
    todos, empar, conect = lista(), lista("Paired"), lista("Connected")
    disp = []
    for mac, nombre in todos.items():
        if ES_MAC.match(nombre.strip()): continue          # sin nombre: se omite
        info = bt("info", mac, timeout=5)[1]
        m = re.search(r"Icon: (\S+)", info)
        disp.append({"mac": mac, "nombre": nombre, "icono": ICONOS.get(m.group(1) if m else "", BT),
                     "emparejado": mac in empar, "conectado": mac in conect})
    disp.sort(key=lambda x: (not x["conectado"], not x["emparejado"], x["nombre"].lower()))
    return disp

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
GtkLayerShell.set_namespace(win, "menu-bluetooth")
GtkLayerShell.set_layer(win, GtkLayerShell.Layer.OVERLAY)
for b in (GtkLayerShell.Edge.TOP, GtkLayerShell.Edge.BOTTOM, GtkLayerShell.Edge.LEFT, GtkLayerShell.Edge.RIGHT):
    GtkLayerShell.set_anchor(win, b, True)
GtkLayerShell.set_exclusive_zone(win, -1)
GtkLayerShell.set_keyboard_mode(win, GtkLayerShell.KeyboardMode.EXCLUSIVE)

caja = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
caja.set_name("caja"); caja.set_size_request(300, -1)
caja.set_halign(Gtk.Align.END); caja.set_valign(Gtk.Align.START)
caja.set_margin_top(34); caja.set_margin_end(12)

cab = Gtk.Box(spacing=8); cab.set_margin_start(8); cab.set_margin_end(12); cab.set_margin_top(34)
tit = Gtk.Label(label="Bluetooth", xalign=0); tit.get_style_context().add_class("titulo")
interruptor = Gtk.Switch(); interruptor.set_valign(Gtk.Align.CENTER)
cab.pack_start(tit, True, True, 0); cab.pack_end(interruptor, False, False, 0)
caja.pack_start(cab, False, False, 0)
caja.pack_start(Gtk.Separator(), False, False, 0)

estado = Gtk.Label(label="", xalign=0); estado.get_style_context().add_class("tenue")
estado.set_margin_start(10); estado.set_margin_bottom(4)
caja.pack_start(estado, False, False, 0)

lista_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
scroll = Gtk.ScrolledWindow(); scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
scroll.set_propagate_natural_height(True); scroll.set_max_content_height(380)
scroll.add(lista_box); caja.pack_start(scroll, False, False, 0)

caja.pack_start(Gtk.Separator(), False, False, 0)
ajustes = Gtk.Button(); ajustes.add(Gtk.Label(label="Configuración de Bluetooth…", xalign=0))
caja.pack_start(ajustes, False, False, 0)
win.add(caja)

buscando = {"activo": False}

def en_hilo(fn, *a, al_terminar=None):
    def h():
        res = fn(*a)
        if al_terminar: GLib.idle_add(al_terminar, res)
    threading.Thread(target=h, daemon=True).start()

def limpiar():
    for h in lista_box.get_children(): lista_box.remove(h)

def seccion(texto):
    l = Gtk.Label(label=texto, xalign=0); l.get_style_context().add_class("seccion")
    l.set_margin_start(10); l.set_margin_top(34); l.set_margin_bottom(2); return l

def pintar(disp):
    limpiar()
    if not interruptor.get_active():
        estado.set_text("Bluetooth apagado"); estado.show(); return
    mios = [d for d in disp if d["emparejado"]]
    otros = [d for d in disp if not d["emparejado"]]
    if mios:
        lista_box.pack_start(seccion("Mis dispositivos"), False, False, 0)
        for d in mios: lista_box.pack_start(fila(d), False, False, 0)
    if otros:
        lista_box.pack_start(seccion("Otros dispositivos"), False, False, 0)
        for d in otros: lista_box.pack_start(fila(d), False, False, 0)
    if buscando["activo"]: estado.set_text("Buscando dispositivos…"); estado.show()
    elif not disp: estado.set_text("No hay dispositivos cerca"); estado.show()
    else: estado.hide()
    lista_box.show_all()

def fila(d):
    cont = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
    b = Gtk.Button()
    if d["conectado"]: b.get_style_context().add_class("activa")
    h = Gtk.Box(spacing=10)
    i = Gtk.Label(label=d["icono"]); i.get_style_context().add_class("icono"); i.set_size_request(20, -1)
    n = Gtk.Label(label=d["nombre"], xalign=0); n.set_ellipsize(3)
    h.pack_start(i, False, False, 0); h.pack_start(n, True, True, 0)
    if d["conectado"]:
        c = Gtk.Label(label=CHECK); c.get_style_context().add_class("mini"); h.pack_end(c, False, False, 0)
    b.add(h); cont.pack_start(b, False, False, 0)
    msg = Gtk.Label(xalign=0); msg.get_style_context().add_class("tenue"); msg.set_margin_start(10)
    cont.pack_start(msg, False, False, 0)
    b.connect("clicked", lambda _b: accion(d, msg))
    return cont

def accion(d, msg):
    msg.get_style_context().remove_class("error"); msg.show()
    if d["conectado"]:
        msg.set_text("Desconectando…")
        fn = lambda: bt("disconnect", d["mac"])
    elif d["emparejado"]:
        msg.set_text("Conectando…")
        fn = lambda: bt("connect", d["mac"])
    else:
        msg.set_text("Emparejando…")
        def fn():
            r = bt("--agent", "NoInputNoOutput", "pair", d["mac"], timeout=40)
            if "Pairing successful" not in r[1] and "AlreadyExists" not in r[1] + r[2]: return 1, r[1], r[2]
            bt("trust", d["mac"]); return bt("connect", d["mac"])
    def fin(res):
        code, out, err = res
        ok = code == 0 and "Failed" not in out and "not available" not in out
        if ok:
            msg.set_text("Listo"); en_hilo(leer, al_terminar=pintar)
        else:
            msg.get_style_context().add_class("error")
            msg.set_text("No se pudo. Si pide un código, usa Configuración de Bluetooth…" if not d["emparejado"] else "No se pudo conectar. ¿Está encendido y cerca?")
    en_hilo(fn, al_terminar=fin)

def buscar():
    buscando["activo"] = True
    estado.set_text("Buscando dispositivos…"); estado.show()
    def escanear(): bt("--timeout", "12", "scan", "on", timeout=20)
    def terminado(_):
        buscando["activo"] = False; en_hilo(leer, al_terminar=pintar)
    en_hilo(escanear, al_terminar=terminado)
    def refrescar():
        if buscando["activo"] and interruptor.get_active():
            en_hilo(leer, al_terminar=pintar); return True
        return False
    GLib.timeout_add(3000, refrescar)

def cambio(sw, _p):
    if sw.get_active():
        subprocess.run(["rfkill", "unblock", "bluetooth"], capture_output=True)
        bt("power", "on"); GLib.timeout_add(800, lambda: (en_hilo(leer, al_terminar=pintar), buscar(), False)[2])
    else:
        bt("power", "off"); pintar([])

interruptor.set_active(encendido())
interruptor.connect("notify::active", cambio)

def abrir_ajustes(_b):
    salir(); subprocess.Popen(["blueman-manager"], start_new_session=True)
ajustes.connect("clicked", abrir_ajustes)

def clic(_w, e):
    a = caja.get_allocation()
    if not (a.x <= e.x <= a.x + a.width and a.y <= e.y <= a.y + a.height): salir()
win.add_events(Gdk.EventMask.BUTTON_PRESS_MASK)
win.connect("button-press-event", clic)
win.connect("key-press-event", lambda _w, e: salir() if e.keyval == Gdk.KEY_Escape else False)
win.connect("destroy", salir)
win.show_all(); estado.hide()

if interruptor.get_active():
    en_hilo(leer, al_terminar=pintar); buscar()
else:
    pintar([])
Gtk.main()
