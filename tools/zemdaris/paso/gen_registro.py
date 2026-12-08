"""gen_registro.py: agrega a T_ZemPasoAtlas.png, en su mitad de abajo (libre), las tiras del registro de EEG y el ECG. NO mueve lo que ya hay: ZemVueloPS lee esos mismos rectangulos.
Cada tira es PERIODICA y mide 1,20 m x 7,6 cm (1,6 px por mm): el shader la corre con el tiempo. Correr despues de gen_atlas.py."""
import os, sys, re
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(A, '..'))
from zem_atlas import *
PNG, REC = os.path.join(A, 'T_ZemPasoAtlas.png'), os.path.join(A, 'atlas_rects.hlsl')
LARGO, ALTO, MAR, PPC = 120.0, 6.6, 0.5, 16.0      # cm, cm, cm, px por cm
tiras = {'E%d' % i: canal(40 + i, 7) for i in range(3)}
def ecg_suave(lat=6, por=420):
    n = lat * por; t = np.arange(n) / por; v = np.zeros(n); g = lambda u, c, w, a: a * np.exp(-((u - c) ** 2) / (2 * w * w))
    for i in range(-1, lat + 1):
        u = t - i - 0.02 * np.sin(2 * np.pi * (i % lat) / lat); v += g(u, .20, .030, .11) + g(u, .288, .010, -.10) + g(u, .315, .0125, 1) + g(u, .345, .011, -.22) + g(u, .56, .050, .25)
    return np.clip(0.22 + 0.72 * v, 0, 1)
tiras['EC'] = ecg_suave()
im = Image.open(PNG).convert('L'); L = [l for l in open(REC, encoding='ascii').read().splitlines() if not re.match(r'float4 R_(E\d|EC|B\d) ', l)]; y = 1110
from PIL import ImageDraw as _D; _D.Draw(im).rectangle((0, 1100, im.width, im.height), fill=0)
for k, v in tiras.items():
    c = curva(np.clip(v, 0, 1), LARGO, ALTO, 0.45 if k != 'EC' else 0.50, PPC, MAR, bucle=True); im.paste(c, (8, y)); L.append('float4 R_%s = float4(%d.0, %d.0, %d.0, %d.0);' % (k, 8, y, c.width, c.height)); y += c.height + 12
# las tres bandas: la MISMA funcion banda() de paso_comun.hlsl, en 1,20 m
def sm(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
w = np.arange(7200) / 7200 * 2 * np.pi; sen = np.sin
EN = [0.0270 * (0.20 + 0.80 * sm(0.42 + 0.40 * sen(w * 2) + 0.28 * sen(w * 5 + 1) + 0.16 * sen(w * 9))), 0.0420 * (0.10 + 0.90 * sm(0.40 + 0.48 * sen(w * 2 + 2.1) + 0.26 * sen(w * 4))), 0.0400 * (0.62 + 0.26 * sen(w + 0.6) + 0.12 * sen(w * 3))]
BA = [0.84 * sen(w * 51 + 1.3 * sen(w * 4) + 0.6 * sen(w * 11)) + 0.16 * sen(w * 29), 0.92 * sen(w * 30 + 0.8 * sen(w * 3)) + 0.08 * sen(w * 12), 0.80 * sen(w * 12 + 0.9 * sen(w * 2)) + 0.20 * sen(w * 24 + 1.2 * sen(w * 2))]
for k in range(3):
    v = EN[k] * BA[k] * 100; h = 2 * (np.abs(v).max() + 0.05); c = curva(0.5 - v / h, 120.0, h, 0.58, 13.0, 0.5, bucle=True); im.paste(c, (8, y)); L.append('float4 R_B%d = float4(%d.0, %d.0, %d.0, %d.0);' % (k, 8, y, c.width, c.height)); y += c.height + 8
assert y < im.height, y; im.save(PNG); open(REC, 'w', encoding='ascii', newline='\n').write('\n'.join(L) + '\n'); print('tiras hasta', y, L[-4:])
