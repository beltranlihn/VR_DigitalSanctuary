"""piloto.py - una PERSONA SIMULADA para probar ZEMDARIS empaquetado en Windows: cabeza, dos manos, laser, gatillos y agarres.

La app se lanza como receptor del espejo con -ZemPiloto:
  VR_Test.exe -nohmd -unattended -windowed -FeatureLevelES31 -nosound -MirrorRole=2 -ZemPiloto -abslog=RUTA.log
El piloto manda SOLO /sc/pose y /sc/in. Nunca /sc/st ni /sc/lvl: sin estado remoto la app no se comporta como robot y hace el
recorrido de las gafas (menu, calibracion, experiencia, resultados, FINISH). El piloto sabe en que va leyendo el log.

  python tools/zemdaris/piloto.py --log RUTA.log --sesiones breath:en:r,heart:es:l,draw:en:r
  una sesion = experiencia:idioma:mano[:variante[:variante...]]
Variantes:
  back         al ver las figuras aprieta BACK, vuelve al idioma y elige todo de nuevo
  fuera        en cada paso del menu aprieta primero FUERA del boton (no tiene que pasar nada)
  gatillazo    aprieta el gatillo una vez por segundo en las transiciones
  salir@N      mantiene los dos agarres al entrar en la fase N de la EXPERIENCIA (tiene que volver al menu)
  salirm@N     lo mismo en la fase N del MENU
  bajo         el menu se abre con la cabeza 45 cm mas abajo (gafas en la mesa) y la persona sube: el menu tiene que acomodarse
  inclina      con el menu abierto baja la cabeza 30 cm un momento y vuelve: el menu NO se tiene que mover
  sentado      todo el menu con la cabeza 45 cm mas abajo: el laser tiene que dar donde se ven los botones
  chico        en la experiencia la cabeza esta 35 cm mas abajo (persona baja, o silla baja): nada se tiene que cortar con el suelo o el mar
  cabeza       corre la cabeza con las figuras a la vista (los dos ojos, a 6,3 cm) y en la calibracion (20 cm a cada lado, 15 arriba); imprime la hora de cada postura
  giro         gira la cabeza mientras el numero de la calibracion viaja al HUD
  alto         en la experiencia la cabeza esta 20 cm mas arriba (1,40 m)
  dosfig       las dos manos apuntan a figuras distintas antes de elegir
  nadie        en la experiencia no hace nada
  sintrazo     (draw) no dibuja; trazos@N dibuja N trazos (por defecto 3); paleta: toca todas las teclas (solo derecha); borrador: con paleta, borra
Los segundos del informe salen del log de la app, no de este reloj.
"""
import argparse, math, os, re, socket, struct, sys, threading, time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "demo"))
from mirror_test_send import osc, aim   # mismos mensajes que el Quest falso de la demo

OJOS = {"L_Zem_Menu": (-3600.0, 0.0, 197.0), "L_Zem_Breath": (0.0, 0.0, 120.0), "L_Zem_Heart": (0.0, 0.0, 120.0), "L_Zem_Draw": (-315.0, 0.0, 226.0)}
# botones del menu, desde los ojos (BP_ZemMenuArte.dsl, ZArtBotones y ZArtMano; el menu mira a +X)
B = lambda x, y, z: (OJOS["L_Zem_Menu"][0] + x, OJOS["L_Zem_Menu"][1] + y, OJOS["L_Zem_Menu"][2] + z)
IDIOMA = {"en": B(145, 17.2, -23), "es": B(145, 45.7, -23)}
MANO = {"l": B(145, 18.3, -23), "r": B(145, 47.9, -23)}
FIGURA = {"breath": B(212.6, -31.8, -50), "heart": B(212.6, 31.8, -50), "draw": B(194, 92.6, -50)}
BACK, FUERA = B(150.6, -27, 26), B(145, -110, 70)
SIG = []                                            # variantes de la sesion que viene: dicen a que altura esta la cabeza cuando se abre el menu
BAJO = 45.0


