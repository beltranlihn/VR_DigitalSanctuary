"""zem_atlas.py: piezas comunes de los atlas de ZEMDARIS VR (resultados y HUD): texto Libre Franklin, cifras y curvas horneadas.
Todo es cobertura en gris (0..255): el shader la lee en R y pinta el color. Importar SIN sRGB, Grayscale, con mips."""
import json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
FUENTE = os.path.join(AQUI, '..', '..', 'web', 'zemdaris-lab', 'marca', 'fuentes', 'LibreFranklin-VF.ttf')
SUBE, BAJA = 0.98, 0.28        # la celda de un texto: de 0,98 em sobre la linea base a 0,28 em por debajo
_f = {}


def fuente(px, peso):
    k = (px, peso)
    if k not in _f:
        f = ImageFont.truetype(FUENTE, px)
        ejes = f.get_variation_axes()
        f.set_variation_by_axes([peso if (a.get('name') in (b'Weight', 'Weight') or a['maximum'] >= 800) else a['default'] for a in ejes])
        _f[k] = f
    return _f[k]


def texto(s, px, peso=400, track=0.0):
    f = fuente(px, peso)
    an = [f.getlength(c) for c in s]
    w = int(np.ceil(sum(an) + track * px * max(0, len(s) - 1))) + 2
    im = Image.new('L', (w, int(round((SUBE + BAJA) * px))), 0)
    d = ImageDraw.Draw(im); x = 0.0
    for c, a in zip(s, an):
        d.text((x, SUBE * px), c, font=f, fill=255, anchor='ls'); x += a + track * px
    return im


def cifras(px, peso, signos='0123456789.'):
    """Celdas de igual ancho (tabulares). Devuelve (imagen, ancho de celda)."""
    f = fuente(px, peso)
    cw = int(np.ceil(max(f.getlength(c) for c in '0123456789'))) + 4
    im = Image.new('L', (cw * len(signos), int(round((SUBE + BAJA) * px))), 0); d = ImageDraw.Draw(im)
    for i, c in enumerate(signos):
        d.text((i * cw + cw / 2, SUBE * px), c, font=f, fill=255, anchor='ms')
    return im, cw


def curva(v, w, h, grosor, ppc, margen, ss=4, bucle=False):
    """Linea de una serie 0..1 en una caja de w x h cm, con `margen` cm alrededor. bucle: la serie es periodica y sigue en los margenes."""
    W, H = int(round((w + 2 * margen) * ppc)), int(round((h + 2 * margen) * ppc))
    k = ppc * ss; im = Image.new('L', (W * ss, H * ss), 0); d = ImageDraw.Draw(im)
    v = np.asarray(v, float); n = len(v)
    if bucle:
        i = np.arange(-int(n * margen / w) - 3, n + int(n * margen / w) + 4); xs = i / n * w; ys = v[i % n]
    else:
        xs = np.arange(n) / (n - 1) * w; ys = v
    pts = [((margen + x) * k, (margen + h * (1 - y)) * k) for x, y in zip(xs, ys)]
    g = max(1, int(round(grosor * k))); d.line(pts, fill=255, width=g, joint='curve')
    r = g / 2
    for x, y in (pts if len(pts) < 2500 else pts[::2]):
        d.ellipse((x - r, y - r, x + r, y + r), fill=255)
    return im.resize((W, H), Image.BOX)


def relleno(v, w, h, ppc):
    """El area bajo la curva, con degradado (1 arriba, 0 en la base)."""
    W, H = int(round(w * ppc)), int(round(h * ppc)); v = np.asarray(v, float)
    y = np.interp(np.linspace(0, 1, W), np.linspace(0, 1, len(v)), v)
    f = 1 - (np.arange(H) + 0.5) / H
    m = np.clip((y[None, :] - f[:, None]) * H + 0.5, 0, 1) * f[:, None]
    return Image.fromarray((m * 255).astype('uint8'))


def eeg(n, dur, semilla, ojos=0.0):
    """EEG de n muestras y `dur` segundos, PERIODICO: ruido rosa + un pico alfa ancho en ~10 Hz que crece y cae + beta baja."""
    r = np.random.default_rng(semilla); fr = np.fft.rfftfreq(n, dur / n)
    def banda(am):
        e = am * np.exp(1j * r.uniform(0, 2 * np.pi, len(fr))) * r.rayleigh(1, len(fr)); e[0] = 0
        x = np.fft.irfft(e, n); return x / x.std()
    con = np.maximum(fr, 0.6)
    rosa = banda(np.where(fr < 38, con ** -1.0, 0)); alfa = banda(np.exp(-((fr - 10.2) / 0.75) ** 2)); beta = banda(np.exp(-((fr - 20) / 4.5) ** 2))
    x = 0.48 * rosa + 0.95 * alfa + 0.2 * beta
    return np.clip(0.5 + 0.5 * np.tanh(x / 2.5) * 0.98, 0, 1)


