"""gen_atlas.py: T_ZemHudAtlas.png + atlas_rects.hlsl (cifras del reloj y del indice, DEMO, bucle de EEG)."""
import os, sys
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(A, '..'))
from zem_atlas import *
at = Atlas(1024)
d, cw = cifras(104, 400, '0123456789:'); at.pon('D', d); at.pon('DEMO', texto('DEMO', 104, 400, 0.03))
at.pon('EEG', curva(canal(43, 7, 1200, 3.4), 9.46, 2.6, 0.115, 52, 0.3, bucle=True))
at.arma(os.path.join(A, 'T_ZemHudAtlas.png'), os.path.join(A, 'atlas_rects.hlsl'), ['float CW = %.1f;' % cw])
