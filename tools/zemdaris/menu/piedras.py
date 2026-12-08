# piedras.py: las tres figuras del menu (ENTERING, RECOGNIZING, SURROUNDING) como mallas para Unreal. Misma geometria que el lab aprobado
# (web/zemdaris-lab/escenas/tarjetas/piedra.js y figuras.js): cuatro capas con canto redondeado, tres laminas de junta y, en Surrounding, el trazo.
#   python piedras.py              -> tex/piedras.json (para vista3d.py) y ./fbx/*.fbx (llama a Blender sin ventana)
# Origen al pie, al centro. En Unreal: -X mira a la persona, Y a su derecha, Z arriba; en cm.
# UV0 = (x, y) de la piedra en sus unidades · UV1 = (pieza, nz): 0..3 capas, 5..7 laminas, 9 trazo · UV2 = (nx, ny); en el trazo, UV0.x = su recorrido 0..1
import json, math, os, subprocess, sys
A = os.path.dirname(os.path.abspath(__file__))
SIL = dict(breath=dict(rx=.142, ry=.355, corre=(.004, -.014), semilla=1.3, giro=.1), heart=dict(rx=.222, ry=.292, corre=(.012, -.008), semilla=.4, giro=.42), draw=dict(rx=.178, ry=.325, corre=(-.014, .006), semilla=4.04, giro=.38))
NOM = dict(breath='SM_ZemPiedraEntering', heart='SM_ZemPiedraRecognizing', draw='SM_ZemPiedraSurrounding')
ESC, GR, BI, HUNDE, S, GRUESO, ATRAS = [1, .78, .57, .37], .024, .008, .03, 1.1 / .71, 1.6, math.radians(4); PASO = GR + 2 * BI
def puntos(rx, ry, se, gi, n=96):
    o = []
    for i in range(n):
        a = i / n * 2 * math.pi; r = 1 + .07 * math.cos(2 * a + se) + .045 * math.cos(3 * a + se * 1.7) + .025 * math.cos(4 * a + se * 2.3); x, y = rx * r * math.cos(a), ry * r * math.sin(a)
        o.append((x * math.cos(gi) - y * math.sin(gi), x * math.sin(gi) + y * math.cos(gi)))
    return o