def ojo_menu(var):
    x, y, z = OJOS["L_Zem_Menu"]
    return (x, y, z - (BAJO if "bajo" in var or "sentado" in var else 0.0))


NIVEL = {"breath": "L_Zem_Breath", "heart": "L_Zem_Heart", "draw": "L_Zem_Draw"}
RE_FASE = re.compile(r"\[(\d{4})\.(\d\d)\.(\d\d)-(\d\d)\.(\d\d)\.(\d\d):(\d{3})\].*ZEM nivel=(\w+) fase=(-?\d+) t=([\d.\-]+)")


class Persona:
    def __init__(self, ip, port):
        self.s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.dst = (ip, port)
        self.ojo = ojo_menu(SIG)
        self.mira = (0.0, 0.0)                      # pitch, yaw de la cabeza
        self.manos = {"l": None, "r": None}         # posicion en el mundo (None = descanso junto al cuerpo)
        self.rot = {"l": (0.0, 0.0, 0.0), "r": (0.0, 0.0, 0.0)}
        self.act = {}
        self.gat = {"l": 0.0, "r": 0.0}
        self.aga = {"l": 0.0, "r": 0.0}
        self.t8 = 0.0
        self.fn = None                              # movimiento continuo: fn(t) -> None, corre en el hilo de envio
        self.t0 = time.time()
        self.vivo = True
        threading.Thread(target=self._correr, daemon=True).start()

    def descanso(self, m):
        x, y, z = self.ojo
        return (x + 25, y + (20 if m == "r" else -20), z - 42)

    def _correr(self):
        while self.vivo:
            if self.fn:
                self.fn(time.time() - self.t0)
            p = [*self.ojo, self.mira[0], self.mira[1], 0.0]
            ag = []
            for m in ("l", "r"):
                o = self.manos[m] or self.descanso(m)
                a = self.act.get(m)
                # la mano va hacia su lugar a velocidad humana (constante de 0,12 s), salvo un cambio de nivel
                if a is None or math.dist(a, o) > 400:
                    a = o
                a = tuple(a[i] + (o[i] - a[i]) * 0.13 for i in range(3))
                self.act[m] = a
                ag += [*a, *self.rot[m]]
            p += ag + ag                            # grip y aim iguales
            g, h = self.gat, self.aga
            e = [g["l"], g["r"], h["l"], h["r"], 0, 0, 0, 0, 0, 0, 0, 0, 0, g["l"], g["r"]]
            self.s.sendto(osc("/sc/pose", p), self.dst)
            self.s.sendto(osc("/sc/in", e), self.dst)
            time.sleep(1 / 72)

    def apuntar(self, m, punto, tarda=0.6):
        """gira la mano hacia el punto en `tarda` segundos (desde donde apuntaba)"""
        d = self.manos[m] or self.descanso(m)
        p1, y1 = aim(d, punto)
        p0, y0, _ = self.rot[m]
        n = max(1, int(tarda * 60))
        for k in range(1, n + 1):
            u = k / n
            u = u * u * (3 - 2 * u)
            self.rot[m] = (p0 + (p1 - p0) * u, y0 + (y1 - y0) * u, 0.0)
            time.sleep(1 / 60)

    def gatillo(self, m, dura=0.22):
        self.gat[m] = 1.0
        time.sleep(dura)
        self.gat[m] = 0.0
        time.sleep(0.1)


