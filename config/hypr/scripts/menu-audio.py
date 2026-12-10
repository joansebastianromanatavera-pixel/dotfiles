#!/usr/bin/env python3
# Menú de sonido: volumen, silencio, elegir salida y entrada. Se cierra con clic afuera o Esc.
import os, sys, json, signal, subprocess, threading
import gi
gi.require_version("Gtk", "3.0")
gi.require_version("GtkLayerShell", "0.1")
from gi.repository import Gtk, Gdk, GLib, GtkLayerShell

PID = os.path.join(os.environ.get("XDG_RUNTIME_DIR", "/tmp"), "menu-audio.pid")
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
.icono { font-family: "Symbols Nerd Font Mono", "Symbols Nerd Font"; font-size: 15px; }
.mini { font-family: "Symbols Nerd Font Mono", "Symbols Nerd Font"; font-size: 12px; color: rgba(245,245,247,0.6); }
button { background: transparent; background-image: none; border: none; box-shadow: none;
         outline: none; border-radius: 10px; padding: 0 10px; min-height: 36px; }
button:hover, button:focus { background-color: rgba(255, 255, 255, 0.12); }
button.activa { background-color: rgba(255, 255, 255, 0.16); }
button.redondo { min-height: 30px; min-width: 30px; padding: 0; border-radius: 999px; }
scale { padding: 0; }
scale trough { background-color: rgba(255, 255, 255, 0.18); border: none; border-radius: 999px; min-height: 6px; }
scale highlight { background-color: #ffffff; border-radius: 999px; border: none; }
scale slider { background-color: #ffffff; border: none; border-radius: 999px; box-shadow: 0 1px 3px rgba(0,0,0,0.4);
               min-width: 16px; min-height: 16px; margin: -6px 0; }
separator { background-color: rgba(255, 255, 255, 0.10); min-height: 1px; margin: 6px 4px; }
scrolledwindow, viewport { background: transparent; border: none; }
"""
VOL = {"mute": "\U000F0581", "bajo": "\U000F057F", "medio": "\U000F0580", "alto": "\U000F057E"}
CHECK = "\U000F012C"
ICONO_SAL, ICONO_ENT, ICONO_BT, ICONO_HDMI = "\U000F04C3", "\U000F036C", "\U000F02CB", "\U000F0502"
TRAD = {"speaker": "Altavoces", "speakers": "Altavoces", "headphones": "Audífonos", "headset": "Audífonos",
        "internal microphone": "Micrófono interno", "microphone": "Micrófono", "digital microphone": "Micrófono interno",
        "headset microphone": "Micrófono de audífonos", "headphones microphone": "Micrófono de audífonos"}

def cmd(*a, timeout=5):
    try: return subprocess.run(list(a), capture_output=True, text=True, timeout=timeout).stdout
    except Exception: return ""

def dispositivos(tipo):  # tipo: sinks | sources
    try: datos = json.loads(cmd("pactl", "-f", "json", "list", tipo) or "[]")
    except json.JSONDecodeError: datos = []
    defecto = cmd("pactl", "get-default-" + tipo[:-1]).strip()
    out = []
    for d in datos:
        nombre = d.get("name", "")
        if tipo == "sources" and (nombre.endswith(".monitor") or d.get("monitor_of_sink") not in (None, "", "n/a")): continue
        puertos = d.get("ports") or []
        activo = next((p for p in puertos if p.get("name") == d.get("active_port")), None)
        if activo and activo.get("availability") == "not available" and nombre != defecto: continue
        if nombre.startswith("bluez"):
            texto, icono = d.get("description", nombre), ICONO_BT
        elif activo:
            texto = activo.get("description", "")
            texto = TRAD.get(texto.lower(), texto)
            icono = ICONO_HDMI if "hdmi" in texto.lower() or "displayport" in texto.lower() else (ICONO_SAL if tipo == "sinks" else ICONO_ENT)
        else:
            texto, icono = d.get("description", nombre), (ICONO_SAL if tipo == "sinks" else ICONO_ENT)
        out.append({"name": nombre, "texto": texto, "icono": icono, "defecto": nombre == defecto})
    out.sort(key=lambda x: not x["defecto"])
    return out

def volumen():
    s = cmd("wpctl", "get-volume", "@DEFAULT_AUDIO_SINK@")   # "Volume: 0.45 [MUTED]"
    try: v = float(s.split()[1])
    except (IndexError, ValueError): v = 0.0
    return min(100, round(v * 100)), "MUTED" in s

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
GtkLayerShell.set_namespace(win, "menu-audio")
GtkLayerShell.set_layer(win, GtkLayerShell.Layer.OVERLAY)
for b in (GtkLayerShell.Edge.TOP, GtkLayerShell.Edge.BOTTOM, GtkLayerShell.Edge.LEFT, GtkLayerShell.Edge.RIGHT):
    GtkLayerShell.set_anchor(win, b, True)
GtkLayerShell.set_exclusive_zone(win, -1)
GtkLayerShell.set_keyboard_mode(win, GtkLayerShell.KeyboardMode.EXCLUSIVE)

caja = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
caja.set_name("caja"); caja.set_size_request(300, -1)
caja.set_halign(Gtk.Align.END); caja.set_valign(Gtk.Align.START)
caja.set_margin_top(34); caja.set_margin_end(12)

tit = Gtk.Label(label="Sonido", xalign=0); tit.get_style_context().add_class("titulo")
tit.set_margin_start(8); tit.set_margin_top(34); tit.set_margin_bottom(4)
caja.pack_start(tit, False, False, 0)

fila_vol = Gtk.Box(spacing=8); fila_vol.set_margin_start(4); fila_vol.set_margin_end(12)
boton_mute = Gtk.Button(); boton_mute.get_style_context().add_class("redondo")
icono_vol = Gtk.Label(); icono_vol.get_style_context().add_class("icono"); boton_mute.add(icono_vol)
escala = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 100, 1)
escala.set_draw_value(False); escala.set_hexpand(True)
fila_vol.pack_start(boton_mute, False, False, 0); fila_vol.pack_start(escala, True, True, 0)
caja.pack_start(fila_vol, False, False, 0)

caja.pack_start(Gtk.Separator(), False, False, 0)
lista_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
scroll = Gtk.ScrolledWindow(); scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
scroll.set_propagate_natural_height(True); scroll.set_max_content_height(380)
scroll.add(lista_box); caja.pack_start(scroll, False, False, 0)
caja.pack_start(Gtk.Separator(), False, False, 0)
ajustes = Gtk.Button(); ajustes.add(Gtk.Label(label="Configuración de sonido…", xalign=0))
caja.pack_start(ajustes, False, False, 0)
win.add(caja)

estado = {"mute": False, "id": None}

def pintar_icono(v, mute):
    icono_vol.set_text(VOL["mute"] if mute or v == 0 else VOL["bajo"] if v < 34 else VOL["medio"] if v < 67 else VOL["alto"])

def aplicar_vol():
    estado["id"] = None
    v = int(escala.get_value())
    subprocess.Popen(["wpctl", "set-volume", "@DEFAULT_AUDIO_SINK@", f"{v / 100:.2f}"])
    if estado["mute"] and v > 0:
        subprocess.Popen(["wpctl", "set-mute", "@DEFAULT_AUDIO_SINK@", "0"]); estado["mute"] = False
    pintar_icono(v, estado["mute"]); return False

def mover(_e):
    pintar_icono(int(escala.get_value()), estado["mute"])
    if estado["id"]: GLib.source_remove(estado["id"])
    estado["id"] = GLib.timeout_add(40, aplicar_vol)
escala.connect("value-changed", mover)

def alternar_mute(_b):
    estado["mute"] = not estado["mute"]
    subprocess.Popen(["wpctl", "set-mute", "@DEFAULT_AUDIO_SINK@", "1" if estado["mute"] else "0"])
    pintar_icono(int(escala.get_value()), estado["mute"])
boton_mute.connect("clicked", alternar_mute)

def seccion(t):
    l = Gtk.Label(label=t, xalign=0); l.get_style_context().add_class("seccion")
    l.set_margin_start(10); l.set_margin_top(34); l.set_margin_bottom(2); return l

def fila(d, tipo):
    b = Gtk.Button()
    if d["defecto"]: b.get_style_context().add_class("activa")
    h = Gtk.Box(spacing=10)
    i = Gtk.Label(label=d["icono"]); i.get_style_context().add_class("icono"); i.set_size_request(20, -1)
    n = Gtk.Label(label=d["texto"], xalign=0); n.set_ellipsize(3)
    h.pack_start(i, False, False, 0); h.pack_start(n, True, True, 0)
    if d["defecto"]:
        c = Gtk.Label(label=CHECK); c.get_style_context().add_class("mini"); h.pack_end(c, False, False, 0)
    b.add(h); b.connect("clicked", lambda _b: elegir(d, tipo)); return b

def elegir(d, tipo):
    if d["defecto"]: return
    def hacer():
        if tipo == "sinks":
            cmd("pactl", "set-default-sink", d["name"])
            for l in cmd("pactl", "list", "short", "sink-inputs").splitlines():
                cmd("pactl", "move-sink-input", l.split()[0], d["name"])
        else:
            cmd("pactl", "set-default-source", d["name"])
            for l in cmd("pactl", "list", "short", "source-outputs").splitlines():
                cmd("pactl", "move-source-output", l.split()[0], d["name"])
        return cargar()
    hilo(hacer, pintar)

def cargar():
    return dispositivos("sinks"), dispositivos("sources"), volumen()

def pintar(datos):
    salidas, entradas, (v, mute) = datos
    for h in lista_box.get_children(): lista_box.remove(h)
    if salidas:
        lista_box.pack_start(seccion("Salida"), False, False, 0)
        for d in salidas: lista_box.pack_start(fila(d, "sinks"), False, False, 0)
    if entradas:
        lista_box.pack_start(seccion("Entrada"), False, False, 0)
        for d in entradas: lista_box.pack_start(fila(d, "sources"), False, False, 0)
    lista_box.show_all()
    estado["mute"] = mute
    escala.handler_block_by_func(mover); escala.set_value(v); escala.handler_unblock_by_func(mover)
    pintar_icono(v, mute)

def hilo(fn, fin):
    threading.Thread(target=lambda: GLib.idle_add(fin, fn()), daemon=True).start()

def abrir_ajustes(_b):
    salir(); subprocess.Popen(["pavucontrol"], start_new_session=True)
ajustes.connect("clicked", abrir_ajustes)

def clic(_w, e):
    a = caja.get_allocation()
    if not (a.x <= e.x <= a.x + a.width and a.y <= e.y <= a.y + a.height): salir()
win.add_events(Gdk.EventMask.BUTTON_PRESS_MASK)
win.connect("button-press-event", clic)
win.connect("key-press-event", lambda _w, e: salir() if e.keyval == Gdk.KEY_Escape else False)
win.connect("destroy", salir)

v0, m0 = volumen(); estado["mute"] = m0
escala.set_value(v0); pintar_icono(v0, m0)
win.show_all()
hilo(cargar, pintar)
Gtk.main()
