"""gen_atlas.py: T_ZemPasoAtlas.png + atlas_rects.hlsl (calibracion y titulo de BP_ZemPaso_SC, EN y ES). Textos de web/zemdaris-lab/kit/textos.js."""
import os, sys
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(A, '..'))
from zem_atlas import *
at = Atlas(2048); EM, EMS, EMN = 52, 76, 134       # px por em: rotulos (4,4 cm), bajada (7,6 cm), nombre (15 cm)
d, cw = cifras(118, 300, '0123456789'); at.pon('D', d)
for k, en, es in (('FOC', 'FOCUS', 'ENFOQUE'), ('REL', 'RELAX', 'RELAJACIÓN'), ('CAL', 'CALM', 'CALMA'), ('PUL', 'HEART RATE', 'PULSO'), ('HAR', 'HARMONY', 'ARMONÍA'), ('DEM', 'DEMO DATA', 'DATOS DE DEMOSTRACIÓN')):
    at.pon(k + '0', texto(en, EM, 500, 0.05)); at.pon(k + '1', texto(es, EM, 500, 0.05))
# 0 Entering · 1 Surrounding · 2 Recognizing (el mismo orden de Exp del HUD y los resultados)
for i, (n, en, es) in enumerate((('Entering', 'Slow down and breathe\nwith a guide of light.', 'Baja el ritmo y respira\ncon una guía de luz.'),
                                 ('Surrounding', 'Draw with light\nin the space around you.', 'Dibuja con luz\nen el espacio que te rodea.'),
                                 ('Recognizing', 'Be still and follow\na pulse of light.', 'Quédate en calma y sigue\nun pulso de luz.'))):
    at.pon('N%d' % i, texto(n, EMN, 300, -0.035))
    for l, s in enumerate((en, es)):
        for j, t in enumerate(s.split('\n')): at.pon('S%d%d%d' % (i, l, j), texto(t, EMS, 400))
at.arma(os.path.join(A, 'T_ZemPasoAtlas.png'), os.path.join(A, 'atlas_rects.hlsl'), ['float CW = %.1f;' % cw])
