"""gen_atlas.py: T_ZemResultadosAtlas.png + atlas_rects.hlsl (textos EN/ES, cifras, curvas de la sesion de DEMOSTRACION).
    python tools/zemdaris/resultados/gen_atlas.py      (antes: node exportar_series.mjs)"""
import json, os, sys
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(A, '..'))
from zem_atlas import *
S = json.load(open(os.path.join(A, 'series.json')))
at = Atlas(2048); PT, PC, M = 20, 14, 0.6            # px por cm de los textos, de las curvas; margen de las curvas (cm)
ROT = [('IND', 'Harmony index', 'Índice de armonía'), ('INI', 'start', 'inicio'), ('FIN', 'end', 'final'), ('DEMO', 'Demo data', 'Datos de demostración'),
       ('U0', 'per min', 'por min'), ('U1', 'strokes', 'trazos'), ('U2', 'beats', 'latidos'),
       ('L0', 'Focus', 'Enfoque'), ('L1', 'Relax', 'Relajación'), ('L2', 'Calm', 'Calma'), ('L3', 'Heart rate', 'Pulso'), ('EEG', 'Brain activity', 'Actividad cerebral')]
for k, en, es in ROT:
    tr = 0.02 if k in ('U0', 'U2') else 0.10     # LATIDOS y PER MIN no pueden tocar el registro
    at.pon(k + '_E', texto(en.upper(), 3 * PT, 450, tr)); at.pon(k + '_S', texto(es.upper(), 3 * PT, 450, tr))
for k, s in (('X0', 'ENTERING'), ('X1', 'SURROUNDING'), ('X2', 'RECOGNIZING')): at.pon(k, texto(s, 3 * PT, 450, 0.10))
for k, s in (('G1_E', 'Thank you for'), ('G2_E', 'being here.'), ('G1_S', 'Gracias por'), ('G2_S', 'estar aquí.')): at.pon(k, texto(s, 116, 300, -0.03))
big, cwB = cifras(240, 300); at.pon('DB', big); sm, cwS = cifras(80, 400); at.pon('DS', sm)
EXP = ['breath', 'draw', 'heart']                    # el orden de Exp en la demo: 0 Entering, 1 Surrounding, 2 Recognizing
for i, e in enumerate(EXP):
    at.pon('I%d' % i, curva(S[e]['indice']['norma'], 54.9, 15, 0.6, PC, M)); at.pon('IF%d' % i, relleno(S[e]['indice']['norma'], 54.9, 15, 5))
    for j, (k, ci) in enumerate((('focus', 30), ('relax', 19), ('calm', 10))):     # las mismas bandas que la calibracion: beta, alfa, theta
        t, f = lectura(S[e][k]['norma'], ci, 10 * i + j, 24.0, 4.4, 0.33, 12, M); at.pon('T%d%d' % (i, j), t); at.pon('TF%d%d' % (i, j), f)
at.pon('RESP', curva(S['breath']['breath']['norma'], 42.6, 15.75, 0.45, PC, M)); at.pon('RESPF', relleno(S['breath']['breath']['norma'], 42.6, 15.75, 8))
at.pon('ECGA', curva(ecg(7, 160, 4), 42.6, 15.75, 0.38, PC, M, bucle=True)); at.pon('ECGB', curva(ecg(4, 160, 9), 24.0, 5.4, 0.38, PC, M, bucle=True))
at.pon('ONDA', curva(canal(41, 7, 3600, 11.0), 126.0, 8.4, 0.36, 12, M, bucle=True))
at.arma(os.path.join(A, 'T_ZemResultadosAtlas.png'), os.path.join(A, 'atlas_rects.hlsl'),
        ['float CWB = %.1f;' % cwB, 'float CWS = %.1f;' % cwS])
