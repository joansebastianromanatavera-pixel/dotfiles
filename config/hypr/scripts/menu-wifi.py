#!/usr/bin/env python3
# Menú de Wi-Fi: lista de redes, contraseña integrada, interruptor. Se cierra con clic afuera o Esc.
import os, sys, signal, subprocess, threading
import gi
gi.require_version("Gtk", "3.0")
gi.require_version("GtkLayerShell", "0.1")
from gi.repository import Gtk, Gdk, GLib, GtkLayerShell

PID = os.path.join(os.environ.get("XDG_RUNTIME_DIR", "/tmp"), "menu-wifi.pid")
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
.tenue { color: rgba(245, 245, 247, 0.55); font-size: 12px; }
.error { color: #ff8a8a; font-size: 12px; }
.icono { font-family: "Symbols Nerd Font Mono", "Symbols Nerd Font"; font-size: 15px; }
.mini { font-family: "Symbols Nerd Font Mono", "Symbols Nerd Font"; font-size: 12px; color: rgba(245,245,247,0.6); }
button { background: transparent; background-image: none; border: none; box-shadow: none;
         outline: none; border-radius: 10px; padding: 0 10px; min-height: 36px; }
button:hover, button:focus { background-color: rgba(255, 255, 255, 0.12); }
button.activa { background-color: rgba(255, 255, 255, 0.16); }
entry { background-color: rgba(255, 255, 255, 0.10); background-image: none; color: #f5f5f7;
        caret-color: #ffffff; border: none; box-shadow: none; outline: none; border-radius: 9px;
        padding: 6px 10px; min-height: 30px; font-family: "Inter"; font-size: 14px; }
switch { background-color: rgba(255,255,255,0.18); border: none; border-radius: 999px; box-shadow: none; }
switch:checked { background-color: #0a84ff; }
switch slider { background-color: #ffffff; border: none; border-radius: 999px; box-shadow: none; min-width: 20px; min-height: 20px; }
separator { background-color: rgba(255, 255, 255, 0.10); min-height: 1px; margin: 6px 4px; }
scrolledwindow, viewport { background: transparent; border: none; }
"""
SEÑAL = ["\U000F091F", "\U000F0922", "\U000F0925", "\U000F0928"]
CANDADO, CHECK = "\U000F033E", "\U000F012C"

def nm(*args, timeout=30):
    r = subprocess.run(["nmcli", *args], capture_output=True, text=True, timeout=timeout)
    return r.returncode, r.stdout, r.stderr

def partir(linea):  # separa campos terse de nmcli respetando "\:"
    campos, actual, esc = [], "", False
    for ch in linea:
        if esc: actual += ch; esc = False
        elif ch == "\\": esc = True
        elif ch == ":": campos.append(actual); actual = ""
        else: actual += ch
    campos.append(actual); return campos

def leer_redes(rescan):
    _, out, _ = nm("-t", "-f", "IN-USE,SSID,SIGNAL,SECURITY", "device", "wifi", "list",
                   "--rescan", "yes" if rescan else "no")
    redes = {}
    for l in out.splitlines():
        c = partir(l)
        if len(c) < 4 or not c[1]: continue
        uso, ssid, señal, seg = c[0] == "*", c[1], int(c[2] or 0), c[3]
        if ssid not in redes or señal > redes[ssid]["señal"] or uso:
            redes[ssid] = {"ssid": ssid, "señal": señal, "segura": seg not in ("", "--"), "uso": uso or redes.get(ssid, {}).get("uso", False)}
    _, out, _ = nm("-t", "-f", "NAME,TYPE", "connection", "show")
    conocidas = {partir(l)[0] for l in out.splitlines() if "wireless" in l}
    lista = sorted(redes.values(), key=lambda r: (not r["uso"], -r["señal"]))
    for r in lista: r["conocida"] = r["ssid"] in conocidas
    return lista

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
GtkLayerShell.set_namespace(win, "menu-wifi")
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
tit = Gtk.Label(label="Wi-Fi", xalign=0); tit.get_style_context().add_class("titulo")
interruptor = Gtk.Switch(); interruptor.set_valign(Gtk.Align.CENTER)
cab.pack_start(tit, True, True, 0); cab.pack_end(interruptor, False, False, 0)
caja.pack_start(cab, False, False, 0)
caja.pack_start(Gtk.Separator(), False, False, 0)

estado = Gtk.Label(label="Buscando redes…", xalign=0); estado.get_style_context().add_class("tenue")
estado.set_margin_start(10); estado.set_margin_bottom(4)
caja.pack_start(estado, False, False, 0)

lista_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
scroll = Gtk.ScrolledWindow(); scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
scroll.set_propagate_natural_height(True); scroll.set_max_content_height(380)
scroll.add(lista_box); caja.pack_start(scroll, False, False, 0)

caja.pack_start(Gtk.Separator(), False, False, 0)
ajustes = Gtk.Button(); la = Gtk.Label(label="Configuración de red…", xalign=0); ajustes.add(la)
caja.pack_start(ajustes, False, False, 0)
win.add(caja)

def ocupado(fn, *a, al_terminar=None):
    def hilo():
        res = fn(*a)
        if al_terminar: GLib.idle_add(al_terminar, res)
    threading.Thread(target=hilo, daemon=True).start()

def limpiar():
    for h in lista_box.get_children(): lista_box.remove(h)

def pintar(redes):
    limpiar()
    if not interruptor.get_active():
        estado.set_text("Wi-Fi apagado"); estado.show(); return
    if not redes:
        estado.set_text("No se encontraron redes"); estado.show(); return
    estado.hide()
    for r in redes: lista_box.pack_start(fila(r), False, False, 0)
    lista_box.show_all()

def fila(r):
    cont = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
    b = Gtk.Button()
    if r["uso"]: b.get_style_context().add_class("activa")
    h = Gtk.Box(spacing=10)
    i = Gtk.Label(label=SEÑAL[min(3, r["señal"] // 25)]); i.get_style_context().add_class("icono"); i.set_size_request(20, -1)
    n = Gtk.Label(label=r["ssid"], xalign=0); n.set_ellipsize(3)
    h.pack_start(i, False, False, 0); h.pack_start(n, True, True, 0)
    if r["uso"]:
        c = Gtk.Label(label=CHECK); c.get_style_context().add_class("mini"); h.pack_end(c, False, False, 0)
    if r["segura"]:
        k = Gtk.Label(label=CANDADO); k.get_style_context().add_class("mini"); h.pack_end(k, False, False, 0)
    b.add(h); cont.pack_start(b, False, False, 0)
    b.connect("clicked", lambda _b: elegir(r, cont))
    return cont

def conectar(r, clave, cont, msg):
    msg.set_text("Conectando…"); msg.get_style_context().remove_class("error"); msg.show()
    def hacer():
        if r["conocida"] and clave is None:
            return nm("connection", "up", "id", r["ssid"], timeout=45)
        args = ["device", "wifi", "connect", r["ssid"]] + (["password", clave] if clave else [])
        return nm(*args, timeout=45)
    def fin(res):
        code, _, err = res
        if code == 0:
            msg.set_text("Conectado"); GLib.timeout_add(700, salir)
        else:
            msg.get_style_context().add_class("error")
            msg.set_text("Contraseña incorrecta" if "ecret" in err or "assword" in err else "No se pudo conectar")
            if r["segura"] and not hasattr(cont, "entrada"): pedir_clave(r, cont, msg)
    ocupado(hacer, al_terminar=fin)

def pedir_clave(r, cont, msg):
    e = Gtk.Entry(); e.set_visibility(False); e.set_placeholder_text("Contraseña")
    e.set_margin_start(8); e.set_margin_end(12)
    e.connect("activate", lambda _e: conectar(r, e.get_text(), cont, msg))
    cont.entrada = e; cont.pack_start(e, False, False, 0); cont.reorder_child(msg, -1)
    e.show(); e.grab_focus()

def elegir(r, cont):
    if r["uso"]: return
    for otro in lista_box.get_children():  # cerrar otros campos abiertos
        if otro is not cont and hasattr(otro, "entrada"):
            for w in otro.get_children()[1:]: otro.remove(w)
            del otro.entrada
    if hasattr(cont, "entrada"): cont.entrada.grab_focus(); return
    msg = Gtk.Label(xalign=0); msg.get_style_context().add_class("tenue"); msg.set_margin_start(10)
    cont.pack_start(msg, False, False, 0)
    if r["segura"] and not r["conocida"]:
        pedir_clave(r, cont, msg)
    else:
        conectar(r, None, cont, msg)

def cambio_radio(sw, _p):
    nm("radio", "wifi", "on" if sw.get_active() else "off")
    if sw.get_active():
        estado.set_text("Buscando redes…"); estado.show(); limpiar()
        GLib.timeout_add(1500, lambda: (ocupado(leer_redes, True, al_terminar=pintar), False)[1])
    else:
        pintar([])

_, out, _ = nm("radio", "wifi")
interruptor.set_active(out.strip() == "enabled")
interruptor.connect("notify::active", cambio_radio)

def abrir_ajustes(_b):
    salir()
    cmd = ["nm-connection-editor"] if subprocess.run(["which", "nm-connection-editor"], capture_output=True).returncode == 0 \
          else ["kitty", "--class", "floating-term", "nmtui"]
    subprocess.Popen(cmd, start_new_session=True)
ajustes.connect("clicked", abrir_ajustes)

def clic(_w, e):
    a = caja.get_allocation()
    if not (a.x <= e.x <= a.x + a.width and a.y <= e.y <= a.y + a.height): salir()
win.add_events(Gdk.EventMask.BUTTON_PRESS_MASK)
win.connect("button-press-event", clic)
win.connect("key-press-event", lambda _w, e: salir() if e.keyval == Gdk.KEY_Escape else False)
win.connect("destroy", salir)
win.show_all(); estado.show()

if interruptor.get_active():
    ocupado(leer_redes, False, al_terminar=pintar)              # instantáneo: lo que ya conoce
    ocupado(leer_redes, True, al_terminar=pintar)               # luego: búsqueda nueva
else:
    pintar([])
Gtk.main()
