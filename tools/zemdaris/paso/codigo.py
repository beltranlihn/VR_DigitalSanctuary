# codigo.py - arma el codigo de los dos nodos Custom (luz, tinta) y el de los dos juntos, para verlo sin Unreal
import os, sys
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import tiempos as X
rd = lambda f: open(os.path.join(A, f), encoding='utf-8').read()
cab = rd('atlas_rects.hlsl') + X.hlsl() + rd('paso_comun.hlsl')
luz, tinta = cab + rd('paso_luz.hlsl'), cab + rd('paso_tinta.hlsl')
juntos = cab + chr(10).join(l for l in rd('paso_luz.hlsl').split('// FIN LUZ')[0].split(chr(10))[1:] if '// SALE' not in l) + rd('paso_tinta.hlsl').split('// FIN TINTA')[0] + 'float aF = iA + a * (1.0 - iA); c = (iP + c * a * (1.0 - iA)) / max(aF, 0.001);' + chr(10) + '#undef TINTA' + chr(10) + 'Alpha = saturate(aF); return c;' + chr(10)
