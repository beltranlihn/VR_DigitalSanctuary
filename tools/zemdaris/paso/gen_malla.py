"""gen_malla.py: SM_ZemPaso.obj, radio 50 (el Blueprint la escala por 3). Grupo 0 = la esfera entera (M_ZemPaso, la luz). Grupo 1 = el recorte de enfrente donde hay graficas o titulo (M_ZemPasoTinta).
Coordenadas como las quiere el shader: +X adelante, +Y derecha, +Z arriba. MAPA = como escribir un punto para que Unreal lo lea asi (se comprueba con los limites de la malla importada)."""
import math, os, sys
A = os.path.dirname(os.path.abspath(__file__)); X0, X1, Y0, Y1 = -0.78, 1.14, -0.87, 0.53      # m sobre la lamina a 1,5 m, y hacia abajo (paso_tinta.hlsl: ESC llega a 1,13)
MAPA = lambda x, y, z: (x, -y, z)      # Unreal da vuelta la Y de un .obj (comprobado 2026-12-09)
def obj(partes, ruta):
    V, T, F = [], [], []
    for n, (nu, nv, f) in partes:
        b = len(V) + 1; F.append('usemtl %s' % n)
        for j in range(nv + 1):
            for i in range(nu + 1): x, y, z = f(i / nu, j / nv); V.append('v %.5f %.5f %.5f' % MAPA(x, y, z)); T.append('vt %.5f %.5f' % (i / nu, 1 - j / nv))
        for j in range(nv):
            for i in range(nu):
                a = b + j * (nu + 1) + i; q = (a, a + 1, a + nu + 2, a + nu + 1)
                for t in ((0, 1, 2), (0, 2, 3)): F.append('f ' + ' '.join('%d/%d' % (q[k], q[k]) for k in t))
    N = chr(10); open(ruta, 'w', newline=N).write(N.join(['mtllib zem.mtl', 'o SM_ZemPaso'] + V + T + F) + N)
    open(os.path.join(os.path.dirname(ruta), 'zem.mtl'), 'w', newline=N).write(N.join('newmtl %s%sKd %s' % (n, N, c) for n, c in (('luz', '0.2 0.5 1'), ('tinta', '0 0 0'))) + N)   # sin .mtl Unreal junta las dos partes; print(ruta, len(V), 'vertices')
def esfera(u, v): a, b = u * 2 * math.pi, (v - 0.5) * math.pi; return 50 * math.cos(b) * math.cos(a), 50 * math.cos(b) * math.sin(a), 50 * math.sin(b)
def frente(u, v):
    x, y = X0 + (X1 - X0) * u, Y0 + (Y1 - Y0) * v; l = math.sqrt(1.5 ** 2 + x * x + y * y); return 49.9 * 1.5 / l, 49.9 * x / l, -49.9 * y / l
L, I = ('luz', (64, 40, esfera)), ('tinta', (28, 20, frente)); D = sys.argv[1] if len(sys.argv) > 1 else os.path.join(A, 'prueba')
obj([L, I], os.path.join(D, 'SM_ZemPaso.obj')); obj([I], os.path.join(D, 'SM_ZemPasoFrente.obj'))
