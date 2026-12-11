#!/usr/bin/env python3
# Graba del micrófono hasta que dejas de hablar. Uso: escuchar.py salida.wav [segundos_de_espera]
# Sale con 0 si hubo voz (y guarda el wav) o 2 si no dijiste nada.
import os, sys, collections, signal, subprocess, wave, array, math, shutil
RATE, FR = 16000, 480                       # bloques de 30 ms
parar = {"v": False}

ECO = "asistente_eco_mic"            # micrófono con cancelación de eco (no se escucha a sí misma)
SONIDOS = os.path.expanduser("~/.local/share/asistente/sonidos")

def hay_eco():
    try:
        r = subprocess.run(["pactl", "list", "short", "sources"], capture_output=True, text=True, timeout=3)
        return ECO in r.stdout
    except (OSError, subprocess.TimeoutExpired): return False

def abrir_mic():
    if shutil.which("parecord"):
        cmd = ["parecord", "--raw", "--rate=16000", "--channels=1", "--format=s16le", "--latency-msec=30"]
        if hay_eco(): cmd.append("--device=" + ECO)
    else:
        cmd = ["arecord", "-q", "-f", "S16_LE", "-r", "16000", "-c", "1", "-t", "raw"]
    return subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)

def sonar(nombre):
    # Sonido corto y suave (como Siri) al empezar a escucharte y al enviar.
    f = os.path.join(SONIDOS, nombre + ".wav")
    if os.path.exists(f):
        subprocess.Popen(["pw-play", "--volume", "0.45", f], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def rms(b):
    a = array.array("h"); a.frombytes(b[:len(b) // 2 * 2])
    return math.sqrt(sum(x * x for x in a) / max(1, len(a)))

FIFO = os.path.join(os.environ.get("XDG_RUNTIME_DIR", "/tmp"), "osd.fifo")
def enviar_nivel(r):
    # Le pasa a la isla qué tan fuerte hablas, para que la luz te siga.
    try:
        fd = os.open(FIFO, os.O_WRONLY | os.O_NONBLOCK)
        try: os.write(fd, b"nivel %.2f\n" % max(0.0, min(1.0, (math.log10(max(r, 1.0)) - 2.4) / 1.3)))
        finally: os.close(fd)
    except OSError: pass

def umbral(ruido):
    return max(ruido * 4.0, 900)        # solo voz clara, no ruidos sueltos

def capturar(mic, salida, espera=8.0, previo=b"", ruido=None, maximo=25.0, silencio=1.0, habla=False):
    # Termina apenas dejas de hablar: "silencio" se mide contra el volumen de tu propia voz,
    # así el ruido de fondo (ventilador, música bajita) no lo deja escuchando de más.
    datos, quieto, t = bytearray(previo), 0.0, 0.0
    suave, hist = collections.deque(maxlen=4), collections.deque(maxlen=100)
    pico = max((rms(previo[k:k + FR * 2]) for k in range(0, len(previo), FR * 2)), default=0.0) if habla else 0.0
    while not parar["v"]:
        b = mic.stdout.read(FR * 2)
        if not b: break
        datos += b; t += 0.03; r = rms(b)
        if int(t / 0.03) % 2 == 0: enviar_nivel(r)
        if ruido is None: ruido = r
        if not habla:
            if r > umbral(ruido): habla, pico = True, r
            else: ruido = ruido * 0.95 + r * 0.05
        else:
            pico = max(pico * 0.997, r)
            suave.append(r); hist.append(r)
            piso = sorted(hist)[len(hist) // 10]                 # ruido de fondo real de este momento
            if sum(suave) / len(suave) < max(piso * 1.8, pico * 0.15, 300): quieto += 0.03
            else: quieto = 0.0
        if (not habla and t > espera) or (habla and quieto >= silencio) or t > maximo: break
    if parar["v"] and t > 0.6: habla = True          # tocaste la tecla para enviar ya
    if habla:
        with wave.open(salida, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE); w.writeframes(bytes(datos))
    return habla

if __name__ == "__main__":
    for s in (signal.SIGINT, signal.SIGTERM): signal.signal(s, lambda *_: parar.__setitem__("v", True))
    mic = abrir_mic()
    try: ok = capturar(mic, sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 8.0)
    finally: mic.terminate()
    sys.exit(0 if ok else 2)
