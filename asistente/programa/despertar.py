#!/usr/bin/env python3
# Escucha la palabra "Claude" (como "Oye Siri") y activa el asistente. Todo local, sin internet.
import os, sys, json, time, signal, subprocess, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import escuchar as E
from vosk import Model, KaldiRecognizer, SetLogLevel
SetLogLevel(-1)
A = os.path.expanduser("~/.local/share/asistente"); S = os.path.expanduser("~/.config/hypr/scripts")
R = os.environ.setdefault("XDG_RUNTIME_DIR", f"/run/user/{os.getuid()}")
SIL, REC, PENS = (os.path.join(R, n) for n in ("modo-silencio", "asistente-rec.pid", "asistente-pensando"))
CONFIANZA = 0.85                 # súbelo (máx. 1.0) si se activa sin decir "Claude"
env = os.environ
def sesion():
    # Al encender el PC el servicio puede arrancar antes que Hyprland: busca la sesión justo cuando se usa.
    w = env.get("WAYLAND_DISPLAY")
    if not w or not os.path.exists(os.path.join(R, w)):
        for n in sorted(os.listdir(R)):
            if n.startswith("wayland-") and not n.endswith(".lock"): env["WAYLAND_DISPLAY"] = n; break
    h = os.path.join(R, "hypr")
    try:
        if not os.path.isdir(os.path.join(h, env.get("HYPRLAND_INSTANCE_SIGNATURE", "-"))):
            env["HYPRLAND_INSTANCE_SIGNATURE"] = max(os.listdir(h), key=lambda d: os.path.getmtime(os.path.join(h, d)))
    except (OSError, ValueError): pass
env["PATH"] = os.path.expanduser("~/.local/bin") + ":" + env.get("PATH", "/usr/bin")
for s in (signal.SIGINT, signal.SIGUSR1): signal.signal(s, lambda *_: E.parar.__setitem__("v", True))
modelo = Model(os.path.join(A, "despertar-modelo"))

def pensando():
    try: return time.time() - os.path.getmtime(PENS) < 180
    except OSError: return False

def nuevo():
    r = KaldiRecognizer(modelo, E.RATE, json.dumps(["claude", "[unk]"])); r.SetWords(True); return r

VOZ_PID = os.path.join(R, "claude-voz.pid")
NO_CORTAR = os.path.expanduser("~/.config/asistente-interrumpir-off")
def ella_habla():
    # Devuelve True si ella lleva más de 1,5 s hablando (tiempo para que el eco se cancele bien).
    try:
        os.kill(int(open(VOZ_PID).read()), 0); return time.time() - os.path.getmtime(VOZ_PID) > 1.5
    except (OSError, ValueError): return False

TURNO = os.path.join(R, "asistente-turno")
def tu_turno():
    # Justo después de que ella termina tienes 1,5 s para contestar sin decir "Claude".
    try:
        t = time.time() - os.path.getmtime(TURNO)
        if t < 1.9: return t > 0.7
        os.remove(TURNO)
    except OSError: pass
    return False

def escuchar_pedido(mic, previo, ruido, ya):
    sesion()
    subprocess.run([os.path.expanduser("~/.local/bin/voz"), "callar"])
    E.sonar("escucha")
    subprocess.Popen([f"{S}/osd-mostrar", "escuchando"])
    with open(REC, "w") as f: f.write(str(os.getpid()))
    wav = os.path.join(R, "asistente.wav"); E.parar["v"] = False
    ok = E.capturar(mic, wav, espera=4.0, previo=previo, ruido=ruido, habla=ya)
    E.parar["v"] = False
    try: os.remove(REC)
    except OSError: pass
    cancel = os.path.join(R, "asistente-cancelado")
    if os.path.exists(cancel): ok = False                       # Super + X: no enviar
    if ok: subprocess.Popen([f"{S}/asistente.sh", "procesar", wav], start_new_session=True)
    else: subprocess.Popen([f"{S}/osd-mostrar", "ocultar"])

while True:
    mic = E.abrir_mic(); eco = E.hay_eco()
    rec, anillo, dados, ruido = nuevo(), collections.deque(maxlen=267), 0, None   # anillo: últimos 8 s
    fuerte = 0                                                    # bloques seguidos de voz mientras ella habla
    seguida = 0                                                   # bloques seguidos de voz en tu turno
    while True:
        b = mic.stdout.read(E.FR * 2)
        if not b: break
        r = E.rms(b)
        if r == 0 or os.path.exists(SIL): continue               # micrófono silenciado o modo silencio
        ruido = r if ruido is None else (ruido * 0.98 + r * 0.02 if r < ruido * 2 else ruido)
        anillo.append(b); dados += 1
        if tu_turno():
            seguida = seguida + 1 if r > E.umbral(ruido) else 0
            if seguida >= 6:                                      # empezaste a contestar
                try: os.remove(TURNO)
                except OSError: pass
                seguida = 0; escuchar_pedido(mic, b"".join(list(anillo)[-20:]), ruido, True)
                rec, dados = nuevo(), 0; anillo.clear(); continue
        else: seguida = 0
        # Interrumpirla con solo hablar (necesita la cancelación de eco).
        if eco and not os.path.exists(NO_CORTAR) and ella_habla():
            fuerte = fuerte + 1 if r > max(ruido * 6, 2000) else max(0, fuerte - 1)
            if fuerte >= 13:                                      # ~0,4 s de voz clara tuya
                previo = b"".join(list(anillo)[-30:]); fuerte = 0
                escuchar_pedido(mic, previo, ruido, True)
                rec, dados = nuevo(), 0; anillo.clear(); continue
        else: fuerte = 0
        if not rec.AcceptWaveform(b): continue                   # espera a que termines la frase
        palabras = json.loads(rec.Result()).get("result", [])
        claude = [w for w in palabras if w.get("word") == "claude" and w.get("conf", 0) >= CONFIANZA
                  and 0.2 <= w["end"] - w["start"] <= 1.2]
        if not claude: continue
        sesion()
        if pensando():
            subprocess.Popen([f"{S}/osd-mostrar", "aviso", "Sigo trabajando en lo anterior"]); continue
        # Lo que dijiste después de "Claude" ya está en el anillo: no se pierde.
        k = max(0, int(claude[0]["end"] / 0.03) - (dados - len(anillo)))
        resto = list(anillo)[k:]
        ya = sum(1 for x in resto if E.rms(x) > E.umbral(ruido)) >= 5          # ya dijiste el pedido
        escuchar_pedido(mic, b"".join(resto), ruido, ya)
        rec, dados = nuevo(), 0; anillo.clear()
    mic.terminate(); time.sleep(3)                                # micrófono perdido: reintenta
