#!/usr/bin/env python3
# Isla arriba al centro con el texto mientras la voz lo lee, con un brillo blanco suave al ritmo de la voz.
# Uso: hablar-mostrar.py "texto"
import os, sys, re, signal, subprocess, threading, wave, time, math, array, json, queue, glob
import gi
gi.require_version("Gtk", "3.0")
gi.require_version("GtkLayerShell", "0.1")
gi.require_version("PangoCairo", "1.0")
from gi.repository import Gtk, Gdk, GLib, GtkLayerShell, Pango, PangoCairo
import cairo

RUN = os.environ.get("XDG_RUNTIME_DIR", "/tmp")
PID = os.path.join(RUN, "claude-voz.pid")
DESDE_VOZ = os.path.exists(os.path.join(RUN, "asistente-pensando")) or os.environ.get("ASISTENTE_TURNO") == "1"   # respuesta pedida por voz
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
TONO = "+0Hz"          # más bajo = más cálido (por ejemplo "-4Hz")
CALIDEZ = False        # True: realza graves y suaviza agudos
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
area_txt = Gtk.DrawingArea()
panel.pack_start(quien, False, False, 0); panel.pack_start(area_txt, False, False, 0)
win.add(panel)
win.connect("draw", lambda w, cr: dibujar_luz(cr, False) or False)            # halo detrás
win.connect_after("draw", lambda w, cr: dibujar_luz(cr, True) or False)      # línea fina encima

palabras = texto.split()
estado = {"n": 0, "player": None, "cortado": False, "t0": None, "env": [], "nivel": 0.0, "aparece": 0.0, "fin": False, "t_anim": time.monotonic()}

def salir(*_):
    for f in glob.glob(os.path.join(RUN, "claude-voz-%d-*" % os.getpid())):
        try: os.remove(f)
        except OSError: pass
    if estado["player"] and estado["player"].poll() is None: estado["player"].terminate()
    try:
        with open(PID) as f:
            if f.read().strip() == str(os.getpid()): os.remove(PID)
    except FileNotFoundError: pass
    Gtk.main_quit()
def cortar(*_):
    estado["cortado"] = True; GLib.idle_add(salir)
signal.signal(signal.SIGTERM, cortar)

# ---- Texto que aparece letra por letra, cada una desde desenfocada (estilo Gemini) ----
FD = Pango.FontDescription("Inter"); FD.set_weight(Pango.Weight.NORMAL); FD.set_absolute_size(15 * Pango.SCALE)
ANCHO_TXT = 520
TXT = re.sub(r"[ \t]+", " ", re.sub(r" *\n[ \t\n]*", "\n", texto)).strip()     # conserva los saltos de línea
BYTE = []; _b = 0
for _c in TXT: BYTE.append(_b); _b += len(_c.encode())
INICIO = [m.start() for m in re.finditer(r"\S+", TXT)]   # dónde empieza cada palabra
MAX_ALTO = 560                            # más alto que esto: el texto sube como en un chat
revelada = [None] * len(TXT)
FUNDIDO = 0.38                        # segundos que tarda cada letra en enfocarse
_ANILLO = [(math.cos(k * math.pi / 4), math.sin(k * math.pi / 4)) for k in range(8)]

def _capa(cr, texto=None, markup=None):
    lay = PangoCairo.create_layout(cr); lay.set_font_description(FD)
    lay.set_width(ANCHO_TXT * Pango.SCALE); lay.set_wrap(Pango.WrapMode.WORD_CHAR)
    if markup is not None: lay.set_markup(markup, -1)
    else: lay.set_text(texto, -1)
    return lay

def dibujar_texto(cr, ahora=None):
    cr.translate(0, -estado.get("scroll", 0.0))
    ahora = ahora or time.monotonic(); n = 0
    while n < len(TXT) and revelada[n] is not None and ahora - revelada[n] >= FUNDIDO: n += 1
    esc = GLib.markup_escape_text
    lay = _capa(cr, markup=esc(TXT[:n]) + '<span alpha="1">' + esc(TXT[n:]) + "</span>")
    cr.set_source_rgba(0.96, 0.96, 0.97, 1); cr.move_to(0, 0); PangoCairo.show_layout(cr, lay)
    for i in range(n, len(TXT)):                     # letras que se están enfocando
        t = revelada[i]
        if t is None: break
        if TXT[i] == " ": continue
        p = min(1.0, (ahora - t) / FUNDIDO); e = 1 - (1 - p) ** 3
        pos = lay.index_to_pos(BYTE[i]); x, y = pos.x / Pango.SCALE, pos.y / Pango.SCALE
        letra = _capa(cr, texto=TXT[i]); r = 6.0 * (1 - e)
        if r < 0.4:
            cr.set_source_rgba(0.96, 0.96, 0.97, e); cr.move_to(x, y); PangoCairo.show_layout(cr, letra); continue
        for anillo, peso in ((r, 0.10), (r * 0.5, 0.16)):          # copias alrededor = desenfoque
            for dx, dy in _ANILLO:
                cr.set_source_rgba(0.96, 0.96, 0.97, e * peso); cr.move_to(x + dx * anillo, y + dy * anillo)
                PangoCairo.show_layout(cr, letra)
        cr.set_source_rgba(0.96, 0.96, 0.97, e * 0.35); cr.move_to(x, y); PangoCairo.show_layout(cr, letra)

_medidor = cairo.Context(cairo.ImageSurface(cairo.FORMAT_ARGB32, 1, 1))
def alto_texto(hasta=None):
    t = TXT if hasta is None else TXT[:hasta]
    return _capa(_medidor, texto=t or "A").get_pixel_size()[1]

