#!/usr/bin/env python3
# Reproduce un sonido suave al presionar teclas. Solo detecta que hubo una pulsación; no guarda qué se escribió.
import os, time, random, select, signal, subprocess
import evdev
from evdev import ecodes as e
signal.signal(signal.SIGCHLD, signal.SIG_IGN)  # evita procesos zombie
D = os.path.expanduser("~/.local/share/sounds/teclado")
RUN = os.environ.get("XDG_RUNTIME_DIR", "/tmp")
SILENCIO = os.path.join(RUN, "modo-silencio")
APAGADO = os.path.expanduser("~/.config/teclado-off")
VOL = os.environ.get("TECLADO_VOL", "0.45")
NORMAL = [f"{D}/tecla{i}.wav" for i in range(1, 5)]
ESPECIAL = {e.KEY_SPACE: f"{D}/espacio.wav", e.KEY_ENTER: f"{D}/enter.wav",
            e.KEY_KPENTER: f"{D}/enter.wav", e.KEY_BACKSPACE: f"{D}/borrar.wav"}

MODIFICADORES = {29, 42, 54, 56, 97, 100, 125, 126}
def suena(code):
    # Solo teclas de escritura; sin volumen, brillo, F1-F12 ni modificadores
    if code > 111 or code in MODIFICADORES: return False
    if 59 <= code <= 68 or code in (87, 88): return False
    return True

def teclados():
    out = []
    for p in evdev.list_devices():
        try:
            d = evdev.InputDevice(p)
            k = d.capabilities().get(e.EV_KEY, [])
            if e.KEY_A in k and e.KEY_SPACE in k: out.append(d)
            else: d.close()
        except Exception: pass
    return out

devs, ultimo, revision = teclados(), 0.0, time.monotonic()
while True:
    if not devs:
        time.sleep(3); devs = teclados(); continue
    r, _, _ = select.select(devs, [], [], 10)
    if time.monotonic() - revision > 10:   # detecta teclados conectados después
        revision = time.monotonic()
        if len(evdev.list_devices()) != getattr(teclados, "n", None):
            teclados.n = len(evdev.list_devices())
            for d in devs: d.close()
            devs = teclados(); continue
    for d in r:
        try: evs = list(d.read())
        except OSError:
            devs.remove(d); continue
        for ev in evs:
            if ev.type != e.EV_KEY or ev.value != 1 or not suena(ev.code): continue
            if os.path.exists(SILENCIO) or os.path.exists(APAGADO): continue
            ahora = time.monotonic()
            if ahora - ultimo < 0.025: continue
            ultimo = ahora
            f = ESPECIAL.get(ev.code) or random.choice(NORMAL)
            subprocess.Popen(["pw-play", "--volume", VOL, f],
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