class Log:
    def __init__(self, ruta):
        self.ruta, self.pos, self.lineas = ruta, 0, []
        self.nivel, self.fase, self.hist = None, None, []

    def leer(self):
        nuevas = []
        try:
            with open(self.ruta, "r", encoding="utf8", errors="replace") as f:
                f.seek(self.pos)
                t = f.read()
                k = t.rfind("\n")
                if k >= 0:
                    self.pos += len(t[:k + 1].encode("utf8"))
                    nuevas = t[:k + 1].splitlines()
        except FileNotFoundError:
            pass
        for l in nuevas:
            m = RE_FASE.search(l)
            if m:
                h = int(m[4]) * 3600 + int(m[5]) * 60 + int(m[6]) + int(m[7]) / 1000
                self.nivel, self.fase = m[8], int(m[9])
                self.hist.append((h, self.nivel, self.fase))
                print("  %8.2f  %-13s fase %d" % (h % 100000, self.nivel, self.fase), flush=True)
        self.lineas += nuevas
        return nuevas

    def hasta(self, cond, seg, cada=None):
        """lee el log hasta que cond() sea cierto; devuelve si se cumplio"""
        t = time.time()
        while time.time() - t < seg:
            self.leer()
            if cond():
                return True
            if cada:
                cada()
            time.sleep(0.05)
        return False

    def dijo(self, texto, desde=0):
        return any(texto in l for l in self.lineas[desde:])


FALLAS = []


def falla(txt):
    FALLAS.append(txt)
    print("  *** FALLA: " + txt, flush=True)


def salir(p, L, donde):
    d = len(L.lineas)
    p.aga["l"] = p.aga["r"] = 1.0
    n0 = len(L.hist)
    p.fn, p.ojo, p.mira = None, ojo_menu(SIG), (0.0, 0.0)      # la cabeza ya en la altura del menu: este la toma 0,2 s despues de abrir
    ok = L.hasta(lambda: any(h[1] == "L_Zem_Menu" and h[2] in (0, 1) for h in L.hist[n0:]), 8)
    p.aga["l"] = p.aga["r"] = 0.0
    print("  salida con los dos agarres en %s: %s" % (donde, "vuelve al menu" if ok else "NO VUELVE"), flush=True)
    if not ok:
        falla("los dos agarres no vuelven al menu en %s" % donde)
    if L.dijo("Fatal error", d):
        falla("error fatal al salir en %s" % donde)
    return ok


def mover_cabeza(p, z1, tarda):
    x, y, z0 = p.ojo
    n = int(tarda * 60)
    for k in range(1, n + 1):
        u = k / n
        p.ojo = (x, y, z0 + (z1 - z0) * u * u * (3 - 2 * u))
        time.sleep(1 / 60)


def altura(p, L, var):
    """el menu se acomoda si la cabeza cambia de altura y se queda; no si se inclina un momento"""
    AV = "el menu se acomoda"
    z = OJOS["L_Zem_Menu"][2]
    L.leer()
    d = len(L.lineas)
    if "inclina" in var:
        mover_cabeza(p, z - 30, 0.4)
        time.sleep(0.5)
        mover_cabeza(p, z, 0.4)
        time.sleep(2.5)
        L.leer()
        print("  inclinarse un momento: el menu %s" % ("SE MOVIO" if L.dijo(AV, d) else "queda quieto"), flush=True)
        if L.dijo(AV, d):
            falla("menu: inclinarse un momento lo movio")
    if "bajo" in var:
        time.sleep(2.0)
        mover_cabeza(p, z, 1.2)
        ok = L.hasta(lambda: L.dijo(AV, d), 4)
        print("  subir %d cm: el menu %s" % (BAJO, "se acomoda" if ok else "NO SE ACOMODA"), flush=True)
        if not ok:
            falla("menu: no se acomodo al subir la cabeza")
        time.sleep(2.0)


