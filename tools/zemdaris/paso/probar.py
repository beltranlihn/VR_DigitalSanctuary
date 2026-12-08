# probar.py - compila ZemPasoPS y lo dibuja en Chrome en los momentos clave (sin Unreal). LP se arma desde UV con un campo de 100 grados.
import os, sys
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(A, '..')); sys.path.insert(0, A); sys.dont_write_bytecode = True
import probar_shader as P, tiempos as X
F = 'float'; ENT = [('UV', 'float2'), ('Px', 'float2')] + [(n, F) for n in ('T', 'Exp', 'Idioma', 'Cal', 'Tit', 'Indice', 'DestinoY', 'DestinoX')]
rd = lambda f: open(os.path.join(A, f), encoding='utf-8').read()
code = 'float3 LP = float3(1.0, (UV.x - 0.5) * 2.384, (0.5 - UV.y) * 1.788); LP = normalize(LP) * 50.0; float3 Vw = LP * 3.0; float3 Cen = float3(17.5 * ((Idioma > 0.5 ? 19.96 : 17.13) - T), 0.0, 0.0);\n' + rd('atlas_rects.hlsl') + X.hlsl() + rd('ZemPasoPS_body.hlsl')
P.compila(code, ENT)
def caso(n, t, l, e, cal=1): return n, dict(T=t, Exp=e, Idioma=l, Cal=cal, Tit=1, Indice=60 if e == 1 else 61, DestinoY=0.77, DestinoX=0.20, Fondo=[0.012, 0.018, 0.03])
C = [caso('a_t1.6', 1.6, 0, 0), caso('b_t7', 7.0, 0, 0), caso('b_t9_es', 9.0, 1, 1), caso('c_t8.7', 8.7, 0, 0), caso('c_t9.3', 9.3, 0, 0), caso('d_t11.6', 11.6, 0, 0), caso('d_t13.5', 13.5, 1, 1), caso('e_t13.45', 13.45, 0, 0),
     caso('f_t16', 16.0, 0, 0), caso('f_t18', 18.0, 0, 0), caso('g_tit_en', 22.0, 0, 2), caso('g_tit_es', 25.0, 1, 1), caso('h_soloA', 16.5, 0, 0, 0)]
P.dibuja(P.glsl(code, ENT), os.path.join(A, 'T_ZemPasoAtlas.png'), C, 1280, 960, os.path.join(A, 'prueba'))
from PIL import Image
W = Image.new('RGB', (4 * 640, 4 * 480))
for i, (n, _) in enumerate(C): W.paste(Image.open(os.path.join(A, 'prueba', n + '.png')).convert('RGB').resize((640, 480)), (i % 4 * 640, i // 4 * 480))
W.save(os.path.join(A, 'prueba', '_hoja.png'))
