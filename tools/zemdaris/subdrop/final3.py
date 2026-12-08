# final3.py CARPETA: el ultimo tramo de la parte 3 (176,9 a 180,08 s): ambiente que termina + ambiente que vuelve a empezar + HudOut + InOut, todo a la vez, con fundidos lineales
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(here, 'graves.py'), encoding='utf-8').read().split("rest = []")[0]; exec(compile(src, 'g', 'exec'))
x = partes[2]; T0 = 180.085-len(x)/SR; a = int((176.9-T0)*SR); y = x[a:]; n = len(y); A = np.r_[amb, amb]; t = np.arange(n)/SR
d1 = lag(banda(A, 30, 1500), banda(x[int((166-T0)*SR):int((168-T0)*SR)], 30, 1500))
def pon(s, i): z = np.zeros(n); u = max(0, i); v = min(n, i+len(s)); z[u:v] = s[u-i:v-i]; return z
k = y[int(.75*SR):int(1.25*SR)]; j = lag(banda(A, 30, 1500), banda(k, 30, 1500)); z1 = A[(j-int(.75*SR)):(j-int(.75*SR))+n]; z1 = np.r_[z1, np.zeros(n-len(z1))]
print('copia 1: segundo %.2f del ambiente a los 176,9' % ((j-.75*SR)/SR))
I = {'HudOut': 178.91, 'InOut': 179.60}; fijos = [pon(leer(C[c]), int((v-176.9)*SR)) for c, v in I.items()]
def col(z): return [z*np.clip(1-abs(t-c)/.4, 0, 1) for c in np.arange(0, t[-1]+.4, .4)]
M0 = np.stack(col(z1)+fijos, 1); s0 = slice(int(.75*SR), n)
def prueba(M): G = M[s0]; h, *_ = np.linalg.lstsq(G.T@G+1e-6*np.eye(G.shape[1]), G.T@y[s0], rcond=None); r = y[s0]-G@h; return (r**2).sum(), h, r
e0 = (y[s0]**2).sum(); print('solo copia 1 + HudOut + InOut: explica %.0f %%' % (100*(1-prueba(M0)[0]/e0)))
r = prueba(M0)[2]; c = np.fft.irfft(np.fft.rfft(np.r_[r, np.zeros(8*SR)])*np.conj(np.fft.rfft(np.r_[amb[:4*SR], np.zeros(len(r)+4*SR)]))); m = len(c); q = np.r_[c[-3*SR:], c[:2*SR]]; i = int(abs(q).argmax())-3*SR+int(.75*SR); mejor = min(((prueba(np.concatenate([M0, np.stack(col(pon(amb, i+k)), 1)], 1))[0], i+k) for k in range(-6, 7)))
M = np.concatenate([M0, np.stack(col(pon(amb, mejor[1])), 1)], 1); e, h, r = prueba(M); nc = len(col(z1))
print('con la copia 2 empezando en %.2f s: explica %.0f %%; ganancias copia 1 %s; HudOut %.2f; InOut %.2f; copia 2 %s' % (176.9+mejor[1]/SR, 100*(1-e/e0), np.round(h[:nc], 2), h[nc], h[nc+1], np.round(h[nc+2:], 2)))
w = int(.3*SR); L = lambda v: max(10*np.log10((v[u:u+w]**2).mean()+1e-12) for u in range(0, len(v)-w, 1200))
for nom, v in (('copia 2 del ambiente', M[:, nc+2:]@h[nc+2:]), ('HudOut', M[:, nc]*h[nc]), ('InOut', M[:, nc+1]*h[nc+1])): print('  %-22s max %.0f dB, graves 20-120 Hz %.0f dB' % (nom, L(v), L(banda(v, 20, 120))))
