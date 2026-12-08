# tiempos.py - la partitura del Paso en segundos (EN, ES). Sale de escenas/calibracion/en-viaje.js con las duraciones reales de las voces (voz/voces.json).
# El shader y el Blueprint leen de ACA: cambiar un tiempo = regenerar con gen_paso.py.
PORTAL, TITULO = 5.0, 4.1
t = {'Z03': (0.30, 0.30), 'L1': (2.77, 3.52), 'L2': (3.73, 4.90), 'L3': (5.08, 6.49), 'L4': (6.05, 7.81), 'Z04': (7.73, 9.40), 'UN': (8.60, 10.30), 'AN': (8.23, 9.90), 'CU': (9.46, 11.23), 'AF': (10.28, 12.12),
     'NO': (10.53, 12.37), 'CF': (10.73, 12.57), 'Z05': (12.60, 14.50), 'VI': (12.94, 15.70), 'EN': (13.84, 16.60)}
FINCAL = (17.03, 19.86)
t['PO'] = tuple(round(x - 2.4, 2) for x in FINCAL); t['TI'] = tuple(round(x + PORTAL, 2) for x in t['PO']); t['FI'] = tuple(round(x + TITULO, 2) for x in t['TI'])
def hlsl(): return '// GENERADO de tiempos.py\n' + ''.join('float t%s = Idioma > 0.5 ? %.2f : %.2f;\n' % (k, v[1], v[0]) for k, v in t.items() if k not in ('Z03', 'Z05', 'FI'))