def menu(p, L, exp, idi, mano, var):
    """del menu a que abre la experiencia, apuntando y apretando de verdad. True si abrio"""
    p.fn = None
    p.ojo, p.mira = ojo_menu(var), (0.0, 0.0)
    p.manos = {"l": None, "r": None}
    sm = {int(v.split("@")[1]) for v in var if v.startswith("salirm@")}
    n0 = len(L.hist)
    vio = lambda f: any(h[1] == "L_Zem_Menu" and h[2] == f for h in L.hist[n0:])
    if "back" in var:
        otro = [v for v in var if v != "back" and not v.startswith("salirm")] + ["_hastafig"]
        if not menu(p, L, exp, "en" if idi == "es" else "es", "l" if mano == "r" else "r", otro):
            return False
        n1 = len(L.hist)
        p.apuntar(mano, BACK)
        time.sleep(0.7)
        p.gatillo(mano)
        if not L.hasta(lambda: any(h[2] == 2 for h in L.hist[n1:]), 8):
            falla("menu: BACK no vuelve al idioma; esta en %s" % L.fase)
            return False
        n0 = n1
    pasos = [(2, IDIOMA[idi], "idioma " + idi, -2, mano), (-1, MANO[mano], "mano " + mano, 3, mano), (4, FIGURA[exp], "figura " + exp, 6, mano)]
    for fase, punto, que, sigue, m in pasos:
        if not L.hasta(lambda: vio(fase), 40):
            falla("menu: no llego la fase %d (%s); esta en %s/%s" % (fase, que, L.nivel, L.fase))
            return False
        if fase == 4 and "_hastafig" in var:
            time.sleep(2.0)
            return True
        if fase in sm:
            return salir(p, L, "menu fase %d" % fase) and None
        time.sleep(2.0)
        if fase == 2 and ("bajo" in var or "inclina" in var):
            altura(p, L, var)
        if "sentado" in var:
            punto = (punto[0], punto[1], punto[2] - BAJO)
        if fase == 4 and "dosfig" in var:
            otra = {"breath": "heart", "heart": "draw", "draw": "breath"}[exp]
            p.apuntar("l" if m == "r" else "r", FIGURA[otra])
            time.sleep(2.5)
            p.apuntar(m, punto)
            time.sleep(2.5)
        if "fuera" in var:
            p.apuntar(m, FUERA)
            p.gatillo(m)
            time.sleep(0.6)
            L.leer()
            if vio(sigue):
                falla("menu: apretar fuera de %s lo eligio igual" % que)
        if fase == 4 and "cabeza" in var:
            p.apuntar(m, punto)
            o = p.ojo
            for que2, dy, pit in (("centro", 0.0, 0.0), ("abajo", 0.0, -18.0), ("ojo izquierdo", -3.15, -18.0), ("ojo derecho", 3.15, -18.0)):
                p.ojo, p.mira = (o[0], o[1] + dy, o[2]), (pit, 0.0)
                time.sleep(1.6)
                print("CABEZA figuras %s %s" % (que2, time.strftime("%H%M%S", time.gmtime())), flush=True)
                time.sleep(0.9)
            p.ojo, p.mira = o, (0.0, 0.0)
        bien = False
        for intento in range(3):
            p.apuntar(m, punto)
            time.sleep(0.7)
            p.gatillo(m)
            if L.hasta(lambda: vio(sigue) or vio(sigue + 1), 2.5):
                bien = True
                break
        if not bien:
            falla("menu: apuntar y apretar %s no avanza (3 intentos)" % que)
            return False
        if intento:
            falla("menu: %s necesito %d intentos" % (que, intento + 1))
    # el viaje (TravelStep del menu): desde la fase 7 el pawn avanza 1400 cm a 50 cm/s, con 4 s de arranque. La persona va con el.
    def viaje():
        if not L.hasta(lambda: vio(7), 10):
            return
        t7, o = time.time(), p.ojo
        def fn(_):
            if L.nivel == "L_Zem_Menu":
                t = time.time() - t7
                dy = dz = 0.0
                if "cabeza" in var and p.t8:
                    q = time.time() - p.t8
                    for t1, t2, y2, z2 in ((3.4, 4.9, -20.0, 0.0), (4.9, 6.4, 20.0, 0.0), (6.4, 7.9, 0.0, 15.0)):
                        if t1 <= q < t2:
                            dy, dz = y2, z2
                p.ojo = (o[0] + (6.25 * t * t if t < 4 else 100 + 50 * (t - 4)), o[1] + dy, o[2] + dz)
                if "giro" in var and p.t8:          # gira hasta 20 grados a cada lado, 30 grados/s, mientras el numero viaja al HUD
                    q = time.time() - p.t8 - (15.2 if idi == "es" else 12.4)
                    p.mira = (0.0, 20.0 * math.sin(1.5 * q) if 0 < q < 4.189 else 0.0)
        p.fn = fn
    viaje()
    for f in (7, 8, 10):
        c = (lambda: (p.gatillo("r"), time.sleep(0.7))) if "gatillazo" in var else None
        if not L.hasta(lambda: vio(f) or L.nivel == NIVEL[exp], 60, c):
            falla("menu: no llego la fase %d" % f)
            return False
        if f == 8:
            p.t8 = time.time()
            print("CABEZA calibracion empieza %s" % time.strftime("%H%M%S", time.gmtime()), flush=True)
        if f in sm:
            time.sleep(3)
            return salir(p, L, "menu fase %d" % f) and None
    if not L.hasta(lambda: L.nivel and L.nivel != "L_Zem_Menu", 15):
        falla("menu: no abrio la experiencia")
        return False
    if L.nivel != NIVEL[exp]:
        falla("pidio %s y abrio %s" % (exp, L.nivel))
    return True