def revelar():
    tr = estado.get("trozo"); ahora = time.monotonic()
    if estado["fin"]: hasta = len(TXT)
    elif tr:
        c0 = INICIO[tr["ini"]]; fin_w = tr["ini"] + tr["n"]
        c1 = INICIO[fin_w] if fin_w < len(INICIO) else len(TXT)
        hasta = min(c1, c0 + int((ahora - tr["t0"]) / max(0.1, tr["dur"]) * (c1 - c0)) + 1)
    else: hasta = 0
    for i in range(hasta):
        if revelada[i] is None: revelada[i] = ahora
    if estado.get("medido") != hasta:                       # la caja crece con el texto
        estado["medido"] = hasta; estado["alto_obj"] = alto_texto(hasta)
    alto = estado.get("alto", float(alto_texto(1))); obj = estado.get("alto_obj", alto)
    if abs(obj - alto) > 0.5:
        alto += (obj - alto) * 0.25; estado["alto"] = alto
        area_txt.set_size_request(ANCHO_TXT, int(min(alto, MAX_ALTO)) + 1)
    estado["scroll"] = max(0.0, alto - MAX_ALTO)
    if any(t is not None and ahora - t < FUNDIDO + 0.05 for t in revelada[max(0, hasta - 40):hasta]) or estado.get("ultimo") != hasta:
        estado["ultimo"] = hasta; area_txt.queue_draw()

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
    revelar(); win.queue_draw()
    return True

def duracion_mp3(f, n):
    r = subprocess.run(["ffprobe", "-v", "quiet", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                       capture_output=True, text=True)
    try: return float(r.stdout.strip())
    except ValueError: return n / 2.9                                   # estimado si no hay ffprobe

def trozos():
    # Primera frase sola (para empezar a hablar rápido), luego bloques más largos.
    out, cur, ini = [], [], 0
    for i, p in enumerate(palabras):
        cur.append(p); largo = len(" ".join(cur)); fin = p[-1:] in ".!?…:;"
        if (fin and largo >= (25 if not out else 140)) or largo >= 260:
            out.append((ini, cur)); ini, cur = i + 1, []
    if cur: out.append((ini, cur))
    return out

estado["edge"] = os.path.exists(EDGE)
def sintetizar(txt, i):
    base = os.path.join(RUN, "claude-voz-%d-%d" % (os.getpid(), i))
    if estado["edge"]:
        try:
            r = subprocess.run([EDGE, "--voice", VOZ, f"--rate={VELOCIDAD}", f"--pitch={TONO}", "--text", txt, "--write-media", base + ".mp3"],
                               capture_output=True, timeout=15)
            if r.returncode == 0 and CALIDEZ:
                c = subprocess.run(["ffmpeg", "-v", "quiet", "-y", "-i", base + ".mp3", "-af", "bass=g=4:f=180,treble=g=-4:f=5000",
                                    base + "c.mp3"], capture_output=True)
                if c.returncode == 0: os.replace(base + "c.mp3", base + ".mp3")
            if r.returncode == 0 and os.path.getsize(base + ".mp3") > 0: return base + ".mp3", duracion_mp3(base + ".mp3", len(txt.split()))
        except (subprocess.TimeoutExpired, OSError): pass
        estado["edge"] = False                                           # sin internet: voz local
    try:
        r = subprocess.run([f"{P}/piper/piper", "--model", f"{P}/voz.onnx", "--output_file", base + ".wav"],
                           input=txt, text=True, capture_output=True)
    except OSError: return None, 0
    if r.returncode != 0 or not os.path.exists(base + ".wav"): return None, 0
    with wave.open(base + ".wav") as w: return base + ".wav", w.getnframes() / w.getframerate()

cola = queue.Queue()
def generar():
    try:
        for k, (ini, ps) in enumerate(trozos()):
            if estado["cortado"]: break
            f, d = sintetizar(" ".join(ps), k)
            if f: cola.put((ini, len(ps), f, d, envolvente(f)))
    finally: cola.put(None)                                  # pase lo que pase, la isla se cierra

def reproducir():
    while not estado["cortado"]:
        item = cola.get()
        if item is None: break
        ini, n, f, d, env = item
        estado["env"] = env; estado["t0"] = time.monotonic()
        estado["trozo"] = {"ini": ini, "n": n, "dur": d, "t0": estado["t0"]}
        estado["player"] = subprocess.Popen(["pw-play", f], stderr=subprocess.DEVNULL)
        if estado["player"].wait() != 0 and f.endswith(".mp3") and not estado["cortado"]:
            estado["player"] = subprocess.Popen(["ffplay", "-nodisp", "-autoexit", "-loglevel", "quiet", f])
            estado["t0"] = estado["trozo"]["t0"] = time.monotonic(); estado["player"].wait()
        try: os.remove(f)
        except OSError: pass
    if estado["cortado"]: return
    estado["fin"] = True                                    # muestra todo y el brillo se apaga suave
    if DESDE_VOZ:                                       # tu turno: 1,5 s para contestar sin decir "Claude"
        open(os.path.join(RUN, "asistente-turno"), "w").close()
    GLib.timeout_add(1400, salir)

area_txt.set_size_request(ANCHO_TXT, alto_texto(1))
area_txt.connect("draw", lambda w, cr: dibujar_texto(cr) or False)
latir(); win.show_all()
try:                                     # que los clics atraviesen la isla
    import cairo; win.input_shape_combine_region(cairo.Region())
except Exception: pass
GLib.timeout_add(33, latir)
threading.Thread(target=generar, daemon=True).start()
threading.Thread(target=reproducir, daemon=True).start()
Gtk.main()