def canal(sem, comun, n=2400, dur=7.0):
    """`dur` s de EEG PERIODICO frontal: fondo 1/f suave, husos alfa que crecen y se apagan, algo de beta baja, y una parte comun a todos los canales (como en uno de verdad)."""
    r = np.random.default_rng(sem); fr = np.fft.rfftfreq(n, dur / n)
    def banda(am, g):
        e = am * np.exp(1j * g.uniform(0, 2 * np.pi, len(fr))) * g.rayleigh(1, len(fr)); e[0] = 0; x = np.fft.irfft(e, n); return x / x.std()
    f = np.maximum(fr, 0.5); sua = np.exp(-(fr / 17.0) ** 4)
    t = np.arange(n) / n; u = lambda x: (x - x.min()) / (x.max() - x.min())
    def huso(g): return 0.10 + 1.15 * u(banda(np.exp(-(fr / 0.55) ** 2), g)) ** 2.2          # la envolvente: silencios largos y dos o tres husos
    def mez(g): return banda(np.where(fr > 0.2, f ** -1.15, 0) * sua, g), banda(np.exp(-((fr - 9.8) / 0.9) ** 2), g) * huso(g), banda(np.exp(-((fr - 17) / 3.0) ** 2), g)
    a, b = mez(r), mez(np.random.default_rng(comun)); x = 0.62 * a[0] + 0.42 * b[0] + 0.75 * a[1] + 0.80 * b[1] + 0.13 * a[2]
    return 0.5 + 0.47 * np.tanh(x / 2.4) / np.tanh(1.7)


def lectura(v, ciclos, semilla, w, h, grosor, ppc, margen):
    """Una lectura de la sesion: la senal de su banda (ciclos en el ancho), con la amplitud que tuvo (v 0..1). Devuelve (trazo, silueta de la energia)."""
    n = 2400; x = np.linspace(0, 1, n); r = np.random.default_rng(semilla); v = np.interp(x, np.linspace(0, 1, len(v)), np.asarray(v, float))
    lento = sum(np.sin(2 * np.pi * (k * x + r.uniform())) / (1 + 0.12 * k) for k in (3, 5, 7, 11)); lento = (lento - lento.min()) / (lento.max() - lento.min())
    am = (0.24 + 0.76 * v) * (0.42 + 0.58 * lento); am /= am.max(); fase = 2 * np.pi * ciclos * x + 0.9 * np.sin(2 * np.pi * (4 * x + r.uniform())) + 0.5 * np.sin(2 * np.pi * (9 * x + r.uniform()))
    s = am * (0.88 * np.sin(fase) + 0.12 * np.sin(0.43 * fase + 1)); t = curva(0.5 + 0.49 * s, w, h, grosor, ppc, margen)
    W, H = int(w * 6), int(h * 6); a = np.interp(np.linspace(0, 1, W), x, np.convolve(np.pad(am, 60, 'edge'), np.ones(121) / 121, 'valid')); y = np.abs((np.arange(H) + 0.5) / H * 2 - 1)
    return t, Image.fromarray((np.clip((a[None, :] - y[:, None]) * H / 2 + 0.5, 0, 1) * 255).astype('uint8'))


def ecg(latidos, porlat, semilla, base=0.2, alto=0.74):
    """ECG periodico de `latidos` latidos (P, QRS, T), con ritmo y altura un poco desiguales y ruido de linea base."""
    r = np.random.default_rng(semilla); n = latidos * porlat
    rr = 1 + 0.055 * np.sin(np.arange(latidos) / latidos * 2 * np.pi + 0.6) + r.normal(0, 0.012, latidos); rr *= latidos / rr.sum()
    ini = np.concatenate([[0], np.cumsum(rr)]); t = np.arange(n) / porlat; v = np.zeros(n)
    g = lambda u, c, w, a: a * np.exp(-((u - c) ** 2) / (2 * w * w))
    for i in range(-1, latidos + 1):
        t0 = ini[i % latidos] + latidos * (i // latidos); a = 1 + 0.06 * np.sin(2 * np.pi * (i % latidos) / latidos + 1.0)
        u = t - t0
        v += g(u, 0.17, 0.026, 0.12) + g(u, 0.277, 0.0085, -0.13) + g(u, 0.30, 0.0115, a) + g(u, 0.327, 0.0095, -0.24) + g(u, 0.545 + 0.0 * a, 0.047, 0.27)
    fr = np.fft.rfftfreq(n, 1 / porlat); e = np.where((fr > 0) & (fr < 14), 1 / np.maximum(fr, .5), 0) * np.exp(1j * r.uniform(0, 6.283, len(fr))); x = np.fft.irfft(e, n)
    return np.clip(base + alto * (v + 0.013 * x / x.std()), 0, 1)


class Atlas:
    def __init__(self, w, pad=8):
        self.w, self.pad, self.items = w, pad, []

    def pon(self, clave, im):
        assert im.width + 2 * self.pad <= self.w, (clave, im.width)
        self.items.append((clave, im))

    def arma(self, png, hlsl, extra=()):
        its = sorted(self.items, key=lambda t: -t[1].height); p = self.pad; x = y = p; fila = 0; pos = {}
        for k, im in its:
            if x + im.width + p > self.w: x, y, fila = p, y + fila + p, 0
            pos[k] = (x, y); x += im.width + p; fila = max(fila, im.height)
        alto = y + fila + p; H = 1 << (alto - 1).bit_length(); hoja = Image.new('L', (self.w, H), 0)
        for k, im in its: hoja.paste(im, pos[k])
        hoja.save(png)
        L = ['// GENERADO (no editar): rectangulos x, y, w, h en px del atlas %d x %d' % (self.w, H), 'float2 ATS = float2(%d.0, %d.0);' % (self.w, H)]
        for k, im in self.items: L.append('float4 R_%s = float4(%d.0, %d.0, %d.0, %d.0);' % (k, *pos[k], im.width, im.height))
        L += list(extra); open(hlsl, 'w', encoding='ascii', newline='\n').write('\n'.join(L) + '\n')
        print(os.path.basename(png), self.w, H, 'usado', alto, len(its), 'piezas')
