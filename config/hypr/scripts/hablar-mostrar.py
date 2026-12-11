#!/usr/bin/env python3
# Isla arriba al centro con el texto mientras la voz lo lee, con un brillo blanco suave al ritmo de la voz.
# Uso: hablar-mostrar.py "texto"
import os, sys, signal, subprocess, threading, wave, time, math, array, json
import gi
gi.require_version("Gtk", "3.0")
gi.require_version("GtkLayerShell", "0.1")
from gi.repository import Gtk, Gdk, GLib, GtkLayerShell

RUN = os.environ.get("XDG_RUNTIME_DIR", "/tmp")
PID = os.path.join(RUN, "claude-voz.pid")
DESDE_VOZ = os.path.exists(os.path.join(RUN, "asistente-pensando"))   # respuesta pedida por voz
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
ASIS = os.path.expanduser("~/.config/hypr/scripts/asistente.sh")
# Voz principal (en línea) y velocidad. Cambiar aquí si quieres otra.
VOZ, VELOCIDAD = "es-CO-SalomeNeural", "+10%"
try:
    RAD = int(json.loads(subprocess.run(["hyprctl", "getoption", "decoration:rounding", "-j"],
              capture_output=True, text=True, timeout=2).stdout).get("int", 14))
except Exception: RAD = 14

CSS = ("""
window { background-color: transparent; }
#panel { background-color: rgba(16, 16, 20, 0.55); border-radius: %dpx; padding: 16px 20px;
         border: 1px solid transparent; }
#quien { color: rgba(245, 245, 247, 0.55); font-family: "Inter"; font-size: 12px; font-weight: 600; }
#texto { color: #f5f5f7; font-family: "Inter"; font-size: 15px; }
""" % RAD).encode()
prov = Gtk.CssProvider(); prov.load_from_data(CSS)
Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), prov, Gtk.STYLE_PROVIDER_PRIORITY_USER)
brillo = Gtk.CssProvider()
Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), brillo, Gtk.STYLE_PROVIDER_PRIORITY_USER + 1)

win = Gtk.Window()
vis = win.get_screen().get_rgba_visual()
if vis: win.set_visual(vis)
win.set_app_paintable(True)
GtkLayerShell.init_for_window(win)
GtkLayerShell.set_namespace(win, "subtitulos")
GtkLayerShell.set_layer(win, GtkLayerShell.Layer.OVERLAY)
GtkLayerShell.set_anchor(win, GtkLayerShell.Edge.TOP, True)
GtkLayerShell.set_margin(win, GtkLayerShell.Edge.TOP, 0)
GtkLayerShell.set_exclusive_zone(win, -1)
GtkLayerShell.set_keyboard_mode(win, GtkLayerShell.KeyboardMode.NONE)

panel = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6); panel.set_name("panel")
panel.set_size_request(560, -1)
for lado in ("start", "end", "bottom"): getattr(panel, f"set_margin_{lado}")(46)   # espacio para el brillo
panel.set_margin_top(6)
quien = Gtk.Label(label="Claude", xalign=0); quien.set_name("quien")
lbl = Gtk.Label(xalign=0); lbl.set_name("texto"); lbl.set_line_wrap(True); lbl.set_max_width_chars(60)
lbl.set_use_markup(True)
panel.pack_start(quien, False, False, 0); panel.pack_start(lbl, False, False, 0)
win.add(panel)
win.connect("draw", lambda w, cr: dibujar_luz(cr, False) or False)            # halo detrás
win.connect_after("draw", lambda w, cr: dibujar_luz(cr, True) or False)      # línea fina encima

palabras = texto.split()
estado = {"n": 0, "player": None, "cortado": False, "t0": None, "env": [], "nivel": 0.0, "aparece": 0.0, "fin": False, "t_anim": time.monotonic()}

def salir(*_):
    if estado["player"] and estado["player"].poll() is None: estado["player"].terminate()
    try:
        with open(PID) as f:
            if f.read().strip() == str(os.getpid()): os.remove(PID)
    except FileNotFoundError: pass
    Gtk.main_quit()
