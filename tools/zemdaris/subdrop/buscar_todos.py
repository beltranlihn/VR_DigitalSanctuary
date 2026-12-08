# buscar_todos.py CARPETA A B: compara el tramo A..B (s) de ENTERING, sin ambiente, con TODOS los sonidos cortos del proyecto (wav en disco y wav guardados dentro de .uasset)
import sys, os, glob, io, contextlib
here = os.path.dirname(os.path.abspath(__file__)); G0, TA, TB = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
src = open(os.path.join(here, 'graves.py'), encoding='utf-8').read().split("print('\ngolpes")[0]
with contextlib.redirect_stdout(io.StringIO()): exec(compile(src, 'g', 'exec'))
for x, t0 in zip(rest, inicio):
    if t0 <= TA < t0+len(x)/SR: y = banda(x, 30, 3000)[int((TA-t0)*SR):int((TB-t0)*SR)]
F = [f for p in ('VR_Test/Content/**/*.wav', 'VR_Test/Plugins/**/*.wav', 'Recursos/Music/Export/FX/*.wav', 'Recursos/Audio/Calibration/*.wav', 'tools/zemdaris/audio/wav/SFX/*.wav', 'VR_Test/Content/**/Audio/**/*.uasset', 'VR_Test/Plugins/**/Audio/*.uasset') for f in glob.glob(R+'../'+p, recursive=True) if os.path.getsize(f) < 12e6 and not os.path.basename(f).startswith('VO')]
vis = {}; m = len(y); Y = np.fft.rfft(y, 2*m)
for f in F:
    n = os.path.splitext(os.path.basename(f))[0]
    if n in vis: continue
    try:
        with np.errstate(all='ignore'): s = leer(f)
        if len(s) < SR*.1 or len(s) > SR*15: continue
        s = banda(s, 30, 3000)
    except Exception: continue
    best = (0, 0, 0)
    # el clip puede empezar dentro del tramo y cortarse al final: se prueban comienzos cada 10 ms con FFT sobre su primer segundo
    k = s[:min(len(s), SR)]; 
    if (k**2).sum() < 1e-7: continue
    c = np.fft.irfft(Y*np.conj(np.fft.rfft(k, 2*m)))[:max(1, m-len(k)+1)]; e = np.cumsum(np.r_[0, y**2]); e = e[len(k):]-e[:-len(k)]; L = min(len(c), len(e)); r = c[:L]/np.sqrt(e[:L]*(k**2).sum()+1e-12); i = int(abs(r).argmax()); vis[n] = (abs(r[i]), TA+i/SR, c[i]/(k**2).sum())
print('%d sonidos' % len(vis)); 
for n, (r, t, g) in sorted(vis.items(), key=lambda z: -z[1][0])[:8]: print('  %-40s corr %.2f  en %.2f s  ganancia %.2f' % (n, r, t, g))
