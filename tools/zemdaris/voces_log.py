"""voces_log.py LOG [LOG...]: orden, duracion y solapes de las voces de una corrida (lee el log de la app y las duraciones de subs_zem_ue_bi.json).
PISADA = empieza otra voz antes de que termine la anterior (cortada). Tambien lista los cambios de nivel y de fase, para ver huecos."""
import json, os, re, sys
A = os.path.dirname(os.path.abspath(__file__)); S = json.load(open(os.path.join(A, 'subs_zem_ue_bi.json'), encoding='utf8'))
DUR = {v: S['CE'][c + n - 1] for v, c, n in zip(S['VoIds'], S['VoC0'], S['VoCN'])}
TXT = {v: ' '.join(' '.join(S['Words'][S['CW0'][k]:S['CW0'][k] + S['CWN'][k]]) for k in range(c, c + n)) for v, c, n in zip(S['VoIds'], S['VoC0'], S['VoCN'])}
H = re.compile(r'\[\d{4}\.\d\d\.\d\d-(\d\d)\.(\d\d)\.(\d\d):(\d{3})\]')
for f in [a for a in sys.argv[1:] if not a.startswith('-')]:
    print('==', f); es = False; fin = None; ant = None; pis = 0; t0 = None; usadas = []
    for l in open(f, encoding='utf8', errors='replace'):
        m = H.match(l)
        if not m: continue
        t = int(m[1]) * 3600 + int(m[2]) * 60 + int(m[3]) + int(m[4]) / 1000; t0 = t0 or t
        if 'VOZ: idioma' in l: es = l.strip().endswith('es')
        g = re.search(r'ZEM nivel=(\w+) fase=(-?\d+)', l)
        if g and '-f' in sys.argv: print('%8.2f            %s %s' % (t - t0, g[1], g[2]))
        if 'LoadMap: ' in l: print('%8.2f  ---- abre %s' % (t - t0, l.split('LoadMap: ')[1].strip()[:80])); fin = None if fin is None or fin <= t else fin; ant = ant if fin else None
        v = re.search(r'VOZ: (?:pista )?((?:VO|HINT)_\w+)', l)
        if not v: continue
        k = v[1]; kk = k if not es or k.endswith('_ES') else k + '_ES'; d = DUR.get(kk); falta = '' if d else '  *** SIN SUBTITULO'
        hueco = '' if fin is None else ('%+.1f' % (t - fin)); mal = fin is not None and t < fin - 0.15 and not ant.startswith('HINT')
        pis += mal; print('%8.2f  %-12s dura %-5s hueco %-6s%s%s  %s' % (t - t0, kk, '%.1f' % d if d and d < 999 else '-', hueco, '  *** PISA A ' + ant if mal else '', falta, TXT.get(kk, '')[:90]))
        usadas.append(kk); fin = t + d if d and d < 999 else None; ant = kk
    print('voces pisadas: %d' % pis)