def cortar(*_):
    estado["cortado"] = True; GLib.idle_add(salir)
signal.signal(signal.SIGTERM, cortar)

def pintar():
    n = estado["n"]
    dicho = GLib.markup_escape_text(" ".join(palabras[:n]))
    resto = GLib.markup_escape_text(" ".join(palabras[n:]))
    lbl.set_markup(f'{dicho} <span alpha="40%">{resto}</span>' if resto else dicho)

def avanzar():
    estado["n"] += 1; pintar()
    return estado["n"] < len(palabras)

def envolvente(archivo):
    # Volumen de la voz cada 33 ms, de 0 a 1, para que el brillo siga su ritmo.
    try:
        r = subprocess.run(["ffmpeg", "-v", "quiet", "-i", archivo, "-f", "s16le", "-ac", "1", "-ar", "8000", "-"],
                           capture_output=True, timeout=10)
        a = array.array("h"); a.frombytes(r.stdout[:len(r.stdout) // 2 * 2])
    except Exception: return []
    n = 264
    env = [math.sqrt(sum(x * x for x in a[i:i + n]) / n) for i in range(0, len(a), n)]
    if not env: return []
    tope = max(1.0, sorted(env)[int(len(env) * 0.95)])
    return [min(1.0, e / tope) for e in env]

def perimetro(x, y, w, h, r, paso=5.0):
    # Puntos a lo largo del borde redondeado de la isla, separados ~5 px, en sentido horario.
    r = max(0.0, min(r, w / 2, h / 2)); tramos = []
    tramos.append(("l", x + r, y, x + w - r, y)); tramos.append(("a", x + w - r, y + r, -math.pi / 2, 0))
    tramos.append(("l", x + w, y + r, x + w, y + h - r)); tramos.append(("a", x + w - r, y + h - r, 0, math.pi / 2))
    tramos.append(("l", x + w - r, y + h, x + r, y + h)); tramos.append(("a", x + r, y + h - r, math.pi / 2, math.pi))
    tramos.append(("l", x, y + h - r, x, y + r)); tramos.append(("a", x + r, y + r, math.pi, 1.5 * math.pi))
    pts = []
    for t in tramos:
        if t[0] == "l":
            _, x0, y0, x1, y1 = t; n = max(1, int(math.hypot(x1 - x0, y1 - y0) / paso))
            pts += [(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n) for k in range(n)]
        else:
            _, cx, cy, a0, a1 = t; n = max(1, int(r * (a1 - a0) / paso))
            pts += [(cx + r * math.cos(a0 + (a1 - a0) * k / n), cy + r * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n)]
    return pts

def luz(f, t):
    # Brillo en la fracción f (0-1) del borde: base suave + dos destellos que dan la vuelta.
    c1 = estado.get("fase", t / 2.8) % 1; c2 = (c1 + 0.5) % 1
    def cometa(c, sig):
        d = abs(f - c); d = min(d, 1 - d); return math.exp(-(d / sig) ** 2)
    return min(1.0, 0.30 + 0.10 * math.sin(t * 1.7) + 0.90 * cometa(c1, 0.07) + 0.50 * cometa(c2, 0.05))

CAPAS_HALO = ((26, 0.10), (14, 0.22), (6, 0.45))      # (grosor, intensidad): halo parejo y suave

def camino(cr, x, y, w, h, r):
    r = max(0.0, min(r, w / 2, h / 2)); cr.new_path()
    cr.arc(x + w - r, y + r, r, -math.pi / 2, 0); cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi); cr.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    cr.close_path()

def dibujar_luz(cr, nucleo):
    a = panel.get_allocation()
    if a.width < 10: return
    t = time.monotonic() - estado["t_anim"]
    v = (0.22 + 0.78 * estado["nivel"]) * estado["aparece"]          # la voz sube toda la luz
    if not nucleo:
        cr.set_operator(0); cr.set_source_rgba(0, 0, 0, 0); cr.paint(); cr.set_operator(2)
        camino(cr, a.x + 0.5, a.y + 0.5, a.width - 1, a.height - 1, RAD)
        base = 0.75 + 0.25 * math.sin(t * 1.7)
        for ancho, k in CAPAS_HALO:                          # brillo difuminado, sin picos
            cr.set_line_width(ancho); cr.set_source_rgba(1, 1, 1, min(1.0, k * v * base)); cr.stroke_preserve()
        cr.new_path(); return
    clave = (a.x, a.y, a.width, a.height)
    if estado.get("clave") != clave:
        estado["clave"] = clave; estado["pts"] = perimetro(a.x + 0.5, a.y + 0.5, a.width - 1, a.height - 1, RAD)
    pts = estado["pts"]; n = len(pts)
    cr.set_line_width(1.6); cr.set_line_cap(0)               # línea fina con los destellos que dan la vuelta
    for i in range(n):
        b = min(1.0, luz(i / n, t) * v)
        if b < 0.02: continue
        x0, y0 = pts[i]; x1, y1 = pts[(i + 1) % n]
        cr.set_source_rgba(1, 1, 1, b); cr.move_to(x0, y0); cr.line_to(x1, y1); cr.stroke()

def latir():
    # Nivel de la voz (sube rápido, baja despacio) y redibuja la luz.
    t0 = estado["t0"]
    if t0 is None: objetivo = 0.15
    elif estado["fin"]: objetivo = 0.0
    else:
        t = time.monotonic() - t0; i = int(t / 0.033); env = estado["env"]
        objetivo = env[i] if i < len(env) else (0.0 if env else 0.45 + 0.25 * math.sin(t * 5))
    k = 0.60 if objetivo > estado["nivel"] else 0.20       # más reactivo a la voz
    estado["nivel"] += (objetivo - estado["nivel"]) * k
    ahora = time.monotonic(); dt = ahora - estado.get("tf", ahora); estado["tf"] = ahora
    estado["fase"] = estado.get("fase", 0.0) + dt * (0.25 + 1.5 * estado["nivel"]) / 2.8   # gira más rápido cuando habla fuerte
    if estado["fin"]: estado["aparece"] = max(0.0, estado["aparece"] - 0.05)
    else: estado["aparece"] = min(1.0, estado["aparece"] + 0.05)
    win.queue_draw()
    return True

def iniciar_audio(archivo, dur):
    paso = max(60, int(dur * 1000 / max(1, len(palabras))))
    GLib.timeout_add(paso, avanzar)
    estado["player"] = subprocess.Popen(["pw-play", archivo], stderr=subprocess.DEVNULL)
    estado["t0"] = time.monotonic()
    def esperar():
        if estado["player"].wait() != 0 and archivo.endswith(".mp3") and not estado["cortado"]:
            estado["player"] = subprocess.Popen(["ffplay", "-nodisp", "-autoexit", "-loglevel", "quiet", archivo])
            estado["t0"] = time.monotonic(); estado["player"].wait()
        if estado["cortado"]: return
        estado["fin"] = True                               # el brillo se apaga suave
        if DESDE_VOZ and os.path.exists(ASIS):            # conversación: vuelve a escucharte
            subprocess.Popen([ASIS, "seguir"], start_new_session=True,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        GLib.timeout_add(1100, salir)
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
                estado["env"] = envolvente(MP3)
                GLib.idle_add(iniciar_audio, MP3, duracion_mp3(MP3)); return
        except (subprocess.TimeoutExpired, OSError): pass
    r = subprocess.run([f"{P}/piper/piper", "--model", f"{P}/voz.onnx", "--output_file", WAV],
                       input=texto, text=True, capture_output=True)
    if r.returncode != 0 or not os.path.exists(WAV): GLib.idle_add(salir); return
    with wave.open(WAV) as w: dur = w.getnframes() / w.getframerate()
    estado["env"] = envolvente(WAV)
    GLib.idle_add(iniciar_audio, WAV, dur)

pintar(); latir(); win.show_all()
try:                                     # que los clics atraviesen la isla
    import cairo; win.input_shape_combine_region(cairo.Region())
except Exception: pass
GLib.timeout_add(33, latir)
threading.Thread(target=generar, daemon=True).start()
Gtk.main()
