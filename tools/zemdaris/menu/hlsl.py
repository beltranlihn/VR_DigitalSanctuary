# hlsl.py: lee un .hlsl y pone las medidas de tex/datos.json en los @...@. Lo usan preparar.py y vista.py
import json, os
from piedras import datos, SU, SW, DIR, EJE, GV, SITIO, _w, _u
import math
A = os.path.dirname(os.path.abspath(__file__))
def lee(n):
    s = open(f'{A}/{n}.hlsl', encoding='utf-8').read(); d = json.load(open(A + '/tex/datos.json')); f2 = lambda v: 'float2(%.5f, %.5f)' % tuple(v); f = lambda v: '%.5f' % v
    r = dict(SU='%.4f' % SU, SW='%.4f' % SW, LA=f2(d['idioma'][0]), LB=f2(d['idioma'][1]), EA=f2(d['mano_en'][0]), EB=f2(d['mano_en'][1]), SA=f2(d['mano_es'][0]), SB=f2(d['mano_es'][1]), PY='(%.5f)' % d['py'], PH=f(d['ph']), VE=f(d['volver_en']), VS=f(d['volver_es']))
    if n == 'SueloPS':          # los tres colores de las manchas
        r.update({f'FC{i}': 'float3(%.4f, %.4f, %.4f)' % tuple(q['color']) for i, q in enumerate(datos().values())})
    f3 = lambda v: 'float3(%.5f, %.5f, %.5f)' % tuple(v); r.update(DIR=f3(DIR), EJE=f2(EJE), EW=f2(_w), EU=f2(_u), GC='%.5f' % math.cos(GV + SITIO[2]), GS='%.5f' % math.sin(GV + SITIO[2]), VC='%.5f' % math.cos(GV), VS2='%.5f' % math.sin(GV), CAE='%.5f' % -EJE[1])
    for k, v in r.items(): s = s.replace('@' + k + '@', v)
    assert '@' not in s.split('\n', 4)[4], n
    return s
