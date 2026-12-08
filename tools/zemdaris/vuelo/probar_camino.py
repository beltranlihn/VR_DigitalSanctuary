"""probar_camino.py - la misma cuenta de VueloPone en Python: extremos exactos con la cabeza quieta y girando, tamano en grados, y cuanto cambia el paso de la esfera al plano al empezar."""
import numpy as np
N = lambda v: v / np.linalg.norm(v); L = np.linalg.norm
A0 = np.array([150., 0., -2.7]); REL = np.array([29.85, -0.13, -16.2]); Z = np.array([-0.8695, 0, 0.4939]); Y = np.array([-0.4939, 0, -0.8695]); Xr = np.cross(Y, Z)
cun = REL + 0.44 * (9.218 * Xr + 1.524 * Z)                  # CunaD en el espacio de la camara
def rot(y, p): y, p = np.radians(y), np.radians(p); return np.array([[np.cos(y), -np.sin(y), 0], [np.sin(y), np.cos(y), 0], [0, 0, 1]]) @ np.array([[np.cos(p), 0, -np.sin(p)], [0, 1, 0], [np.sin(p), 0, np.cos(p)]])
def pone(k, cam, R):
    f = k * k * (3 - 2 * k); a = A0 - cam; b = R @ cun; d = L(a) ** (1 - f) * L(b) ** f; pos = cam + N((1 - f) * N(a) + f * N(b)) * d; return f, pos, 0.94957 ** (1 - f) * 0.02288 ** f * 100, d, cam + b
print('CunaD: a %.1f cm de los ojos, %.1f grados abajo, %.1f a la derecha; mide %.2f grados' % (L(cun), np.degrees(np.arctan2(-cun[2], cun[0])), np.degrees(np.arctan2(cun[1], cun[0])), np.degrees(2.288 / L(cun))))
for nom, cam, gira in (('cabeza quieta', np.zeros(3), 0), ('gira 30 grados/s y 12 cm corrida', np.array([0, 12., 3.]), 30)):
    print('--', nom); dt = 1 / 72
    for k in np.linspace(0, 1, 6): f, p, s, d, b = pone(k, cam, rot(gira * 1.5 * k, 0)); print('  %.1f s  f %.2f  a %5.1f cm  mide %5.2f cm = %5.2f grados  Cerca %.3f  falta %.2f cm' % (1.5 * k, f, d, s, np.degrees(2 * np.arctan(s / 2 / d)), 0.41 * L(cun) / d, L(p - b)))
    assert L(pone(0, cam, rot(0, 0))[1] - A0) < 1e-9
# al empezar: la esfera curva contra el plano, en el borde del anillo (14,1 grados)
q = np.array([150., 37.8, -2.7]); e = N(q) * 150
for nom, cam in (('un ojo (3,2 cm)', np.array([0, 3.2, 0])), ('cabeza 10 cm corrida', np.array([0, 10., 0])), ('cabeza 20 cm corrida', np.array([0, 20., 0]))): print('salto del borde del anillo al pasar de la esfera al plano, %s: %.3f grados' % (nom, np.degrees(np.arccos(min(1, N(q - cam) @ N(e - cam))))))
