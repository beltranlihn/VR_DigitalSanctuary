# graves.py: linea de tiempo de los graves (20-120 Hz) de ENTERING con el ambiente restado, y ajuste de cada candidato en su momento conocido. No reproduce nada.
import sys, os, numpy as np
sys.argv = [sys.argv[0], sys.argv[1]]; here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, 'correlar.py'), encoding='utf-8').read().split("print('clip")[0]; exec(compile(src, 'c', 'exec'))
for n in ('ProtoSelect', 'ChargeFinal'): C[n] = R + '../Recursos/Music/Export/FX/' + n + '.wav'
amb = leer(R + 'Content/SoulCharger/Demo/Audio/Mix/SND_Demo_AmbBreath.wav')
def banda(x, a, b):
    n = len(x); F = np.fft.rfft(x); q = np.fft.rfftfreq(n, 1/SR); F[(q < a) | (q > b)] = 0; return np.fft.irfft(F, n)
def lag(x, s):
    n = 1 << int(np.ceil(np.log2(len(x)+len(s)))); c = np.fft.irfft(np.fft.rfft(x, n)*np.conj(np.fft.rfft(s, n)), n); i = int(abs(c).argmax()); return i if i < len(x) else i-n
rest = []
for k, (x, t0) in enumerate(zip(partes, inicio)):
    A = np.concatenate([amb, amb]); r = x.copy(); w = SR*2
    ref = banda(x, 30, 1500); L = []
    # desfase del ambiente: ventana de 12 s del medio
    c0 = min(len(x)//2, SR*25); j = lag(banda(A, 30, 1500), ref[c0:c0+SR*4]); d = j-c0; Z = np.zeros(len(x)); lo = max(0, -d); hi = min(len(x), len(A)-d); Z[lo:hi] = A[lo+d:hi+d]
    for a in range(0, len(x), w//2):
        s, z = x[a:a+w], Z[a:a+w]; g = (s*z).sum()/((z*z).sum()+1e-9); L.append(g)
    g = np.median(L); cr = np.corrcoef(x[c0:c0+SR*4], Z[c0:c0+SR*4])[0, 1]
    print('parte %d: ambiente en %.2f s, ganancia %.2f, corr %.2f' % (k+1, d/SR, g, cr)); rest.append(x - g*Z if cr > .5 else x)
print('\ngolpes graves (20-120 Hz, ventana 0,3 s, dBFS) por encima de -34 tras restar el ambiente:')
for x, t0 in zip(rest, inicio):
    b = banda(x, 20, 120); h = int(.1*SR); e = np.array([10*np.log10((b[i:i+3*h]**2).mean()+1e-12) for i in range(0, len(b)-3*h, h)]); i = 0
    while i < len(e):
        if e[i] > -34:
            j = i
            while j < len(e) and e[j] > -38: j += 1
            print('  %.1f a %.1f s  max %.1f dB' % (t0+i*.1, t0+j*.1, e[i:j].max())); i = j
        i += 1
print('\najuste en sus momentos (la experiencia en segundos; banda 40-3000 Hz):')
def ajusta(n, a, b):
    s = banda(leer(C[n]), 40, 3000)[:int(2.5*SR)]
    for x, t0 in zip(rest, inicio):
        if t0 <= a < t0+len(x)/SR:
            y = banda(x, 40, 3000)[max(0, int((a-t0)*SR)):int((b-t0)*SR)+len(s)]
            if len(y) < len(s): print('  ', n, 'fuera'); return
            m = len(y); c = np.fft.irfft(np.fft.rfft(y, 2*m)*np.conj(np.fft.rfft(s, 2*m)))[:m-len(s)+1]; e = np.cumsum(np.r_[0, y**2]); e = e[len(s):]-e[:-len(s)]; r = c[:len(e)]/np.sqrt(e*(s**2).sum()+1e-12); i = int(abs(r).argmax()); g = c[i]/(s**2).sum(); p = banda(g*s, 20, 120); v = max(10*np.log10((p[q:q+int(.3*SR)]**2).mean()+1e-12) for q in range(0, len(p)-int(.3*SR), 2400))
            print('  %-22s %6.0f-%3.0f s: mejor %.2f s  corr %.2f  ganancia %.2f  grave max %.1f dB' % (n, a, b, a+i/SR, r[i], g, v)); return
for n in ('InOut','ProtoSelect','VR_shep_scale_up_01','VR_shep_scale_down_02','HudIn','HudOut','ChargeFinal','BreathSensorIn_SC','PaletteIn_SC'):
    for a, b in ((2, 8), (9, 16), (16, 22), (168, 174), (174, 177.4)): ajusta(n, a, b)
    ajusta(n, 180.1, 184); ajusta(n, 203, 207)