def malla(id):
    F = SIL[id]; V, I = [], []                                    # V: (pos local, normal, pieza, uv0)
    def v(p, n, k, uv=None): V.append((p, n, k, uv or (p[0], p[1]))); return len(V) - 1
    z = 0.0; capa0 = None
    for i in range(4):
        if i: z += PASO + .0042
        c = puntos(F['rx'] * ESC[i], F['ry'] * ESC[i], F['semilla'] + .3 * i, F['giro'] + .12 * i); n = len(c); ox, oy = F['corre'][0] * i, F['corre'][1] * i; nr = []
        for j in range(n):
            (x0, y0), (x1, y1) = c[j - 1], c[(j + 1) % n]; l = math.hypot(x1 - x0, y1 - y0); nr.append(((y1 - y0) / l, -(x1 - x0) / l))
        if i == 0: ext = [(x + BI * a, y + BI * b) for (x, y), (a, b) in zip(c, nr)]; capa0 = (min(p[0] for p in ext), max(p[0] for p in ext), min(p[1] for p in ext), max(p[1] for p in ext))
        an = []                                                   # anillos: canto redondeado de adelante, lado, y un poco de canto de atras
        for q in range(7): t = q / 6 * math.pi / 2; an.append((BI * math.sin(t), BI + GR + BI * math.cos(t), math.sin(t), math.cos(t)))
        an.append((BI, BI, 1.0, 0.0)); an.append((0.0, 0.0, .6, -.8))
        ids = [[v((x + a * s + ox, y + b * s + oy, z + zz), (a * nn, b * nn, nz), i) for (x, y), (a, b) in zip(c, nr)] for s, zz, nn, nz in an]
        for r in range(len(ids) - 1):
            for j in range(n): a, b, d, e = ids[r][j], ids[r][(j + 1) % n], ids[r + 1][j], ids[r + 1][(j + 1) % n]; I += [(a, d, b), (b, d, e)]
        t = z + PASO; ce = v((ox, oy, t), (0, 0, 1), i); bo = [v((x + ox, y + oy, t), (0, 0, 1), i) for x, y in c]; I += [(ce, bo[j], bo[(j + 1) % n]) for j in range(n)]
        if i:                                                     # la lamina de la junta asoma por el borde de la capa
            ce = v((ox, oy, z - .0015), (0, 0, 1), 4 + i); bo = [v((x * 1.06 + ox, y * 1.06 + oy, z - .0015), (0, 0, 1), 4 + i) for x, y in c]; I += [(ce, bo[j], bo[(j + 1) % n]) for j in range(n)]
    if id == 'draw':
        P = []; zc = (3 * PASO + GR + 2 * BI) / 2; az = zc + .028; N = 240
        for j in range(N + 1):
            u = j / N; th = .3 * math.pi + u * 2.45 * math.pi; y = (-.36 + .8 * u) * F['ry']; fi, ini = min(1, (1 - u) / .1), min(1, u / .1); rc = .8 + .2 * min(fi, ini); rx = (F['rx'] * math.sqrt(max(.05, 1 - (y / F['ry']) ** 2)) * .96 + .032) * rc
            P.append((math.cos(th) * rx, y + .012 * math.sin(u * 9), zc + math.sin(th) * az + (1 - min(fi, ini)) * .03))
        L = 8; an = []
        for j, p in enumerate(P):
            a, b = P[max(0, j - 1)], P[min(N, j + 1)]; t = [b[k] - a[k] for k in range(3)]; l = math.sqrt(sum(x * x for x in t)); t = [x / l for x in t]; up = (0, 1, 0)
            B = (t[1] * up[2] - t[2] * up[1], t[2] * up[0] - t[0] * up[2], t[0] * up[1] - t[1] * up[0]); l = math.sqrt(sum(x * x for x in B)); B = [x / l for x in B]; Q = (B[1] * t[2] - B[2] * t[1], B[2] * t[0] - B[0] * t[2], B[0] * t[1] - B[1] * t[0])
            u = j / N; w = .0085 * (.16 + .84 * max(0, math.sin(math.pi * min(1, u * 1.04))) ** .55 * (.72 + .28 * math.sin(u * 8.5 + .8)))
            an.append([v(tuple(p[k] + w * (B[k] * math.cos(q / L * 2 * math.pi) + Q[k] * .8 * math.sin(q / L * 2 * math.pi)) for k in range(3)), tuple(B[k] * math.cos(q / L * 2 * math.pi) + Q[k] * math.sin(q / L * 2 * math.pi) for k in range(3)), 9, (u, q / L)) for q in range(L)])
        for j in range(N):
            for q in range(L): a, b, c, d = an[j][q], an[j][(q + 1) % L], an[j + 1][q], an[j + 1][(q + 1) % L]; I += [(a, c, b), (b, c, d)]
    x0, x1, y0, y1 = capa0; cx = (x0 + x1) / 2; ca, sa = math.cos(-ATRAS), math.sin(-ATRAS); O = []
    for p, n, k, uv in V:                                          # escala, se recuesta y se apoya: la misma cuenta de figuras.js (metros)
        x, y, zz = p[0] * S, p[1] * S, p[2] * S * GRUESO; O.append(((x - cx * S, y * ca - zz * sa - y0 * S - HUNDE, y * sa + zz * ca), n, k, uv))
    return dict(v=O, i=I, forma=[F['rx'], F['ry'], min(p[1] for p in puntos(F['rx'], F['ry'], F['semilla'], F['giro'])) + HUNDE / S], corre=F['corre'], ancho=(x1 - x0) * S, alto=(y1 - y0) * S)