def cuerpo(p, exp, mano):
    """postura de la mano que sostiene el sensor, o que dibuja"""
    x, y, z = p.ojo
    s = 1 if mano == "r" else -1
    if exp == "breath":
        # vientre: 33-63 cm bajo los ojos, cara plana al cuerpo, 1,5 cm de respiracion cada 12 s
        def fn(t):
            p.manos[mano] = (x + 9 + 1.5 * math.sin(2 * math.pi * t / 12.0), y + 4 * s, z - 48)
        p.rot[mano] = (0.0, -90.0 * s, 0.0)
        p.fn = fn
    elif exp == "heart":
        p.manos[mano] = (x + 8, y - 4, z - 30)
        p.rot[mano] = (0.0, -90.0 * s, 0.0)
        p.fn = None


def trazo(p, mano, k):
    """un trazo curvo de unos 60 cm en 2,5 s, a 55 cm de los ojos"""
    x, y, z = p.ojo
    t0 = time.time()
    a0 = k * 1.1
    pto = lambda u: (x + 55 + 8 * math.sin(a0 + 3 * u), y + 22 * math.cos(a0 + 2.6 * u), z - 14 + 16 * math.sin(a0 * 1.3 + 2.2 * u))
    p.manos[mano] = pto(0)
    time.sleep(0.6)
    p.gat[mano] = 1.0
    while time.time() - t0 < 3.1:
        p.manos[mano] = pto(min(1.0, (time.time() - t0 - 0.6) / 2.5))
        time.sleep(1 / 72)
    p.gat[mano] = 0.0
    time.sleep(0.4)


# Paleta terrazas en la mano contraria, con las dos manos sin girar (medido en PIE el 2026-12-08, diestra): la punta en el marco de la paleta es
# P0 + M * ((mano que dibuja - mano de la paleta) - D0). Teclas: las mismas medidas que draw/turno2/t2_tocar.py.
D0, P0 = (15.0, 30.0, 5.0), (40.954, 12.534, 27.738)
M = ((0.2056, 1.3695, -0.7462), (-0.9715, 0.7012, 1.0194), (1.2200, 0.3276, 0.9374))
TECLAS = {"color0": (-8.085, -2.167, 4.25), "color1": (-2.788, -0.422, 4.25), "color2": (2.788, -0.422, 4.25), "color3": (8.085, -2.167, 4.25),
          "pincel0": (-9.663, 6.338, 3.35), "pincel1": (-3.291, 7.991, 3.35), "pincel2": (3.291, 7.991, 3.35), "pincel3": (9.663, 6.338, 3.35),
          "borrador": (0.0, -12.2, 5.4), "fino": (-4.8, -7.02, 4.5), "grueso": (4.04, -6.71, 4.5)}


def inv3(a):
    (a, b, c), (d, e, f), (g, h, i) = a
    k = a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)
    return [[(e * i - f * h) / k, (c * h - b * i) / k, (b * f - c * e) / k], [(f * g - d * i) / k, (a * i - c * g) / k, (c * d - a * f) / k],
            [(d * h - e * g) / k, (b * g - a * h) / k, (a * e - b * d) / k]]


