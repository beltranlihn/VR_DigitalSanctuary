"""medir_parse.py RUTA.vr [...] : reparte las lineas de VrApi (una por segundo) en cada nivel y fase de ZEMDARIS ("ZEM nivel=.. fase=..") y marca los tirones.
App = ms de GPU de la app por cuadro; Stale = cuadros repetidos en ese segundo; max = los mas largos seguidos. Presupuesto a 72 Hz: 13,9 ms."""
import re, sys, collections
F = re.compile(r'FPS=(\d+)/(\d+).*?Stale=(\d+),Stale2/5/10/max=(\d+)/(\d+)/(\d+)/(\d+).*?CPU(\d)/GPU=(\d)/(\d),(\d+)/(\d+)MHz.*?Temp=([\d.]+)C.*?App=([\d.]+)ms.*?CPU&GPU=([\d.]+)ms.*?GPU%=([\d.]+),CPU%=([\d.]+)')
Z = re.compile(r'ZEM nivel=(\w+) fase=(-?\d+)')
for ruta in sys.argv[1:]:
    k = ('arranque', 0); d = collections.OrderedDict(); tir = []; t0 = None; cambio = 0
    for l in open(ruta, encoding='utf8', errors='replace'):
        m = re.match(r'\s*(\d+\.\d+)', l); t = float(m[1]) if m else None; t0 = t0 or t
        m = Z.search(l)
        if m: k = (m[1], int(m[2])); cambio = t
        m = F.search(l)
        if m:
            g = m.groups(); r = dict(fps=int(g[0]), st=int(g[2]), mx=int(g[6]), gl=int(g[9]), mhz=int(g[11]), temp=float(g[12]), app=float(g[13]), cg=float(g[14]), gp=float(g[15]), cp=float(g[16])); d.setdefault(k, []).append(r)
            if r['st'] > 2: tir.append((t - t0, k, r['st'], r['mx'], r['fps'], round(t - cambio, 1)))
    print('==', ruta); print('%-14s %4s %4s %5s %5s  %6s %6s  %5s %5s %5s %4s' % ('nivel', 'fase', 'seg', 'fps', 'min', 'App', 'AppMax', 'GPU%', 'CPU%', 'stale', 'GPUn'))
    for (n, f), v in d.items():
        a = lambda c: sum(x[c] for x in v) / len(v)
        print('%-14s %4d %4d %5.1f %5d  %6.2f %6.2f  %5.2f %5.2f %5d %4d %3.0fC' % (n, f, len(v), a('fps'), min(x['fps'] for x in v), a('app'), max(x['app'] for x in v), max(x['gp'] for x in v), max(x['cp'] for x in v), sum(x['st'] for x in v), max(x['gl'] for x in v), max(x['temp'] for x in v)))
    print('TIRONES (segundos con mas de 2 cuadros repetidos):')
    for x in tir: print('  t=%6.1f %s fase %d (%.1f s despues del cambio): %d repetidos, %d seguidos, %d fps' % (x[0], x[1][0], x[1][1], x[5], x[2], x[3], x[4]))
