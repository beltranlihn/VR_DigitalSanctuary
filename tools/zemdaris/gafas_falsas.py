"""gafas_falsas.py - unas GAFAS SIMULADAS para probar el robot de Windows: mandan /sc/pose /sc/in /sc/st /sc/lvl como BP_ZemMirrorLink_SC en las gafas.

El robot se lanza como en la sala:  VR_Test.exe -nohmd -unattended -windowed -FeatureLevelES31 -nosound -MirrorRole=2 -abslog=RUTA.log
  python tools/zemdaris/gafas_falsas.py --log RUTA.log --caso calibracion [--como agarres|mudo] [--vieja]
casos (donde estan las gafas cuando se reinician): abierto, idioma, calibracion, experiencia (RECOGNIZING), dibujo (SURROUNDING con trazos hechos), normal (no se reinicia: llega a la experiencia)
       tarde (las gafas ya van en la calibracion cuando el robot recibe el primer mensaje; no se reinician)
como: agarres = el robot tambien recibe los dos agarres; mudo = no los recibe (la app de las gafas se cerro y se volvio a abrir, o se perdieron)
Cada vez que abren un nivel mandan una marca nueva en la casilla 9; --vieja no la manda (APK de antes). --pierde P pierde esa fraccion de los paquetes.
Al final dice si el robot volvio a abrir el menu, cuantas veces, y en que fase quedo.
"""
import argparse, math, os, random, re, socket, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "demo"))
from mirror_test_send import osc

a = argparse.ArgumentParser(); a.add_argument("--log", required=True); a.add_argument("--caso", default="idioma"); a.add_argument("--como", default="agarres")
a.add_argument("--vieja", action="store_true"); a.add_argument("--pierde", type=float, default=0.0); a.add_argument("--ip", default="127.0.0.1"); a.add_argument("--port", type=int, default=9000)
a.add_argument("--carga", type=float, default=1.2, help="segundos sin mensajes mientras las gafas cargan"); a.add_argument("--agarre", type=float, default=2.2); a = a.parse_args()
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
MENU, EXP = "L_Zem_Menu", "L_Zem_Draw" if a.caso == "dibujo" else "L_Zem_Heart"
# fases del menu de las gafas: segundo en que empieza cada una (las de mano viajan como 12 y 13)
GUION = [(0.0, 0), (0.2, 1), (4.5, 2), (9.0, 12), (10.0, 13), (14.0, 3), (16.2, 4), (21.0, 6), (22.5, 7), (43.7, 8), (70.5, 10)]
CORTE = {"abierto": 7.5, "idioma": 12.5, "calibracion": 52.0, "experiencia": None, "dibujo": None, "normal": None, "tarde": None}[a.caso]
MARCA = [0.0]; reloj = lambda: time.strftime("%H%M%S", time.gmtime())
def log():
    try: return open(a.log, encoding="utf8", errors="replace").read()
    except FileNotFoundError: return ""
def di(x): print("%s  %s" % (reloj(), x), flush=True)
def manda(nivel, fase, flujo, edad, agarre, lang, n):
    # la persona: los ojos del menu avanzan con el viaje (fase 7 en adelante)
    x, y, z = (-3600.0, 0.0, 197.0) if nivel == MENU else (-315.0, 0.0, 226.0) if a.caso == "dibujo" else (0.0, 0.0, 120.0)
    if nivel == MENU and edad > 22.5: t = edad - 22.5; x += min(1400.0, 6.25 * t * t if t < 4 else 100 + 50 * (t - 4))
    m = [x + 25, y - 20, z - 42, 0, 0, 0, x + 25, y + 20, z - 42, 0, 0, 0]
    tr = 0.0
    if nivel == "L_Zem_Draw" and edad > 21 and not agarre:
        u = (edad - 21) % 4.0; tr = 1.0 if 0.6 < u < 3.2 else 0.0; k = int((edad - 21) / 4.0) * 1.1
        m[6:9] = [x + 55 + 8 * math.sin(k + u), y + 22 * math.cos(k + 0.9 * u), z - 14 + 16 * math.sin(k * 1.3 + 0.8 * u)]
    g = 1.0 if agarre else 0.0; P = [("/sc/pose", [x, y, z, 0, 0, 0] + m + m), ("/sc/in", [0, tr, g, g] + [0] * 10 + [tr])]
    P.append(("/sc/st", [fase if nivel == MENU else -1, 2 if fase >= 6 and nivel == MENU else 0, flujo, 1, -999, 2.0, lang, -1, -1] + ([] if a.vieja else [MARCA[0]])))
    if n % 15 == 0: P.append(("/sc/lvl", [nivel]))
    for d, v in P:
        if random.random() >= a.pierde: s.sendto(osc(d, v), (a.ip, a.port))
def corre(nivel, seg, agarra=None, t0=0.0):
    """las gafas abren `nivel` y siguen su guion durante seg segundos; agarra = segundo desde el que aprieta los dos agarres"""
    ini = time.time() - t0; n = 0; antes = None; MARCA[0] = float(random.randint(1, 1000000))
    while time.time() - ini < seg:
        e = time.time() - ini; f = [k for t, k in GUION if t <= e][-1]; fl = -1
        if nivel != MENU: fl, f = (0 if e < 3 else 1 if e < 4 else 2 if e < 6 else 3 if e < 18.5 or nivel != "L_Zem_Draw" else 5), -1
        if (f, fl) != antes: antes = (f, fl); di("gafas %s fase %s" % (nivel, f if nivel == MENU else fl))
        manda(nivel, f, fl, e, bool(agarra is not None and e >= agarra and a.como == "agarres"), 1 if e > 9.0 or nivel != MENU else 0, n); n += 1; time.sleep(1 / 60)
for _ in range(120):
    if "ZEM nivel=" in log(): break
    time.sleep(0.5)
time.sleep(2.0); di("robot listo")
if CORTE: corre(MENU, CORTE + a.agarre, CORTE)
elif a.caso == "tarde": corre(MENU, 73.0, None, 46.0); time.sleep(a.carga); corre(EXP, 14.0)
else:
    corre(MENU, 73.0); time.sleep(a.carga); corre(EXP, 20.0 if a.caso == "normal" else (38.0 if a.caso == "dibujo" else 15.0) + a.agarre, None if a.caso == "normal" else 38.0 if a.caso == "dibujo" else 15.0)
if a.caso not in ("normal", "tarde"):
    n0 = len(log()); di("GAFAS REINICIAN en %s (%s)" % (a.caso, a.como)); time.sleep(a.carga); corre(MENU, 14.5)
    r = log()
else: r = log(); n0 = 0
F = re.findall(r"-(\d\d\.\d\d\.\d\d):\d+\].*ZEM nivel=(\w+) fase=(-?\d+)", r); R = re.findall(r"-(\d\d\.\d\d\.\d\d):\d+\].*?(ZEM reinicio[^\n]*|MIRROR: sigue[^\n]*|MIRROR: las gafas[^\n]*)", r)
ab = re.findall(r"-(\d\d\.\d\d\.\d\d):\d+\].*ZEM nivel=(\w+) fase=0 ", r)
print("ROBOT aperturas de nivel: %s" % ab); print("ROBOT avisos: %s" % R); print("ROBOT ultimas fases: %s" % F[-6:]); print("RESULTADO %s %s: gafas en %s, robot en %s fase %s" % (a.caso, a.como, EXP if a.caso in ("normal", "tarde") else MENU, *F[-1][1:]))