# ---- EL LUGAR (web/zemdaris-lab/entorno/cuarto.js): la ventana redonda, su haz y el suelo. Ya vienen en su sitio respecto del ojo (componente en el origen del actor)
HX, HY, R, BEV, WT = 0.0, 1.85, 1.12, .16, .65; SITIO = (2.5, 4.3, math.radians(-2)); OJO = 1.2; CB = BEV * math.pi / 2; CL = CB + WT - BEV
# 2026-12-08 (Beltran: "la apertura debiera estar girada para apuntar hacia nosotros"): ventana y haz viven en el marco de la VENTANA, girado GV alrededor de su base para mirar a la persona; el haz sale recto y baja CAE m por metro.
GV, CAE = math.atan2(SITIO[0], SITIO[1]), .72
def ventana_a_cuarto(x, y, z): c, s = math.cos(GV), math.sin(GV); return (x * c + z * s, y, -x * s + z * c)
_l = math.sqrt(CAE ** 2 + 1); DIR = (0.0, -CAE / _l, 1 / _l); FOCO = (HX - 14 * DIR[0], HY - 14 * DIR[1], -.325 - 14 * DIR[2])
EJE = (DIR[0] / DIR[2], DIR[1] / DIR[2]); _h = math.hypot(DIR[0], DIR[1]); _w = (DIR[0] / _h, DIR[1] / _h); _u = (-_w[1], _w[0]); _co = (WT - 2 * BEV) * _h / DIR[2]; SU, SW = (math.sqrt(R * R - _co * _co / 4) + .12) * 1.12, (R - _co / 2 + .12) * 1.12      # el haz: cuanto corre por metro de z, los ejes de su seccion y sus medios anchos
def cuarto(x, y, z): x -= SITIO[0]; z -= SITIO[1]; c, s = math.cos(SITIO[2]), math.sin(SITIO[2]); return (x * c + z * s, y - OJO, -x * s + z * c)
def lugar(id):
    V, I = [], []; lleva = (lambda *p: p) if id == 'suelo' else ventana_a_cuarto; v = lambda p, n, a, b, c=(0, 0): (V.append((cuarto(*lleva(*p)), n, a, b, c)), len(V) - 1)[1]
    if id == 'suelo':          # UV0 = (x, z) del cuarto en metros
        q = [v((x, 0, z), (0, 1, 0), (x, z), (0, 0)) for x, z in ((-5, -3), (8, -3), (8, 8), (-5, 8))]; I += [(q[0], q[2], q[1]), (q[0], q[3], q[2])]
    if id == 'ventana':        # UV0 = (x, y) desde el centro · UV1 = (recorrido por el canto, pieza: 0 muro, 1 canto, 2 la luz de afuera)
        N = 128; pr = [(R + BEV + e, 0.0, 0.0, 0) for e in (2.2, 1.3, .7, .35, .14, 0.0)] + [(R + BEV - BEV * math.sin(k / 8 * math.pi / 2), -BEV + BEV * math.cos(k / 8 * math.pi / 2), BEV * k / 8 * math.pi / 2, 1) for k in range(9)] + [(R, -.32, CB + .16, 1), (R, -.49, CB + .33, 1), (R, -WT, CL, 1), (R, -WT, CL, 2), (R * .5, -WT, CL, 2)]
        an = [[v((HX + math.cos(a / N * 2 * math.pi) * r, max(-.3, HY + math.sin(a / N * 2 * math.pi) * r), z), (0, 0, 1), (math.cos(a / N * 2 * math.pi) * r, max(-.3 - HY, math.sin(a / N * 2 * math.pi) * r)), (s, k)) for a in range(N)] for r, z, s, k in pr]
        for r in range(len(pr) - 1):
            if pr[r][0] == pr[r + 1][0] and pr[r][1] == pr[r + 1][1]: continue
            for a in range(N): p, q, t, u = an[r][a], an[r][(a + 1) % N], an[r + 1][a], an[r + 1][(a + 1) % N]; I += [(p, q, t), (q, u, t)]
        c = v((HX, HY, -WT), (0, 0, 1), (0, 0), (CL, 2)); I += [(c, an[-1][a], an[-1][(a + 1) % N]) for a in range(N)]
    if id == 'haz':            # solo CONTIENE el haz (el material lo calcula): elipse apenas mas ancha que la luz (fuera de ella no hay nada que dibujar), del muro al suelo, cerrada, con las caras hacia adentro. UV0 = (x, y), UV1.x = z del cuarto
        N = 48; P = []
        for i in range(N):
            a = i / N * 2 * math.pi; ca, sa = math.cos(a) * SU * 1.01, math.sin(a) * SW * 1.01; x, y = HX + _u[0] * ca + _w[0] * sa, HY + _u[1] * ca + _w[1] * sa; z = .01; x0, y0 = x + EJE[0] * (z + .325), y + EJE[1] * (z + .325); y0 = max(y0, .008); z1 = -.325 + (.008 - y) / EJE[1]; z1 = max(z1, z)
            P.append(((x0, y0, z), (x + EJE[0] * (z1 + .325), .008, z1)))
        for k in (0, 1):
            for i in range(N): p = P[i][k]; v(p, (0, 0, 1), (p[0], p[1]), (p[2], 0))
        for k in (0, 1): p = tuple(sum(P[i][k][q] for i in range(N)) / N for q in range(3)); v(p, (0, 0, 1), (p[0], p[1]), (p[2], 0))
        for i in range(N): j = (i + 1) % N; I += [(i, j, N + i), (j, N + j, N + i), (2 * N, i, j), (2 * N + 1, N + i, N + j)]
        me = [sum(x[0][k] for x in V[:2 * N]) / (2 * N) for k in range(3)]; J = []; res = lambda a, b: [x - y for x, y in zip(a, b)]
        for t in I:
            A_, B_, C_ = (V[q][0] for q in t); e, f = res(B_, A_), res(C_, A_); n = (e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0])
            if sum(x * x for x in n) > 1e-12: J.append(t if sum(x * y for x, y in zip(n, res(me, A_))) > 0 else (t[0], t[2], t[1]))
        I = J
    return dict(v=V, i=I)
