# probar.py - compila ZemPasoPS y lo dibuja en Chrome en los momentos clave (sin Unreal). LP se arma desde UV con un campo de 100 grados.
import os, sys
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(A, '..')); sys.path.insert(0, A); sys.dont_write_bytecode = True
import probar_shader as P, tiempos as X
F = 'float'; ENT = [('UV', 'float2'), ('Px', 'float2')] + [(n, F) for n in ('T', 'Exp', 'Idioma', 'Cal', 'Tit', 'Indice', 'DestinoY', 'DestinoX', 'CabY', 'CabZ')]
rd = lambda f: open(os.path.join(A, f), encoding='utf-8').read()
code = 'float3 LP = float3(1.0, (UV.x - 0.5) * 2.384, (0.5 - UV.y) * 1.788); LP = normalize(LP) * 50.0; float3 Vw = LP * 3.0; float3 Cen = float3(Idioma > 0.5 ? 13.7 * (19.96 - T) : 16.2 * (17.13 - T), 0.0, 0.0); float3 Cab = float3(0.0, CabY, CabZ); Vw = LP * 3.0 - Cab;\n' + rd('atlas_rects.hlsl') + X.hlsl() + rd('ZemPasoPS_body.hlsl')
P.compila(code, ENT)
def caso(n, t, l, e, cal=1, cy=0, cz=0): return n, dict(T=t, Exp=e, Idioma=l, Cal=cal, Tit=1, Indice=60 if e == 1 else 61, DestinoY=0.77, DestinoX=0.20, CabY=cy, CabZ=cz, Fondo=[0.012, 0.018, 0.03])
C = [caso('v_es_t%05.2f' % t, t, 1, 1) for t in (1.6, 3.3, 3.72, 5.2, 8.3, 9.4, 9.95, 10.2, 10.6, 11.2, 12.0, 14.0)] + [caso('v_en_t%05.2f' % t, t, 0, 0) for t in (2.5, 7.4, 8.4, 11.6)]
C += [caso('v_es_%s_t%05.2f' % (q, t), t, 1, 1, cy=y) for t in (1.6, 3.3, 4.2, 8.3) for q, y in (('izq', -20), ('der', 20))]
P.dibuja(P.glsl(code, ENT), os.path.join(A, 'T_ZemPasoAtlas.png'), C, 1280, 960, os.path.join(A, 'prueba'))
from PIL import Image
for n, L in (('_v1', C[:12]), ('_v2', C[12:])):
    W = Image.new('RGB', (4 * 640, (len(L) + 3) // 4 * 480))
    for i, (k, _) in enumerate(L): W.paste(Image.open(os.path.join(A, 'prueba', k + '.png')).convert('RGB').resize((640, 480), Image.LANCZOS), (i % 4 * 640, i // 4 * 480))
    W.save(os.path.join(A, 'prueba', n + '.png'))