def tocar(p, L, tecla):
    """lleva la punta a una tecla de la paleta (diestra): se acerca desde arriba, se queda 0,5 s y se retira"""
    x, y, z = p.ojo
    p.manos["l"] = (x + 34, y - 16, z - 34)
    N = inv3(M)
    k = TECLAS[tecla]
    for alto, seg in ((14, 0.9), (0, 0.9), (14, 0.5)):
        d = [k[i] + (alto if i == 2 else 0) - P0[i] for i in range(3)]
        r = [D0[i] + sum(N[i][j] * d[j] for j in range(3)) for i in range(3)]
        p.manos["r"] = tuple(p.manos["l"][i] + r[i] for i in range(3))
        time.sleep(seg)
    L.leer()


def dibujar_paleta(p, L, mano, var):
    """D: un trazo por color y pincel, los dos grosores y, con `borrador`, borra el ultimo trazo tocandolo"""
    n = 0
    for t in ("color0", "pincel0", "color1", "pincel1", "color2", "pincel2", "color3", "pincel3", "fino", "grueso"):
        tocar(p, L, t)
        if t.startswith("pincel") or t in ("fino", "grueso"):
            trazo(p, mano, n)
            n += 1
    if "borrador" in var:
        d = len(L.lineas)
        tocar(p, L, "borrador")
        if not L.hasta(lambda: L.dijo("borrador SI", d), 2):
            falla("draw: tocar la tecla del borrador no lo enciende")
            return
        x, y, z = p.ojo
        for k in range(n):                          # recorre los mismos trazos sin apretar: cada uno tiene que borrarse al tocarlo
            a0 = k * 1.1
            for u in range(0, 11):
                u = u / 10
                p.manos[mano] = (x + 55 + 8 * math.sin(a0 + 3 * u), y + 22 * math.cos(a0 + 2.6 * u), z - 14 + 16 * math.sin(a0 * 1.3 + 2.2 * u))
                time.sleep(0.12)
        L.leer()
        b = sum("trazo borrado" in l for l in L.lineas[d:])
        print("  borrador: %d borrados de %d" % (b, n), flush=True)
        if b == 0:
            falla("draw: el borrador no borro ninguno de %d trazos" % n)
        d = len(L.lineas)
        tocar(p, L, "color1")
        if not L.hasta(lambda: L.dijo("borrador NO", d), 2):
            falla("draw: tocar un color no apaga el borrador")
        trazo(p, mano, 2)