# ---- lo que necesitan los materiales de cada figura: de donde le da la ventana, su color, y donde pisa en el cuarto
lin = lambda h: [(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))]
COLOR = dict(breath=lin('#B9B4F2'), heart=lin('#F3A9B5'), draw=lin('#9CC2AE')); DIST, PASOF, CENTRO = 2.6, 17, 8.5
def datos():
    o = {}; vx, vy, vz = cuarto(HX, HY, 0); c, s = math.cos(SITIO[2]), math.sin(SITIO[2])
    inv = lambda x, z: (x * c - z * s, x * s + z * c)
    for i, id in enumerate(SIL):
        m = malla(id); y = math.radians(CENTRO + (i - 1) * PASOF); px, pz = math.sin(y) * DIST, -math.cos(y) * DIST; fr = (-math.sin(y), math.cos(y)); de = (math.cos(y), math.sin(y)); w = (vx - px, vz - pz)
        d = [w[0] * de[0] + w[1] * de[1], HY - m['alto'] / 2, w[0] * fr[0] + w[1] * fr[1]]; l = math.sqrt(sum(q * q for q in d)); d = [d[0] / l, d[1] / l, .42]; l = math.sqrt(sum(q * q for q in d)); h = inv(-w[0], -w[1]); lh = math.hypot(*h); f = inv(*fr); P = inv(px, pz)
        o[id] = dict(forma=m['forma'], corre=[*m['corre'], float(i)], dir=[q / l for q in d], color=COLOR[id], yaw=CENTRO + (i - 1) * PASOF, ancho=m['ancho'], alto=m['alto'], pie=(P[0] + SITIO[0], P[1] + SITIO[1]), frente=math.atan2(*f), huye=[h[0] / lh, h[1] / lh])
    return o
NOM.update(suelo='SM_ZemMenuSuelo', ventana='SM_ZemMenuVentana', haz='SM_ZemMenuHaz')
def todas():
    R_ = {}
    for id in NOM:
        m = malla(id) if id in SIL else lugar(id)
        if id in SIL: m['v'] = [(p, n, uv, (k, n[2]), (n[0], n[1])) for p, n, k, uv in m['v']]
        R_[id] = m
    return R_
if '--blender' in sys.argv:
    import bpy
    os.makedirs(A + '/fbx', exist_ok=True)
    for id, M in todas().items():
        bpy.ops.wm.read_factory_settings(use_empty=True); me = bpy.data.meshes.new(NOM[id])
        me.from_pydata([(-p[2], -p[0], p[1]) for p, *_ in M['v']], [], M['i']); me.update()          # Unreal invierte Y al importar: queda (-z, x, y)
        us = [me.uv_layers.new(name=f'UV{c}') for c in range(3)]
        for l in me.loops:
            for c, q in enumerate(M['v'][l.vertex_index][2:]): us[c].data[l.index].uv = (q[0], 1 - q[1])          # Unreal invierte V
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.normals_split_custom_set_from_vertices([(-n[2], -n[0], n[1]) for p, n, *_ in M['v']])
        m = bpy.data.materials.new('Zem'); me.materials.append(m); ob = bpy.data.objects.new(NOM[id], me); bpy.context.scene.collection.objects.link(ob); ob.select_set(True); bpy.context.view_layer.objects.active = ob
        bpy.ops.export_scene.fbx(filepath=f'{A}/fbx/{NOM[id]}.fbx', use_selection=True, apply_unit_scale=True, global_scale=1.0, apply_scale_options='FBX_SCALE_NONE', object_types={'MESH'}, mesh_smooth_type='OFF', use_mesh_modifiers=False, add_leaf_bones=False, bake_anim=False)
        print('FBX', NOM[id], len(me.vertices), len(me.polygons), 'min', [round(min(v.co[k] for v in me.vertices), 3) for k in range(3)], 'max', [round(max(v.co[k] for v in me.vertices), 3) for k in range(3)])
elif __name__ == '__main__':
    T_ = todas(); json.dump(T_, open(A + '/tex/piedras.json', 'w'))
    for id, m in T_.items(): print(id, len(m['v']), 'vertices', len(m['i']), 'triangulos', {k: w for k, w in m.items() if k not in 'vi'})
    r = subprocess.run([r'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe', '-b', '--factory-startup', '--python', __file__, '--', '--blender'], capture_output=True, text=True); print('\n'.join(l for l in r.stdout.split('\n') if l.startswith('FBX SM') or 'rror' in l)); print(r.stderr[-800:])
