# entrada.py CARPETA: la entrada de ENTERING (0 a 25 s del archivo, que arranca 0,49 s despues que el nivel), quitando ambiente y voz por minimos cuadrados (filtro corto); que clip queda
import sys, os, io, contextlib, glob
here = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(here, 'graves.py'), encoding='utf-8').read().split("print('\ngolpes")[0]
with contextlib.redirect_stdout(io.StringIO()): exec(compile(src, 'g', 'exec'))
x = rest[0][:25*SR].copy(); n = len(x)
def vo(k): return leer((glob.glob(R+'../tools/zemdaris/audio/wav/**/%s.wav' % k, recursive=True)+glob.glob(R+'Content/**/%s.wav' % k, recursive=True))[0])
def ajuste(x, s, a, b, orden=5):
    s = s[:SR*8]; m = 2*n; c = np.fft.irfft(np.fft.rfft(x, m)*np.conj(np.fft.rfft(s, m)), m)[int(a*SR):int(b*SR)]; i = int(abs(c).argmax())+int(a*SR); L = min(len(s), n-i)
    M = np.stack([np.roll(s[:L], k) for k in range(-orden, orden+1)], 1); y = x[i:i+L]; h, *_ = np.linalg.lstsq(M.T@M+1e-6*np.eye(M.shape[1]), M.T@y, rcond=None); p = M@h; e0, e1 = (y**2).sum(), ((y-p)**2).sum(); g = (y*s[:L]).sum()/(s[:L]**2).sum(); r = x.copy(); r[i:i+L] -= p; return r, i/SR, g, 1-e1/e0
for nom, a, b in (('ProtoSelect', 3, 5), ('VO_ZB1', 4.9, 6.5), ('VO_DB1', 18.5, 20), ('VR_shep_scale_up_01', 18.5, 20)):
    s = vo(nom) if nom.startswith('VO') else leer(C[nom]); x, t, g, q = ajuste(x, s, a, b); print('quito %-20s en %.2f s  ganancia %.2f  explica %.0f %% de la energia de su tramo' % (nom, t, g, 100*q))
w = SR//2; print('resto (dB total / dB 20-120):', ' '.join('%.1f:%.0f/%.0f' % (a/SR, 10*np.log10((x[a:a+w]**2).mean()+1e-12), 10*np.log10((banda(x, 20, 120)[a:a+w]**2).mean()+1e-12)) for a in range(0, n-w, w)))
q = banda(x, 40, 3000)
for nom in ('InOut', 'HudOut', 'HudIn', 'Tomado', 'PaletteIn_SC', 'BreathSensorIn_SC', 'VR_shep_scale_up_02'):
    if nom == 'Tomado': C[nom] = R+'../Recursos/Audio/Calibration/Tomado.wav'
    s = banda(leer(C[nom]), 40, 3000)[:int(2.3*SR)]; c = np.fft.irfft(np.fft.rfft(q, 2*n)*np.conj(np.fft.rfft(s, 2*n)))[:n-len(s)+1]; e = np.cumsum(np.r_[0, q**2]); e = e[len(s):]-e[:-len(s)]; z = c/np.sqrt(e*(s**2).sum()+1e-6); o = []
    for _ in range(3): i = int(abs(z).argmax()); o.append('%.2f s corr %.2f gan %.2f' % (i/SR, z[i], c[i]/(s**2).sum())); z[max(0, i-SR//3):i+SR//3] = 0
    print('%-22s %s' % (nom, ' | '.join(o)))
# parecido entre clips
a, b = [banda(leer(C[k]), 30, 3000) for k in ('HudOut', 'InOut')]; m = 1 << 20; c = np.fft.irfft(np.fft.rfft(a, m)*np.conj(np.fft.rfft(b, m))); i = int(abs(c).argmax()); i2 = i if i < m//2 else i-m; print('HudOut contra InOut: corr %.2f con InOut en %.2f s de HudOut' % (abs(c).max()/np.sqrt((a**2).sum()*(b**2).sum()), i2/SR))