def experiencia(p, L, exp, mano, var):
    p.fn = None
    p.ojo, p.mira = OJOS[NIVEL[exp]], (0.0, 0.0)
    if "chico" in var:
        p.ojo = (p.ojo[0], p.ojo[1], p.ojo[2] - 35.0)
    if "alto" in var:
        p.ojo = (p.ojo[0], p.ojo[1], p.ojo[2] + 20.0)
    p.manos = {"l": None, "r": None}
    p.rot = {"l": (0.0, 0.0, 0.0), "r": (0.0, 0.0, 0.0)}
    d0, n0 = len(L.lineas), len(L.hist)
    vio = lambda f: any(h[1] == NIVEL[exp] and h[2] == f for h in L.hist[n0:]) or (L.nivel == NIVEL[exp] and (L.fase or 0) >= f)
    se = sorted(int(v.split("@")[1]) for v in var if v.startswith("salir@"))
    trz = next((int(v.split("@")[1]) for v in var if v.startswith("trazos@")), 0 if "sintrazo" in var or "nadie" in var else 3)
    if se and se[0] < 3:
        if not L.hasta(lambda: vio(se[0]), 40):
            falla("%s: no llego la fase %d" % (exp, se[0]))
        time.sleep(0.8)
        return salir(p, L, "%s fase %d" % (exp, se[0])) and None
    if not L.hasta(lambda: vio(3), 60):
        falla("%s: no llego la fase 3" % exp)
        return False
    if "nadie" not in var:
        if exp in ("breath", "heart"):
            cuerpo(p, exp, mano)
        elif "paleta" in var:
            time.sleep(12.0)
            trazo(p, mano, 0)                       # el primer trazo cierra el panel
            time.sleep(2.0)
            dibujar_paleta(p, L, mano, var)
        elif trz:
            time.sleep(6.0)                         # escucha la instruccion
            for k in range(trz):
                trazo(p, mano, k)
    if se and se[0] < 17:
        if not L.hasta(lambda: vio(se[0]), 220):
            falla("%s: no llego la fase %d" % (exp, se[0]))
        time.sleep(4.0)
        return salir(p, L, "%s fase %d" % (exp, se[0])) and None
    c = (lambda: (p.gatillo(mano), time.sleep(0.8))) if "gatillazo" in var else None
    if not L.hasta(lambda: vio(17), 420, c if exp != "draw" else None):
        falla("%s: no llegaron los resultados (fase 17); esta en %s" % (exp, L.fase))
        return False
    p.fn = None
    p.manos = {"l": None, "r": None}
    time.sleep(22.0 if "mirar" in var else 7.0 if "apurado" not in var else 0.3)                   # mirar: deja el panel completo a la vista (fotos)
    if se:
        return salir(p, L, "%s resultados" % exp) and None
    x, y, z = p.ojo
    for intento in range(4):
        d1 = len(L.lineas)
        p.apuntar(mano, (x + 150, y, z - (63, 66, 60, 69)[intento]))     # medido en la foto del robot: el boton esta a tan 0,42 bajo los ojos
        time.sleep(0.7)
        p.gatillo(mano)
        if L.hasta(lambda: L.fase is not None and L.fase >= 18 or L.nivel == "L_Zem_Menu", 3):
            break
    else:
        falla("%s: FINISH no respondio al laser (4 intentos)" % exp)
    if intento and L.fase != 17:
        falla("%s: FINISH necesito %d intentos" % (exp, intento + 1))
    L.hasta(lambda: L.nivel == "L_Zem_Menu", 6.7)                        # despedida legible 3,5 s y velo de 2,5 s
    p.ojo, p.mira = ojo_menu(SIG), (0.0, 0.0)
    if not L.hasta(lambda: L.nivel == "L_Zem_Menu", 60):
        falla("%s: no volvio al menu" % exp)
        return False
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--log", required=True)
    ap.add_argument("--sesiones", default="breath:en:r")
    ap.add_argument("--ip", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=9000)
    a = ap.parse_args()
    L = Log(a.log)
    ses = a.sesiones.split(",")
    SIG[:] = ses[0].split(":")[3:]
    p = Persona(a.ip, a.port)
    for i, s in enumerate(ses):
        SIG[:] = ses[i + 1].split(":")[3:] if i + 1 < len(ses) else []
        exp, idi, mano, *var = s.split(":")
        print("== %s" % s, flush=True)
        n0 = len(L.hist)
        ok = menu(p, L, exp, idi, mano, var)
        if ok:
            ok = experiencia(p, L, exp, mano, var)
        if ok is False:
            print("== %s cortada" % s, flush=True)
            break
        print("== %s terminada" % s, flush=True)
    time.sleep(6)
    L.leer()
    av = {}
    for l in L.lineas:
        if "Error:" in l or "Warning:" in l and ("LogScript" in l or "LogBlueprint" in l):
            k = re.sub(r"^\[[^\]]*\]\[[^\]]*\]", "", l)[:190]
            av[k] = av.get(k, 0) + 1
    print("AVISOS DEL LOG (%d distintos)" % len(av))
    for k, n in sorted(av.items(), key=lambda x: -x[1])[:25]:
        print("  %4d  %s" % (n, k))
    print("FALLAS (%d)" % len(FALLAS))
    for f in FALLAS:
        print("  - " + f)
    p.vivo = False
    sys.exit(1 if FALLAS else 0)


if __name__ == "__main__":
    main()
