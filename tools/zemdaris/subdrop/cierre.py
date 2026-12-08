# cierre.py CARPETA: el cierre de ENTERING (177,5 a 190 s) con las DOS copias del ambiente restadas (el ambiente se cruza consigo mismo); que clip hay y a que nivel
import sys, os, io, contextlib
here = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(here, 'graves.py'), encoding='utf-8').read().split("rest = []")[0]
exec(compile(src, 'g', 'exec'))
x = np.concatenate([partes[2], partes[3]]); T0 = 120.1; i0 = int((177.6-T0)*SR); y = x[i0:i0+int(12*SR)]
A = np.concatenate([amb, amb]); n = len(y)
def alin(ref, desde, largo=2.0):
    k = ref[int(desde*SR):int((desde+largo)*SR)]; j = lag(banda(A, 30, 1500), banda(k, 30, 1500)); return j-int(desde*SR)
d1 = lag(banda(A, 30, 1500), banda(x[int((174-120.1)*SR)-SR*8:int((174-120.1)*SR)], 30, 1500)); d1 = d1+SR*8+int(3.6*SR)
d2 = alin(y, 7.5, 4.0); print('copia 1 en %.2f s, copia 2 en %.2f s del ambiente' % (d1/SR, d2/SR))
def tr(d): z = np.zeros(n); a = max(0, -d); b = min(n, len(A)-d); z[a:b] = A[a+d:b+d]; return z
D = [tr(d1 % len(amb)), tr(d2 % len(amb))]; r = np.zeros(n); w = int(.5*SR); W = np.hanning(2*w)
# ganancias por tramos: minimos cuadrados con las dos copias
gs = []
for a in range(0, n-2*w+1, w):
    M = np.stack([z[a:a+2*w] for z in D], 1); g, *_ = np.linalg.lstsq(M.T@M+1e-6*np.eye(2), M.T@y[a:a+2*w], rcond=None); gs.append((a/SR+177.6, *g)); r[a:a+2*w] += W*(y[a:a+2*w]-M@g)
print('ganancia del ambiente por tramo:', ' '.join('%.1f:%.2f/%.2f' % g for g in gs[:12]))
print('resto por medio segundo (dB total, dB 20-120 Hz):', ' '.join('%.1f:%.0f/%.0f' % (177.6+a/SR, 10*np.log10((r[a:a+w]**2).mean()+1e-12), 10*np.log10((banda(r, 20, 120)[a:a+w]**2).mean()+1e-12)) for a in range(w, n-w, w)))
for nom in ('HudOut', 'InOut', 'HudIn', 'VR_shep_scale_down_02', 'ProtoSelect', 'PaletteOut_SC', 'BreathSensorOut_SC'):
    s = banda(leer(C[nom]), 40, 3000)[:int(2.3*SR)]; q = banda(r, 40, 3000); m = len(q); c = np.fft.irfft(np.fft.rfft(q, 2*m)*np.conj(np.fft.rfft(s, 2*m)))[:m-len(s)+1]; e = np.cumsum(np.r_[0, q**2]); e = e[len(s):]-e[:-len(s)]; z = c/np.sqrt(e*(s**2).sum()+1e-9); o = []
    for _ in range(3): i = int(abs(z).argmax()); o.append('%.2f s corr %.2f gan %.2f' % (177.6+i/SR, z[i], c[i]/(s**2).sum())); z[max(0, i-SR//3):i+SR//3] = 0
    print('%-22s %s' % (nom, ' | '.join(o)))
# quitar HudOut (178,91) e InOut (179,60) con un filtro corto (el sonido puede llegar espacializado) y ver que queda
from numpy.linalg import lstsq
def quita(r, cosas, K=40, paso=4):
    cols = []
    for nom, t in cosas:
        s = leer(C[nom]); i = int((t-177.6)*SR)
        for k in range(-K, K+1, paso):
            z = np.zeros(n); a = i+k; L = min(len(s), n-a); z[a:a+L] = s[:L]; cols.append(z)
    M = np.stack(cols, 1); a, b = int(1.2*SR), int(6*SR); h, *_ = lstsq(M[a:b].T@M[a:b]+1e-5*np.eye(M.shape[1]), M[a:b].T@r[a:b], rcond=None); p = M@h; return r-p, p, h
def dbs(v): return ' '.join('%.1f:%.0f/%.0f' % (177.6+a/SR, 10*np.log10((v[a:a+w]**2).mean()+1e-12), 10*np.log10((banda(v, 20, 120)[a:a+w]**2).mean()+1e-12)) for a in range(w, int(6*SR), w))
for cosas in ([('HudOut', 178.91)], [('InOut', 179.60)], [('HudOut', 178.91), ('InOut', 179.60)], [('HudOut', 178.91), ('InOut', 179.60), ('InOut', 178.91)]):
    q, p, h = quita(r, cosas); a, b = int(1.2*SR), int(6*SR); print('\n', cosas, 'explica %.0f %% de 178,8 a 183,6 s; suma de filtros %s' % (100*(1-(q[a:b]**2).sum()/(r[a:b]**2).sum()), ['%.2f' % h[j*21:(j+1)*21].sum() for j in range(len(cosas))])); print('   queda', dbs(q))
for t in (179.0, 179.6, 180.2, 180.8):
    s = r[int((t-177.6)*SR):int((t-177.6+.5)*SR)]; F = abs(np.fft.rfft(s*np.hanning(len(s)), 1 << 17))**2; f = np.fft.rfftfreq(1 << 17, 1/SR); o = []
    for _ in range(5): k = F.argmax(); o.append('%.0f Hz' % f[k]); F[abs(f-f[k]) < 6] = 0
    print('%.1f s: tonos %s' % (t, ', '.join(o)))
